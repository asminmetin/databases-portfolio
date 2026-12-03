# Module 06a – Analytical Databases: DuckDB and Parquet

## Learning Goals

This module gives you the opportunity to explore analytical (columnar) engines and achieve competency in moving a workload to the right engine.

By the end of this module, you can:

Move a table out of SQLite into Parquet reproducibly, from a script.
Run the same aggregate in SQLite and DuckDB and report the difference honestly (interleaved runs, median).
Read EXPLAIN ANALYZE and name the operator and row count that dominate.
State, with a number, where DuckDB is the wrong engine.
Recommend what moves to the analytical copy and how that copy stays fresh.

## Overview

In this module, we explored the differences between SQLite and DuckDB. We prepared a larger dataset, converted it into Parquet, compared query performance, and investigated when each database is more useful. We also tested compression methods and used our results to make a recommendation for Kortmann Kunststofftechnik GmbH.

## Quick Navigation

| Task | What we worked on | Evidence |
|---|---|---|
| Task 1 – Prepare the Data | We generated a larger history dataset from our original maintenance records and checked its integrity. | [prepare.py](prepare.py), [duckdb-notes.md](duckdb-notes.md) |
| Task 2 – CSV to Parquet | We exported 2 million records and converted them into Parquet using DuckDB with ZSTD compression. | [to_parquet.py](to_parquet.py), [duckdb-notes.md](duckdb-notes.md) |
| Task 3 – The Race | We compared SQLite and DuckDB using two analytical queries and five interleaved runs. | [race.py](race.py), [duckdb-notes.md](duckdb-notes.md) |
| Task 4 – The Plan | We examined DuckDB's execution plan and compared it with SQLite's query plan. | [plan.py](plan.py), [duckdb-notes.md](duckdb-notes.md) |
| Task 5 – The Boundary | We compared individual inserts and lookups and tested DuckDB's `executemany()` method. | [boundary.py](boundary.py), [duckdb-notes.md](duckdb-notes.md) |
| Task 6 – Decide | We wrote a recommendation memo explaining which database should be used for operational work and analytical reporting. | [memo.md](memo.md) |
| Task 7 – Compression | We compared Snappy and ZSTD compression using our 2-million-row dataset. | [duckdb-notes.md](duckdb-notes.md) |
| Reflection | We documented our main findings and learning experience. | [ref06a.md](../Reflections/ref06a.md) |

## Task 1 – Prepare the Data

We started with our existing maintenance records and expanded them into a history dataset containing 2 million rows. We used Python and SQLite to generate the data and checked its integrity using checksums.

**Result:** 200,000 original records were expanded into 2,000,000 history records.

**Evidence:** `prepare.py`, `duckdb-notes.md`

## Task 2 – CSV to Parquet

We exported the 2-million-row history table into CSV and converted it into Parquet using DuckDB.

| Format | File size |
|---|---:|
| CSV | 107.43 MB |
| Parquet (ZSTD) | 1.38 MB |

Both formats contained 2 million records. We saw that Parquet can store the same data using much less space.

**Evidence:** `to_parquet.py`, `duckdb-notes.md`

## Task 3 – The Race

We compared SQLite and DuckDB using dashboard and monthly reporting queries. We performed five interleaved runs and used the median and min–max range.

| Query | SQLite | DuckDB | Speed-up |
|---|---:|---:|---:|
| Dashboard | 1,320.4 ms | 8.8 ms | 150.7× |
| Monthly | 1,078.0 ms | 9.0 ms | 119.2× |

DuckDB was significantly faster for both analytical queries.

**Evidence:** `race.py`, `duckdb-notes.md`

## Task 4 – The Plan

We used DuckDB's `EXPLAIN ANALYZE` to understand how the dashboard query was executed. It scanned 2 million rows but only needed four columns: `machine_id`, `site`, `technician`, and `part_price`. The grouping operation produced 350 rows.

We also checked SQLite's execution plan, which showed a full table scan and a temporary B-tree for grouping.

**Evidence:** `plan.py`, `duckdb-notes.md`

## Task 5 – The Boundary

We tested 1,000 individual inserts and lookups to see where SQLite performs better.

| Operation | SQLite | DuckDB |
|---|---:|---:|
| Individual inserts | 0.8 ms | 342.0 ms |
| Individual lookups | 1.0 ms | 143.9 ms |
| Batch inserts (`executemany`) | — | 280.8 ms |

We learned that SQLite is much better for frequent individual transactions, while DuckDB is better suited to analytical workloads involving large datasets.

**Evidence:** `boundary.py`, `duckdb-notes.md`

## Task 6 – Decide

Based on our results, we recommended keeping SQLite for operational maintenance records and using DuckDB with Parquet for analytical reporting.

Our memo also describes a proposed nightly refresh process and explains the risks of outdated reports if the refresh stops without being noticed.

**Evidence:** `memo.md`

## Task 7 – Compression Comparison

We compared Snappy and ZSTD using the same 2-million-row dataset.

| Format | File size |
|---|---:|
| Snappy | 2.35 MB |
| ZSTD | 1.38 MB |
| Storage reduction | 41.3% |

ZSTD produced a smaller file while preserving all 2 million records.

**Evidence:** `duckdb-notes.md`

## Key Takeaways

We learned that there is no single database that is best for every workload. SQLite is a good choice for individual transactions and operational data, while DuckDB and Parquet are more suitable for analytical queries over large datasets.

We also learned that compression can greatly reduce storage requirements and that query execution plans help explain performance differences.
