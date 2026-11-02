# Module 03 — Database Performance and Query Optimization

# Learning Goals

This module focused on understanding database performance, analyzing SQL queries, and learning how to improve query execution and database security.

By the end of this module, learn how to:

- Read and understand SQLite query execution plans.
- Identify the difference between a table scan and an index search.
- Measure query performance using repeatable benchmarks.
- Understand how indexes affect query execution and performance.
- Recognize SQL injection vulnerabilities and prevent them using parameterized queries.
- Translate SQL queries into relational algebra.

## Introduction

In this module, I worked with a warehouse database containing customer, order, product, and order-line information. My goal was to understand how SQL queries are executed, investigate database performance, and learn how to write safer and more efficient queries.

The main lesson I learned was that a query can return the correct result but still be inefficient or insecure. Understanding how the database executes a query is just as important as writing the query itself.

## Quick Navigation

| Task | What I did | Main evidence |
|---|---|---|
| 1. Explore SQL queries | Examined SQL statements and database query behavior | [SQL notes](sql-notes.md) · [Safari SQL](safari.sql) |
| 2. Benchmark indexes | Compared query performance and execution plans before and after adding indexes | [Benchmark script](bench.py) · [Outputs](outputs/) |
| 3. Investigate SQL injection | Demonstrated an SQL injection vulnerability and tested parameterized queries as a solution | [Injection demo](injection_demo.py) |
| 4. Relational algebra | Translated a dashboard SQL query into relational algebra operations | [SQL notes](sql-notes.md) |

## Task 1 — Explore SQL Queries and Execution Plans

I worked with SQL queries on the warehouse database and examined how SQLite processes them.

I learned how to use `EXPLAIN QUERY PLAN` to understand whether SQLite performs a full table scan or uses an index to find records.

**What I learned:** A query's execution plan helps explain how the database retrieves and processes data.

Evidence: [SQL notes](sql-notes.md) · [Safari SQL](safari.sql)

## Task 2 — Index Benchmarking

I investigated whether adding indexes could improve query performance.

I used Python to run benchmarks, compare execution times, and examine query plans before and after adding indexes.

One important result was that the date index significantly improved the single-day lookup:

- Before the index: approximately 2.011 ms.
- After the date index: approximately 0.092 ms.

However, the dashboard query did not improve significantly with the date index alone. Additional indexes also showed that more indexes do not automatically mean better performance.

**What I learned:** Indexes should be tested with actual queries and measurements. Their usefulness depends on the query and the database structure.

Evidence: [Benchmark script](bench.py) · [Benchmark outputs](outputs/)

## Task 3 — SQL Injection and Parameterized Queries

I investigated how SQL injection can happen when user input is directly inserted into an SQL statement.

In my Python demonstration, I tested normal input, a name containing an apostrophe (`O'Brien`), and an SQL injection payload.

I compared the vulnerable query, which uses string formatting, with a safer query using a parameterized statement and a `?` placeholder.

The demonstration showed that parameterized queries treat user input as data instead of executable SQL.

**What I learned:** User input should not be directly combined with SQL statements. Bound parameters are a safer way to pass values to a query.

Evidence: [SQL injection demonstration](injection_demo.py)

## Task 4 — Relational Algebra

I translated the dashboard SQL query into relational algebra to understand the operations behind the query.

The process involved joining the customer, orders, order-line, and product tables, applying a date filter, grouping the results, calculating distinct customers and total revenue, and sorting the final output.

**What I learned:** Relational algebra helps explain the logical steps behind an SQL query, including joins, selections, projections, grouping, and sorting.

Evidence: [SQL notes](sql-notes.md)

## Main Takeaways

- `EXPLAIN QUERY PLAN` helps understand how SQLite executes a query.
- Indexes can improve performance, but their effects should be measured.
- A full table scan is not always a problem; it depends on the query and database size.
- Parameterized queries help protect applications against SQL injection.
- Relational algebra provides a logical way to understand SQL operations.
- Correctness, performance, and security are all important when working with databases.

## Final Reflection

This module helped me understand that writing SQL is not only about getting the correct result. It is also important to understand how the database executes queries and how performance can be measured. Benchmarking helped me see the actual effect of indexes, while the SQL injection demonstration showed why safe query construction matters. I also found relational algebra useful for understanding the logical structure of more complex SQL queries.

## Reflection 3

[Reflection3](../Reflections/ref03.md)
