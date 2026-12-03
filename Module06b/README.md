# Module 06b – Polyglot Persistence and Database Decisions

## Learning Goals

By the end of this module, you can:

Store semi-structured data (JSON) in SQLite and query it with json_extract/json_each and an expression index.
Implement and evaluate a key-value access pattern against SQLite.
Explain ACID vs. BASE and the CAP theorem in terms of the systems you actually ran.
Choose an engine per workload and defend the choice with a measurement.
Say what changes — and what gets harder — when the same data lives on a server.

## Overview

In this module, we explored different ways of storing data and compared local and remote databases. We worked with JSON in SQLite, tested key-value storage, and examined what happens when two connections try to write at the same time.

We then used our results from previous modules to decide which database technology fits each workload at Kortmann Kunststofftechnik GmbH.

## Quick Navigation

| Task | What we worked on | Evidence |
|---|---|---|
| Task 1 – The Boundary | Compared local and remote database access and tested two concurrent SQLite writers. | [`concurrency.py`](concurrency.py), [`concurrency_results.txt`](concurrency_results.txt), observations below |
| Task 2 – JSON Metadata | Stored vendor information as JSON, extracted values and tested an expression index. | [`json_bench.py`](json_bench.py), [`json_bench_results.txt`](json_bench_results.txt) |
| Task 2 – Key-value Storage | Compared Shelve and SQLite using 20,000 dashboard sessions. | [`kv_compare.py`](kv_compare.py), [`kv_compare_results.txt`](kv_compare_results.txt) |
| Task 3 – Database Decision | Compared storage options and chose an engine for each Kortmann workload. | [`decision-record.md`](decision-record.md) |
| Project Ticket | Proposed Makersphere as our university Maker Space Management System. | [`project-ticket.md`](project-ticket.md) |
| Reflection | Recorded what we learned and how we verified our work. | [`ref06b.md`](../Reflections/ref06b.md) |

## Task 1 – The Boundary: Local vs. Remote

We explored the differences between using a local SQLite database and a shared PostgreSQL server.

**Our three observations:**

- **What became easier:** Different users can access the same central database from separate devices instead of exchanging database files.
- **What became harder:** Authentication, permissions, network connections and server availability need to be managed.
- **Additional failure mode:** If the database server or network connection goes down, remote clients can lose access to the database.

**SQLite concurrency test**

We used two connections to the same SQLite database. Writer A started a `BEGIN IMMEDIATE` transaction and updated machine 1. Writer B tried to make the same update but received `database is locked`.

After Writer A committed, Writer B retried successfully.

**Result:** The final `parts_produced` value was 2, confirming that both updates were completed.

The SQLite test was our own experiment. The PostgreSQL observations and server shutdown demonstration were based on the course and pod material.

**Evidence:** `concurrency.py`, `concurrency_results.txt`

## Task 2 – JSON Vendor Metadata

We created a SQLite table with a JSON column called `meta` to store flexible vendor information.

We used:

- `json_extract()` to retrieve JSON values.
- `->>` to extract scalar values.
- `json_each()` to expand JSON objects into rows.
- `CHECK (json_valid(meta))` to require valid JSON.
- An expression index to improve searches by vendor.

We inserted 1,000 device records and compared two execution plans.

| Query expression | Observed plan |
|---|---|
| `json_extract(meta, '$.vendor')` | `SEARCH device USING INDEX ix_device_vendor` |
| `meta ->> 'vendor'` | `SCAN device` |

We learned that SQLite used the expression index only for the matching `json_extract()` expression. The alternative shorthand caused a table scan.

**Evidence:** `json_bench.py`, `json_bench_results.txt`

## Task 2 – Key-value Storage

We compared Python's `shelve` with SQLite using 20,000 dashboard sessions.

| Operation | Shelve | SQLite |
|---|---:|---:|
| Set 20,000 sessions | 1.265 s | 0.034 s |
| Get 20,000 sessions | 0.112 s | 0.166 s |

SQLite was approximately 37 times faster for writes in our test, while Shelve was approximately 1.5 times faster for reads.

We chose SQLite because it performed much better for writing in our benchmark and also supports SQL queries across sessions, such as counting how many users selected a particular filter.

The write comparison used SQLite `executemany()` inside a transaction, while Shelve used individual key assignments.

**Evidence:** `kv_compare.py`, `kv_compare_results.txt`

## Task 3 – The Database Decision

We used our results from Modules 04, 05, 06a and 06b to choose storage for the different Kortmann workloads.

| Workload | Our decision | Main reason |
|---|---|---|
| Machine/job ingestion | SQLite | Supports local transactions, constraints and UPSERT. |
| Two-year month-end reports | DuckDB + Parquet | Much faster for large analytical queries. |
| Vendor metadata | SQLite + JSON | Allows flexible fields without repeated table changes. |
| Dashboard sessions | SQLite | Faster writes in our benchmark and supports SQL queries. |
| Concurrent network users | PostgreSQL when shared access is required | Provides a central database for multiple clients. |

**Our one-engine decision:** We would choose SQLite if Kortmann could only use one engine. It supports the main operational workload, vendor metadata and dashboard sessions. Large analytical reports would be the first weakness because our Module 06a benchmarks showed that DuckDB was approximately 120–151 times faster for the tested queries.

Our decision record also covers ACID, BASE, CAP, data duplication, refresh responsibility and concurrency.

**Evidence:** `decision-record.md`

## Project Ticket – Makersphere

We proposed **Makersphere – University Maker Space Management System** as a possible final project.

The system would manage student access, machine training and reservations for equipment such as 3D printers and laser cutters.

Our main actors are students, lab managers and mentors. The first query would identify certified students who have not used the laser cutter in the last 60 days.

We expect approximately 10,000–20,000 records using booking exports or reproducible generated data.

**Evidence:** `project-ticket.md`

## Key Takeaways

We learned that different database technologies are useful for different workloads. SQLite works well for local operational data, DuckDB is better for large analytical queries, and JSON provides flexibility for semi-structured information.

We also learned that database decisions should be based on actual measurements and requirements rather than assuming that one engine is always better.

## Reflection

Our learning experience and the main difficulties we encountered are documented in the Module 06b reflection.

**Evidence:** [`Reflections/ref06b.md`](../Reflections/ref06b.md)

## Generated Files and Git

Database files and temporary storage files are generated locally and should not be committed to GitHub.

Our `.gitignore` rules include:

```gitignore
*.db
Module06b/sessions*
```

The `*.db` rule excludes generated databases such as `polyglot.db` and `sessions.db`. The `Module06b/sessions*` rule also excludes possible Shelve files such as `sessions.dat`, `sessions.dir` and `sessions.bak`.

We keep the Python scripts, result files, decision record, project ticket and reflection in GitHub so the work can be reviewed and reproduced.