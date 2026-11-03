# Module 04 — Database Integrity and Edge Ingestion

# Learning Goals

This module gives you the opportunity to explore data-definition, manipulation, and integrity and achieve competency in enforcing rules where the data lives.

By the end of this module, you can:

- Create tables with the full constraint toolkit: NOT NULL, UNIQUE, CHECK, PRIMARY KEY, FOREIGN KEY, and STRICT typing.
- Use generated columns to derive values at the engine instead of in application code.
- Write triggers that enforce domain rules and maintain audit/rollup tables automatically.
- Use DML correctly — including UPSERT (ON CONFLICT) for idempotent edge ingestion.
- Reason about access control (DCL): who may read or write, and how that maps from server GRANTs to an embedded, local-first world. 

## Introduction

In this module, I worked with a local edge database that stores sensor readings from a machine. The main goal was to make sure that incoming data is valid, prevent duplicate readings, and automatically detect important events such as high vibration values.

The main lesson I learned was that a database should not simply store incoming data. It should also protect the data, enforce rules, and handle repeated or incorrect entries safely.

## Quick Navigation

| Task | What I did | Main evidence |
|---|---|---|
| A. Database integrity | Tested invalid data and different database constraints | [Integrity notes](integrity-notes.md) |
| B. Integrity concepts | Explored entity, referential, and domain integrity, foreign keys, and triggers | [Integrity notes](integrity-notes.md) |
| 1. Constraints and generated columns | Created sensor and reading tables with constraints and a generated column | [Integrity notes](integrity-notes.md) |
| 2. UPSERT and edge ingestion | Imported CSV readings using Python and tested duplicate prevention | [Ingestion script](ingest.py) · [Readings CSV](readings.csv) |
| 3. Triggers and benchmarking | Created alarm and audit triggers and compared insertion performance | [Benchmark script](bench_triggers.py) · [Integrity notes](integrity-notes.md) |
| 4. Access control | Created a database view and tested read-only access | [Integrity notes](integrity-notes.md) |

## Task A — Database Integrity

I first created a table without constraints to see how SQLite handles invalid data. It accepted values such as text in a numeric column and values outside a reasonable range.

After that, I created a `STRICT` table and added constraints such as `NOT NULL`, `CHECK`, and `PRIMARY KEY`. I tested different invalid entries and recorded the error messages.

I also tested why `CHECK` alone does not prevent NULL values and why different constraints are needed.

**What I learned:** Constraints help prevent invalid data from entering a database. Different constraints protect against different types of errors.

Evidence: [Integrity notes](integrity-notes.md)

## Task B — Integrity Concepts

I explored the differences between entity integrity, referential integrity, and domain integrity.

I also learned how foreign keys connect tables and how triggers can enforce rules that cannot be handled by a simple `CHECK` constraint.

**What I learned:** Database integrity has different layers, and using the correct combination of constraints and triggers makes the database more reliable.

Evidence: [Integrity notes](integrity-notes.md)

## Studio Task 1 — Constraints and Generated Columns

I created the `sensor` and `reading` tables in the edge database.

I used `STRICT` tables, primary keys, foreign keys, `UNIQUE`, `NOT NULL`, and `CHECK` constraints. I also created a generated column called `energy_j`, which calculates energy using the reading value and time interval.

I tested invalid inserts to make sure the database rejected incorrect values and references.

**What I learned:** The database can automatically check incoming data and calculate generated values without needing to do everything in Python.

Evidence: [Integrity notes](integrity-notes.md)

## Studio Task 2 — UPSERT and Edge Ingestion

I created a unique index on `(sensor_id, ts)` to prevent duplicate readings from the same sensor at the same time.

I then used `ON CONFLICT` to update an existing reading instead of inserting a duplicate. I also created a Python script that reads sensor data from a CSV file and inserts it into SQLite.

I ran the ingestion script twice and confirmed that the number of records remained unchanged.

**What I learned:** UPSERT makes data ingestion more reliable because repeated data can be processed without creating duplicate records.

Evidence: [Ingestion script](ingest.py) · [Readings CSV](readings.csv) · [Integrity notes](integrity-notes.md)

## Studio Task 3 — Triggers and Benchmarking

I created two triggers:

- An alarm trigger that automatically creates an alarm when a vibration reading exceeds 2.0 mm/s.
- An audit trigger that records changes when a reading value is updated.

I tested both triggers and then compared the performance of inserting 10,000 rows with and without the alarm trigger.

The results were:

- Without trigger: approximately 0.0058 seconds.
- With trigger: approximately 0.0156 seconds.
- Additional time: approximately 0.0098 seconds.

The trigger created 10,000 alarms for 10,000 qualifying readings.

**What I learned:** Triggers make it possible to automate database actions, but they also add some extra processing time.

Evidence: [Benchmark script](bench_triggers.py) · [Integrity notes](integrity-notes.md)

## Studio Task 4 — SQLite Access Control

I created a view called `machine_health` to summarize sensor readings, including the maximum value and number of readings for each machine and metric.

I also changed the database file permissions to read-only and tested whether I could still read data while preventing changes.

The SELECT query worked, but the DELETE statement was rejected.

I also compared SQLite access control with PostgreSQL, which supports more detailed user roles and permissions through `GRANT` statements.

**What I learned:** SQLite can restrict access using file permissions and read-only connections, while PostgreSQL provides more detailed access control for different users.

Evidence: [Integrity notes](integrity-notes.md)

## Main Takeaways

- Constraints help protect the database from invalid data.
- `STRICT` tables provide stronger data type enforcement.
- Generated columns can calculate values automatically.
- UPSERT prevents duplicate records during repeated data ingestion.
- Triggers can automatically create alarms and audit records.
- Triggers add processing work, so their performance impact should be measured.
- SQLite supports read-only access, while PostgreSQL offers more advanced user permissions.

## Final Reflection

This module helped me understand how databases can protect and manage data instead of only storing it. Testing constraints and triggers made it easier to understand how database rules work in practice. I also learned why UPSERT is useful when data is sent repeatedly and how read-only access can protect a database from unwanted changes.

## Reflection 4

[Reflection 4](../Reflections/ref04.md)

## Screenshots:
![Task1-evidence](the constraints work.png)

![Task2-evidence](UPSERT and edge ingestion.png)

![Task3-evidence](Triggers and benchmark.png)

![Task4-evidence](SQLite access control.png)