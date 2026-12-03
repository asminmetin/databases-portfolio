**On this module since our teammates were not attending to the class, me, Arshia Ziaee, Isa Babayev, and Rayan Slassi worked together.**

# Module 05 – Database Normalization and Denormalization

## Learning Goals

This module gives you the opportunity to explore functional dependencies and normalization and achieve competency in trading schema design against real, measured performance.

By the end of this module, you can:

Derive functional dependencies from a relation and identify candidate keys.
Normalize a relation to 1NF, 2NF, and 3NF, explaining the anomaly each step removes.
Denormalize deliberately to speed up a hot read path, and predict what it costs on writes and storage.
Measure the trade-off: query latency, write cost, and database size — before and after.
Decide, and defend, where a schema should sit on the normalization spectrum for a given workload.


## Overview

In this module, we explored how database normalization improves data consistency and reduces redundancy. We started with a flat maintenance dataset, identified its problems, and then transformed it into a normalized database structure. We also compared different approaches to storing and querying data for reporting purposes.

## Quick Navigation

| Task | What we worked on | Evidence |
|---|---|---|
| Task 1 – See It | We examined the flat table, identified functional dependencies, and discussed normalization problems. | [normalization-notes.md](normalization-notes.md), [image.png](image.png) |
| Task 2 – Break It | We demonstrated update, insertion, and deletion anomalies using SQL. | [Task2-files](Task2-files/), [task02_final_rows.txt](Task2-files/task02_final_rows.txt) |
| Task 3 – Build It | We created a normalized database structure and checked the resulting row counts and relationships. | [build.sql](build.sql), [row_counts.txt](row_counts.txt) |
| Task 4 – Query and Compare | We examined query execution plans and compared reporting approaches using SQL benchmarks. | [report.sql](report.sql), [benchmark.sql](benchmark.sql), [benchmark_results.txt](benchmark_results.txt), [explain-plan.txt](explain-plan.txt) |
| Additional Evidence | We tested price-related queries and stored their results. | [price_it.sql](price_it.sql), [price_it_results.txt](price_it_results.txt), [image-1.png](image-1.png) |

## Task 1 – See It: Understanding the Flat Table

We started by examining a flat maintenance table containing job, machine, technician, and spare-part information.

We identified functional dependencies, including:

- `job_id → machine_id, technician, done_on`
- `machine_id → site`
- `part_no → part_price`
- `(job_id, part_no)` as the composite key for job-part records.

We also discussed how repeated information creates redundancy and can lead to update, insertion, and deletion anomalies.

**Evidence:** `normalization-notes.md`, `image.png`

## Task 2 – Break It: Demonstrating Anomalies

We used SQL statements to demonstrate three problems in the original flat table:

- **Update anomaly:** Changing a machine's site required updating multiple rows.
- **Insertion anomaly:** We inserted a spare part without a corresponding maintenance job, leaving some information incomplete.
- **Deletion anomaly:** Deleting a job-part record also removed the only occurrence of that part's price.

We used separate SQL files to reproduce each scenario and examined the final table contents.

**Evidence:** `Task2-files/00_setup_flat5.sql`, `Task2-files/01_update_anomaly.sql`, `Task2-files/02_insert_anomaly.sql`, `Task2-files/03_delete_anomaly.sql`, `Task2-files/task02_final_rows.txt`

## Task 3 – Build It: Normalization into 3NF

We created a larger dataset containing 200,000 job-part records and transformed the flat structure into separate tables:

- `machine`
- `part`
- `job`
- `job_part`

This structure reduces repeated information and separates data according to its functional dependencies.

We checked the row counts to make sure that the transformation preserved the job-part records. We also tested referential integrity using foreign keys.

**Evidence:** `build.sql`, `row_counts.txt`, `normalize.db`

## Task 4 – Query and Compare

We explored how different database structures affect reporting queries. We used SQL queries and benchmarks to compare performance and inspected the execution plan to understand how SQLite processes queries.

This helped us see that database design is not only about reducing redundancy. It also affects how efficiently data can be retrieved for reporting.

**Evidence:** `report.sql`, `benchmark.sql`, `benchmark_results.txt`, `explain-plan.txt`

## Key Takeaways

Through this module, we learned that normalization helps prevent inconsistent data and makes databases easier to maintain. We also learned that denormalized reporting structures can be useful for analytical queries, although they introduce additional storage and maintenance considerations.

Most importantly, we saw that good database design requires balancing data integrity, maintainability, and query performance.
