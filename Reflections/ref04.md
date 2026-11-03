# Reflection 04 — Database Integrity and Edge Ingestion

## Take-away

I learned how databases can protect data using constraints and triggers. I also understood why UPSERT is useful when the same data is sent more than once.

## What was good?

The trigger exercise was interesting because I could see how the database automatically creates alarms when a vibration value is too high. Testing the ingestion script twice also showed me that duplicate readings can be avoided.

## What was difficult?

Understanding the different constraints and their purposes was sometimes confusing. Testing the errors helped me understand why rules like `NOT NULL`, `CHECK`, and `UNIQUE` are important.

## Exploration and show stoppers

I tested what happens when invalid data is inserted into SQLite. I also compared the time needed to insert 10,000 rows with and without a trigger. The trigger made the process slightly slower, but it also created alarms automatically.

## Interaction with peers and instructors

I worked through the tasks independently and used the course materials to understand the requirements. I also used AI to clarify some concepts and help me with the SQL and Python code.

## How did you verify AI suggestions?

I tested the SQL statements directly in SQLite and checked the error messages. I ran the ingestion script twice and compared the row counts. I also checked the alarm and audit tables to make sure the triggers worked as expected.

## Help and extra work

I used AI to understand the tasks, debug errors, and organize my notes. I also tested database constraints, UPSERT, triggers, and read-only access to understand how SQLite protects and manages data.