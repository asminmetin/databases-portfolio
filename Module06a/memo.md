# Recommendation Memo – SQLite and DuckDB

**To:** Lea Winter and Yasmin Kaya
**Subject:** Database strategy for Kortmann's maintenance dashboard

Dear Lea and Yasmin,

We recommend keeping SQLite for operational maintenance data, individual inserts, and lookups, while using DuckDB with Parquet for analytical reports and dashboards.

Our 2-million-row dataset was 107.43 MB as CSV and only 1.38 MB as ZSTD-compressed Parquet, reducing storage by approximately 98.7%.

In our benchmarks, DuckDB was 150.7 times faster for the dashboard query and 119.2 times faster for the monthly report.

However, SQLite was much faster for individual transactions, completing 1,000 inserts in 0.8 ms and 1,000 lookups in 1.0 ms.

We propose refreshing the Parquet copy every night from the SQLite history database using our export and conversion script.

After each refresh, we should verify the row count and record whether the process completed successfully.

If the refresh silently stops, the reports will become outdated and may exclude new maintenance jobs and costs, potentially leading to incorrect decisions.

Best regards,
Our Database Team

# Recommendation Memo Updated

**To:** Lea Winter and Yasmin Kaya
**Subject:** Database strategy for Kortmann's maintenance dashboard

Dear Lea and Yasmin,

We recommend keeping SQLite for operational maintenance records, individual inserts, and lookups, while using DuckDB with ZSTD-compressed Parquet for analytical reports.

Our 2-million-row dataset decreased from 107.43 MB as CSV to 1.38 MB as ZSTD Parquet, a storage reduction of approximately 98.7%.

In our compression comparison, ZSTD was also 41.3% smaller than Snappy (2.35 MB compared with 1.38 MB).

DuckDB was 150.7 times faster for the dashboard query and 119.2 times faster for the monthly report.

However, SQLite performed much better for individual operations, completing 1,000 inserts in 0.8 ms and 1,000 lookups in 1.0 ms.

For regular refreshes, we propose running `uv run python Module06a/to_parquet.py && mv Module06a/history.parquet Module06a/report_history.parquet` every night after the daily data updates; this can currently be run manually and scheduled later.

Each refresh should record its completion time and row count so that failures can be noticed.

If the refresh silently stops, the Parquet file remains available but becomes outdated, meaning new maintenance jobs and costs are missing from reports and could lead to incorrect decisions.

Best regards,
Our Database Team
