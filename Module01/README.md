# Module 01 — Introduction to Databases and SQL

## Learning Goals

By the end of this module, you can:

Explain how this class works — the CBL/PBL philosophy, the portfolio-based project work assessment, and the "moving bar" of a first-time course.
Set up your personal GitHub portfolio from the course template, with a clean first commit and a .gitignore that keeps databases and secrets out of Git.
Set up the entire toolchain reproducibly with uv — one fixed Python plus SQLite, DuckDB, Datasette, and more — on Windows, macOS, or Linux, and verify it.
Explain — with a measurement, not a slide — the difference between an embedded database and a client/server database, and why most local apps should not run a server.
Load real rows into SQLite and query them from Python using bound parameters.
Take a first LLM-generated query, run it, and begin the habit that defines this course: verify before you trust.
+ This is my first database course, so I want to see for myself why embedded databases like SQLite and DuckDB are fine for most local projects and don’t need a server.

one sentence: which dot-command you found most useful, and why.
+ I liked .dump command most because it is always good to have a back up in case something goes wrong.

## Overview

In this module, I learned the basics of working with databases, writing SQL queries, and checking whether query results are correct.

I worked with SQLite databases and machine telemetry data. I also used an AI-generated query as a starting point and tested it instead of automatically trusting the answer.

The main lesson I took from this module was that a query can run successfully but still make incorrect assumptions. Checking the output and testing different conditions are important parts of working with data.

## Quick Navigation

| Task | What I worked on | Evidence |
|---|---|---|
| Task 1 – Portfolio setup | Created my GitHub portfolio and organised the project. | [Root README](../README.md) · [Project configuration](../pyproject.toml) |
| Task 2 – Git and Markdown | Worked with commits, Markdown, portfolio links and pod collaboration. | [Main portfolio](../README.md) |
| Task 3 – Toolchain with uv | Set up Python, SQLite and the required database tools. | [pyproject.toml](../pyproject.toml) · [uv.lock](../uv.lock) · [Verification output](uv-check.txt) |
| Task 4 – SQLite shell | Practised SQLite dot-commands and database export. | My favourite command: `.dump` |
| Task 5 – SQL Island | Practised SQL through an interactive game. | [Answers](sql-island.md) · [Screenshot 1](pictures/sql_island_1.png) · [Screenshot 2](pictures/sql_island_2.png) |
| Task 6 – Telemetry data | Explored machine readings using SQLite and Datasette. | [Datasette screenshot](pictures/datasette-table.png) · [CSV export screenshot](pictures/exported_csv.png) |
| Task 7 – LLM-assisted SQL profiling | Generated, tested and verified an AI-generated query. | [SQL query](task7-llm.sql) · [Run results](outputs/task7-run.txt) · [Query plan](outputs/task7-plan.txt) · [AI verification](ai-verification.md) |

## Task 1 — Portfolio and Development Environment

I set up my database portfolio and worked with the tools needed for the course.

The goal was to have a reproducible environment for working with Python, SQLite, and SQL files. I also learned how to organise the work so that queries, database files and results could be included in my portfolio.

Evidence: [Project configuration](../pyproject.toml)


## Task 2 — Git and Markdown Proficiency

In this task, I worked on organising my portfolio and using Git to track my progress. I created commits with descriptive messages and used Markdown to connect different parts of my portfolio.

I also worked with my pod and exchanged feedback on our tasks. Linking related work makes it easier for someone to navigate between portfolio entries.

Evidence:
- [Main portfolio README](../README.md)
**Course materials**
- [Course syllabus](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/syllabus.md)
- [Course module index](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/00-index.md)


## Task 3 — Setting Up the Development Environment

I used `uv` to set up a reproducible Python environment for the database course.

I installed and checked the required tools, including SQLite, DuckDB and Datasette. I also learned why keeping a fixed Python version and using a lock file is useful when working on different computers.

Evidence:
- [pyproject.toml](../pyproject.toml)
- [uv.lock](../uv.lock)
- [Environment verification](uv-check.txt)
- [uv-check.py](../uv-check.py)

## Task 4 — Working with the SQLite Shell

I practised using SQLite dot-commands to explore tables, inspect schemas and export database content.

My favourite command was `.dump` because it exports the database schema and data as SQL statements, which can be used to recreate the database.

This helped me understand how SQLite can manage and export data directly from the command line.

Evidence:
- [tour.sql](tour.sql)
- [shell-tour.txt](shell-tour.txt)

## Task 5 — Learning SQL with SQL Island

I used SQL Island to practise SQL in an interactive game.

I worked with commands such as `SELECT`, `WHERE`, `ORDER BY` and joins. This helped me understand how tables, rows, columns and queries work together.

The exercises also gave me a chance to practise SQL before working with the larger machine telemetry dataset.

Evidence:
- [SQL Island answers](sql-island.md)

## Task 6 — size and cloud cost

- `telemetry.db`: 10,526,720 bytes, 172,800 rows → ~61 bytes/row
- 86,400 rows/day → ~5.3 MB/day → ~1.9 GB/year

Cloud cost: At about 1.9 GB per year, this dataset fits on any shop-floor PC; in the cloud, Wittkamp would pay a recurring monthly bill for a database server, backups and someone to maintain them, all for one dashboard and one weekly report, while the embedded SQLite file adds no infrastructure cost at all.

http://127.0.0.1:8001/telemetry/readings?machine__exact=cnc-02&_sort_desc=vib_rms 

## Task 7

I asked ChatGPT to calculate the average spindle load per machine for readings after 18:00.

Results and Verification:
- The query returned **43,200 readings**, matching my expected row count.
- `cnc-03` had the highest average spindle load.
- I tested alternative filters and found that comparing the hour as text returned all 172,800 rows.
- `EXPLAIN QUERY PLAN` showed `SCAN readings`, meaning SQLite scans the table to evaluate the query.

Evidence: [Query output](outputs/task7-run.txt) · [Query plan](outputs/task7-plan.txt)


## Main Takeaways

- SQLite allows applications to store and query data without a separate database server.
- SQL can summarise raw data using filtering, grouping and aggregate functions.
- AI-generated SQL should be tested against the real data.
- `EXPLAIN QUERY PLAN` helps explain how SQLite accesses and processes data.
- Expected row counts and alternative filters are useful ways to verify query correctness.
- Clear requirements matter because words such as "overnight" can have more than one interpretation.

## Final Reflection

This module gave me a practical introduction to working with databases and SQL. I learned that understanding the data and checking the results are just as important as writing the query itself.

The most valuable experience was testing an AI-generated query, finding problems with alternative filters, and correcting the conditions instead of accepting the original answer without verification.


- Main takeaway:
The most important lesson from this module was to verify SQL instead of trusting it just because it runs. I checked row counts and query plans, and tested edge cases to see whether the results matched the question. 


## Reflection 1
[Reflection 1](/Reflections/ref01.md)



