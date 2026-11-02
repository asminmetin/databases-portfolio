# Module 02 — Database Schema Audit and Data Contracts

# Learning Goals

This module gives you the opportunity to explore conceptual data modeling and requirements analysis and achieve competency in reading, critiquing, and formalizing a data model.

By the end of this module, you can:

Reconstruct an ER/EER model (entities, attributes, keys, relationships, cardinalities) from an undocumented SQL schema.
Identify integrity defects — missing foreign keys, orphan rows, redundant data, normalization violations — with queries, not intuition.
Distinguish an entity relationship from an attribute, and a surrogate key from a natural key, and justify the choice.
Express a schema as a code-first data contract (Pydantic / SQLAlchemy) that an application can enforce.
Write the requirements the schema forgot: the business rules nobody encoded.

In this module, I worked with a legacy maintenance database for a machine shop. My goal was to understand how the existing tables were connected, identify data-quality problems, and design a better structure to prevent these problems in the future.

The main lesson was that a database can contain data that looks usable but is not reliable because important rules are missing.

## Introduction

In this module, I worked with a legacy maintenance database for a machine shop. My goal was to understand how the existing tables were connected, identify data-quality problems, and examine weaknesses in the database structure.

The main lesson I learned was that a database can contain data that looks usable but is not necessarily reliable because important rules and relationships are missing.

## Quick Navigation

| Task | What I did | Main evidence |
|---|---|---|
| 1. Inspect the database | Examined the legacy tables and their contents | [Setup SQL](setup_legacy.sql) |
| 2. Audit the schema | Identified entities, intended keys, and relationships | [ER audit](er-audit.md) |
| 3. Check data integrity | Used SQL queries to find inconsistent and duplicate data | [Defect queries](defects.sql) · [Task B proof](task-b-proof.sql) · [Outputs](outputs/) |

## Task 1 — Inspect the Legacy Database

I examined the `machine`, `part`, and `maint_job` tables in the legacy database.

The tables contained information about machines, spare parts, and maintenance jobs. However, the schema had almost no declared primary keys or foreign keys, so many relationships depended on text values matching between tables.

**What I learned:** Having related information in different tables does not automatically mean that the database correctly enforces their relationships.

Evidence: [Setup SQL](setup_legacy.sql)

## Task 2 — ER Audit and Relationships

I reconstructed the intended entities and relationships and checked them against the sample data.

The main relationships were:

- One machine can have multiple maintenance jobs.
- One technician can perform multiple maintenance jobs.
- One maintenance job can use multiple parts, and one part can be used in multiple jobs.

The last relationship is many-to-many and should be represented using a separate junction table.

I also identified that technician information was stored directly in the maintenance job records instead of being represented by a separate entity.

**What I learned:** An ER model helps make hidden relationships and missing database structures easier to understand.

Evidence: [ER audit](er-audit.md)

## Task 3 — Data Integrity Problems

I used SQL queries to identify problems in the existing data rather than relying only on assumptions about the schema.

| Problem | Finding |
|---|---|
| Missing machine reference | Maintenance job 3 refers to `cnc-05`, which does not exist in the machine table. |
| Duplicate part number | `P-1003` occurs twice. |
| Incorrect data type | Part prices are stored as text instead of a numeric type. |
| Invalid date value | The machine `RANDOM-NAME` has `unknown` as its installation date. |
| Poor relationship structure | `parts_used` stores multiple part numbers in one cell. |

These problems can lead to missing join results, duplicate records, and incorrect calculations.

**What I learned:** SQL queries can reveal problems that are not obvious from simply looking at the table structure. It is important to prove data-integrity problems with queries rather than relying on assumptions.

Evidence: [Defect queries](defects.sql) · [Task B proof](task-b-proof.sql) · [Query outputs](outputs/)

## Main Takeaways

- Primary keys identify records uniquely.
- Foreign keys help prevent references to records that do not exist.
- A junction table is the proper way to represent a many-to-many relationship.
- Correct data types and constraints improve the reliability of queries and calculations.
- SQL queries help identify actual problems in a database instead of relying only on its structure.

## Final Reflection

This module helped me understand why it is important to examine both the data and the database structure. By using SQL queries, I could identify actual integrity problems instead of just assuming that the schema was correct. I also learned how missing constraints and poorly structured relationships can affect the reliability of a database.

## Reflection 2
[Reflection 2](/Reflections/ref02.md)


