# Module 06b – Database Decision Record

**Company:** Kortmann Kunststofftechnik GmbH

## 1. Storage Decisions

| Workload | Engine / Storage | Why we chose it and evidence | Cost accepted | What breaks if stale or missing? |
|---|---|---|---|---|
| Two-year month-end report | DuckDB + Parquet (ZSTD) | Our 6a benchmark showed DuckDB was 150.7× faster for the dashboard query and 119.2× faster for the monthly query. ZSTD Parquet required only 1.38 MB. | Requires a regular export and refresh. Reports may be one day old. | New jobs and costs will be missing until the next successful export. |
| Machine/job ingest every 30 seconds | SQLite | Module 4 demonstrated UPSERT operations, integrity constraints and reliable data handling. | One active writer at a time. Short transactions and retries are needed. | Missing readings create gaps in machine history. Unacknowledged events should be retained and retried. |
| Vendor metadata with changing fields | SQLite with JSON | Our 6b test showed that `json_extract()` uses the expression index, while the `->>` shorthand causes a table scan. | JSON fields need validation, and queries must match the indexed expression. | Missing information, such as calibration dates, must be flagged for review. |
| Dashboard session state | SQLite key-value table | 20,000 writes took 0.034 s in SQLite and 1.265 s in Shelve. Reads took 0.166 s in SQLite and 0.112 s in Shelve. | Shelve was slightly faster for reads, but SQLite offers SQL queries and faster writes. | Users may lose their saved filters or sessions and need to log in again. |
| Concurrent network users (optional) | PostgreSQL shared server | Our SQLite fallback showed `database is locked` for the second writer. The shared PostgreSQL exercise demonstrated the benefit of a central database for multiple clients. | Requires network access, user permissions, credentials and server maintenance. | A server or network outage can prevent all remote clients from accessing the database. |

## 2. Task 1 – Local vs. Remote Observations

We identified three main differences:

- **What becomes easier:** Different users can access the same database from separate devices instead of exchanging database files.
- **What becomes harder:** We need to manage authentication, permissions, network connections and server availability.
- **Additional failure mode:** When the server or network connection stops working, all connected clients can lose access.

**Our SQLite concurrency test**

We tested two connections writing to the same SQLite database. Writer A started a `BEGIN IMMEDIATE` transaction and updated machine 1. Writer B attempted the same update but received `database is locked`.

After A committed, B retried successfully, and the final counter was 2.

This showed us that concurrent writes need to be handled properly. PostgreSQL provides row-level locking for concurrent transactions, while our SQLite experiment demonstrated writer contention.

## 3. ACID, BASE and CAP

SQLite and PostgreSQL provide ACID transactions to protect data consistency and reliability.

BASE describes a different approach where a distributed system can allow temporary inconsistency and become consistent later.

The CAP theorem concerns distributed systems during a network partition, when consistency and availability cannot both be guaranteed in every case.

A stopped PostgreSQL server is an availability problem, but it does not automatically demonstrate a CAP partition.

## 4. If Kortmann Could Run Only One Engine

We would choose **SQLite** because it can handle the main operational data, vendor JSON and dashboard sessions in one relational system.

The first weakness would be large analytical reports. Our 6a benchmark showed that DuckDB was approximately 120–151 times faster for the tested analytical queries.

SQLite would therefore be a reasonable starting point for the operational system, but it would not be our preferred solution for large month-end reports.

## 5. Task 3 – Defence and Discussion

**Question from the other pod:**

How would you know if the Parquet refresh failed and the report was showing outdated information?

**Our answer:**

We would record the last successful refresh time and check the row count after each export. This would help us notice missing or outdated data.

**Where do we duplicate data?**

We keep the operational records in SQLite and create a separate Parquet copy for reporting. SQLite remains the source of truth, and the reporting copy needs regular updates.

**Who is responsible for refreshing it?**

A scheduled reporting job should run after the daily data updates. At the moment, our export is a manual process rather than an automated scheduled pipeline.

**What happens when two people write at the same time?**

Our SQLite test showed that one writer can temporarily block another. The second transaction must retry after the first commits. For direct access from multiple devices, a shared PostgreSQL server is more suitable than sharing a SQLite file over a network.

**Why use a database instead of spreadsheets?**

We need relationships between machines, jobs, parts and users, as well as constraints, transactions, indexes and queries across many records. A spreadsheet would make these relationships and consistency rules harder to manage.

### Decision changed after the discussion

We added a last-successful-refresh timestamp and a row-count check to the reporting process.

**Reason:**

We realised that a report can look correct even when its data is old. These checks would help us notice a failed refresh earlier.

### Final conclusion

Our decision is to use different storage systems for different workloads instead of trying to make one database handle everything equally well. SQLite remains our main operational database, while DuckDB and Parquet support analytical reporting.