# Module 06a — DuckDB and Analytical Workloads

## Round 1 — Build the history

### Objective
Extend the Module 05 reporting table into a larger
historical dataset for analytical database experiments.

### Source
- Database: `Module05/normalize.db`
- Table: `report_jobpart`
- Original rows: 200,000

### Method
- Used Python's built-in SQLite and CSV libraries.
- Generated 10 copies of the original report.
- Shifted each copy by 91 days.
- Added 1,000,000 to job IDs for each new period.
- Exported the original report to CSV.

### Results
- Expected history rows: 2,000,000
- Actual history rows: 2,000,000
- CSV size: 10,805,002 bytes
- SQLite size: 112,685,056 bytes
- Original and first-copy checksums match: True
- SHA-256 checksum:
fd5d96d4a5d491e4205ef39d15c442cee479483dedd86e33b2c84a511078ba75

### What I learned
I learned how to generate a larger historical dataset
reproducibly instead of manually inserting millions of rows.
I also used SHA-256 checksums to verify that the first
historical copy matches the original reporting data.

### Why did we use ten copies?

Because the original report contains 200,000 rows, and ten copies produce 2,000,000 rows.

### How did we check that the data was correct?

We calculated SHA-256 checksums for the original report and the first historical copy. Both checksums were identical.

### Why did we create a CSV file?

It provides an export of the original report that we can use as input for the Parquet conversion and compare across formats.

## Round 2 - CSV to Parquet Conversion

We exported the 2-million-row `report_history` table from SQLite and converted it into Parquet using DuckDB.

| Measurement | Result |
|---|---:|
| Number of rows | 2,000,000 |
| CSV file size | 107.43 MB |
| Parquet file size | 1.38 MB |
| Compression ratio | 77.8× |
| Storage reduction | 98.7% |

Both files contain exactly 2 million rows, so the conversion preserved the dataset.

**Observation:** Parquet requires significantly less storage than CSV for this dataset. We will also investigate how the two formats compare when running analytical queries.

## Task 3 – The Race: SQLite vs. DuckDB

We compared SQLite and DuckDB using two analytical queries on our 2-million-row dataset. We warmed up both engines and performed five interleaved runs. We used the median and recorded the min–max range.

| Query | SQLite median | SQLite range | DuckDB median | DuckDB range | Speed-up |
|---|---:|---:|---:|---:|---:|
| Dashboard | 1,320.4 ms | 1,304.0–1,343.1 ms | 8.8 ms | 8.7–10.4 ms | 150.7× |
| Monthly | 1,078.0 ms | 1,025.5–1,101.6 ms | 9.0 ms | 8.0–10.4 ms | 119.2× |

**Observation:** DuckDB was much faster for both analytical queries. The results show why a column-oriented analytical engine is useful when we need to process millions of records. We also saw that the monthly query had a lower speed-up ratio than the dashboard query.

## Task 4 – The Plan: Understanding Query Execution

We examined the execution plans of DuckDB and SQLite using the same aggregation query.

**DuckDB – EXPLAIN ANALYZE**

- Operator: `TABLE_SCAN` using `READ_PARQUET`
- Rows scanned: 2,000,000
- Columns read: `machine_id`, `site`, `technician`, `part_price`
- Grouping operator: `HASH_GROUP_BY`
- Result: 350 rows
- Total query time in this run: 32.8 ms

**SQLite – EXPLAIN QUERY PLAN**

```text
QUERY PLAN
|--SCAN report_history
`--USE TEMP B-TREE FOR GROUP BY
```

**What we learned:**

DuckDB reads only the four columns needed for the query instead of all seven columns in the dataset. It uses a hash-based grouping operation. SQLite performs a table scan and uses a temporary B-tree for grouping.

We also learned that `EXPLAIN ANALYZE` in DuckDB actually runs the query and reports execution information, while SQLite's `EXPLAIN QUERY PLAN` shows the planned access strategy without execution timings.

This helped us understand why columnar storage is useful for analytical queries.

## Task 5 – The Boundary: Individual Writes and Lookups

We tested 1,000 individual inserts and lookups using SQLite and DuckDB.

| Operation | SQLite | DuckDB |
|---|---:|---:|
| Individual inserts | 0.8 ms | 342.0 ms |
| Individual lookups | 1.0 ms | 143.9 ms |
| Batch inserts (`executemany`) | — | 280.8 ms |

**Observation:** SQLite was much faster for individual transactions. Using `executemany()` improved DuckDB's insert time by approximately 18%, but it was still much slower than SQLite.

We learned that DuckDB is designed for analytical workloads involving large amounts of data, while SQLite is better suited to frequent individual writes and lookups.

For Kortmann, DuckDB would be the wrong engine for an application that constantly inserts or retrieves individual maintenance records. SQLite is the better choice for that workload.

## Task 7 – ZSTD Compression Comparison

We compared Snappy and ZSTD compression using our 2-million-row dataset.

| Format | File size |
|---|---:|
| Snappy | 2.35 MB |
| ZSTD | 1.38 MB |

Both files contain 2,000,000 rows. ZSTD reduced the storage requirement by approximately 41.3% compared with Snappy.

**Observation:** ZSTD produces a considerably smaller file while preserving the same dataset. This is useful when storing or transferring large analytical datasets.
