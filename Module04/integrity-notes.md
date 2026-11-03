# Module 04 — Database Integrity Notes

## 1. The purpose of database integrity

Database integrity means keeping data accurate, valid, and consistent.

In an industrial IoT system, sensors may send incorrect, unrealistic, or unexpected values. The database should enforce rules to prevent invalid data from being stored, even if the application makes a mistake.

## 2. Three layers of integrity

### Entity integrity
Ensures that every row can be uniquely identified and that required values are provided.

SQL mechanisms:
- PRIMARY KEY
- NOT NULL
- UNIQUE

### Referential integrity
Ensures that relationships between tables point to existing records.

SQL mechanism:
- FOREIGN KEY

### Semantic (domain) integrity
Ensures that values make sense according to business or physical rules.

SQL mechanisms:
- CHECK
- Generated columns
- Triggers

## 3. Additional SQLite features

- STRICT tables enforce compatible data types.
- Generated columns calculate values from other columns.
- Triggers execute automatically when database events occur.
- UPSERT handles conflicting records using ON CONFLICT.

## 4. SQLite access control

SQLite does not provide server-style users and roles with GRANT permissions.

Instead, access can be controlled using:
- Operating-system file permissions.
- Read-only database connections.
- PRAGMA query_only.
- Views that expose selected data.

## 5. LLM questions and verification

### 1. Three integrity layers

- Entity integrity: PRIMARY KEY, NOT NULL and UNIQUE.
- Referential integrity: FOREIGN KEY.
- Domain integrity: CHECK and STRICT.

CHECK cannot replace FOREIGN KEY because it cannot enforce relationships between tables.

### 2. Unguarded integrity layer

The t_strict table has no FOREIGN KEY for sensor_id. Therefore, it can accept a sensor ID that does not exist in another table.

### 3. CHECK versus triggers

CHECK validates a condition on a row. A trigger can perform additional database operations, such as inserting an alarm into another table when a vibration reading exceeds a threshold.

### 4. BEFORE versus AFTER triggers

BEFORE triggers execute before the operation is completed and can reject it using RAISE(ABORT). AFTER triggers execute after a successful operation and are useful for alarms and audit records.

### 5. Foreign keys per connection

PRAGMA foreign_keys is configured separately for each SQLite connection. A new connection does not automatically inherit the setting. If foreign key enforcement is disabled, invalid relationships may be inserted.

## TASK A: Unrestricted table experiment

I created a table without constraints and inserted three invalid records.

| Sensor ID | Metric | Value | Problem |
|---|---|---|---|
| 1 | temp_c | 9000 | Unrealistic temperature |
| 1 | temp_c | hot | Text stored in a REAL column |
| 2 | bogus | -500 | Invalid metric and unrealistic value |

SQLite accepted all three records without returning an error.

This demonstrates that an unrestricted SQLite table does not automatically enforce business rules or prevent invalid values. Even a column declared as REAL can store text when the table is not STRICT.

**NULL and plausible-but-wrong values**

#### CHECK and NULL

I created a separate table with a CHECK constraint but without NOT NULL.

SQLite accepted NULL even though the condition was `value > 0`.

This shows that CHECK alone does not prevent NULL values. If a value must always be provided, NOT NULL must also be used.

#### Plausible-but-wrong values

I inserted a vibration reading with a value of -0.1.

SQLite accepted it because it was inside the general allowed range of -273.15 to 5000.

However, vibration RMS cannot logically be negative. This demonstrates that a general CHECK constraint may not enforce all metric-specific business rules.

A more precise constraint should check the allowed range for each metric.

#### Rejected statements and exact errors

| Test | Integrity rule | Exact SQLite error |
|---|---|---|
| Value 9000 | CHECK | CHECK constraint failed: value BETWEEN -273.15 AND 5000 (19) |
| Text 'hot' in REAL | STRICT | cannot store TEXT value in REAL column t_strict.value (19) |
| Invalid metric 'bogus' | CHECK | CHECK constraint failed: metric IN ('temp_c', 'vib_rms', 'spindle_load') (19) |
| NULL metric | NOT NULL | NOT NULL constraint failed: t_strict.metric (19) |
| Duplicate reading ID | PRIMARY KEY | UNIQUE constraint failed: t_strict.reading_id (19) |
| Value -300 | CHECK | CHECK constraint failed: value BETWEEN -273.15 AND 5000 (19) |
| NULL value | NOT NULL | NOT NULL constraint failed: t_strict.value (19) |

## Task B: Integrity discussion

### Most surprising result

The most surprising result was that SQLite accepted a negative vibration RMS value (-0.1). The value was within the general numerical range, but it was not logically valid for that metric.

### Most difficult constraint to understand

The most interesting behaviour was the interaction between CHECK and NULL. A CHECK condition does not reject NULL by itself. NOT NULL must be added when a value is mandatory.

### Main lesson

Database integrity requires several layers working together. STRICT, NOT NULL, PRIMARY KEY, UNIQUE, CHECK, FOREIGN KEY and triggers each protect against different types of invalid data.

## Task 1 — Edge database constraints

I created the sensor and reading tables using STRICT mode and different integrity constraints.

### Successful insertion

I inserted two sensors and one temperature reading.

The generated column energy_j automatically calculated 41.5 from value * interval_s.

### Rejected statements

| Test | Constraint | Exact error |
|---|---|---|
| Temperature 9000 | CHECK | Error: stepping, CHECK constraint failed: value >= -273.15 AND value <= 5000 (19) |
| Text 'hot' in REAL | STRICT | Error: stepping, cannot store TEXT value in REAL column reading.value (19) |
| Sensor ID 99 | FOREIGN KEY | Error: stepping, FOREIGN KEY constraint failed (19) |
| Duplicate machine and metric | UNIQUE | Error: stepping, UNIQUE constraint failed: sensor.machine_id, sensor.metric (19) |

All four invalid records were rejected successfully.

## Task 2 — UPSERT and edge ingestion

I created a unique index on (sensor_id, ts) to prevent duplicate readings from the same sensor at the same timestamp.

I implemented UPSERT using ON CONFLICT(sensor_id, ts) DO UPDATE. This updates an existing reading instead of inserting a duplicate.

I also created ingest.py, which reads readings.csv using Python's csv module and inserts the records with executemany().

### Idempotency test

I ran the Python ingestion script twice.

Both executions processed 3 readings.

The final database still contained exactly 3 records:

| Reading ID | Sensor ID | Timestamp | Value |
|---|---|---|---|
| 1 | 1 | 08:00:00 | 42.0 |
| 2 | 1 | 08:01:00 | 43.2 |
| 3 | 2 | 08:02:00 | 2.7 |

The first reading was updated from 41.5 to 42.0. No duplicate records were created.

This demonstrates idempotent data ingestion.

## Task 3 — Triggers and benchmark

### Alarm trigger

Created an AFTER INSERT trigger on the reading table.

When a new reading belongs to a vibration sensor (`vib_rms`) and its value is greater than 2.0, the trigger automatically inserts an alarm into the alarm table.

Test result:
- Inserted a vibration reading with value 2.7.
- The alarm table received a new record.
- Alarm reason: `vibration over 2.0 mm/s`.

### Audit trigger

Created an AFTER UPDATE trigger on the reading table.

When a reading's value changes, the trigger records the reading ID, old value, new value, and change timestamp in the audit table.

Test result:
- Old value: 2.7
- New value: 1.4
- The audit table recorded the change successfully.

### Trigger performance benchmark

Inserted 10,000 readings with and without the alarm trigger.

| Measurement | Without trigger | With trigger |
|---|---:|---:|
| Insertion time | 0.0058 s | 0.0156 s |
| Alarms created | 0 | 10,000 |

Additional time caused by the trigger: 0.0098 seconds.

The trigger made insertion slower because SQLite had to check every new reading and create an alarm when the condition was met. However, it automatically enforced the alarm rule.

## Task 4 — SQLite access control

Created the `machine_health` view to summarize the peak reading and number of readings for each machine and metric.

The view returned:

- `cnc-01`, `temp_c`: peak 43.2, 2 readings.
- `cnc-01`, `vib_rms`: peak 2.7, 2 readings.

Changed the database file permissions to read-only using `chmod 444`.

The read-only connection successfully executed a SELECT query. A DELETE attempt failed with:

`Error: stepping, attempt to write a readonly database (8)`

This demonstrates that SQLite can restrict access through file permissions and read-only connections.

**SQLite vs PostgreSQL:**

SQLite does not provide server-style user roles and GRANT permissions. Access is mainly controlled through operating-system file permissions and read-only connections. PostgreSQL supports database users, roles, and GRANT statements, allowing more detailed permissions for different users. SQLite is practical for a local edge device, while PostgreSQL is more suitable when multiple users need different access levels.
