# 1. Entities, attributes, and intended primary keys:
**Entities:** 1.Machine, 2.Part, 3.Maintenance Job, 4.Technician
**Attributes:** 1.machine_name, serial_no, site, installed, 2.part_no, description, unit_price, 3.job_id, machine_name, technician, done_on, parts_used, 4.technician_name (stored in maint_job.technician)
**Intended primary keys:** 1.machine_name (inferred from maint_job.machine_name), 2.part_no (natural key), 3.job_id, 4.technician_id (would need to be added)
# 2.ER Diagram: ![Reconstructed ER Diagram](MAINTENANCE_JOB_PART.png)


# 3.Cardinalities checked against the sample data: 
**Parts used per job:**

SELECT job_id, parts_used,
       CASE
         WHEN parts_used IS NULL OR TRIM(parts_used) = '' THEN 0
         ELSE LENGTH(parts_used) - LENGTH(REPLACE(parts_used, ',', '')) + 1
       END AS n_parts
FROM maint_job
ORDER BY job_id;

| `job_id` | `parts_used` | `n_parts` |
|---:|---|---:|
| 1 | `P-1001,P-1002` | 2 |
| 2 | `P-1003` | 1 |
| 3 | `P-1001` | 1 |
| 4 | `NULL` | 0 recorded |

How many jobs record more than one part?

SELECT COUNT(*) AS jobs_with_multiple_parts
FROM maint_job
WHERE parts_used IS NOT NULL
  AND TRIM(parts_used) <> ''
  AND LENGTH(parts_used) - LENGTH(REPLACE(parts_used, ',', '')) + 1 > 1;

  Result: 1 job (job 1). This suggests a many-to-many relationship between maintenance jobs and parts, hidden inside parts_used; however, the list does not enforce valid part references or prevent duplicated part numbers in a list.

  **Jobs per machine:** 
  
  SELECT m.machine_name, COUNT(j.job_id) AS job_count
FROM machine AS m
LEFT JOIN maint_job AS j ON j.machine_name = m.machine_name
GROUP BY m.machine_name
ORDER BY m.machine_name;

| `machine_name` | `job_count` |
|---|---:|
| `RANDOM-NAME` | 0 |
| `cnc-01` | 2 |
| `cnc-02` | 1 |
| `cnc-03` | 0 |

One job refers to a machine that does not exist:

SELECT j.job_id, j.machine_name
FROM maint_job AS j
LEFT JOIN machine AS m ON m.machine_name = j.machine_name
WHERE m.machine_name IS NULL;

Result: job 3 refers to cnc-05. Therefore the intended one-to-many Machine–MaintenanceJob relationship is only implied by matching text and is not enforced by a foreign key.

**Jobs per technician:**

SELECT technician, COUNT(*) AS job_count
FROM maint_job
WHERE technician IS NOT NULL
GROUP BY technician
ORDER BY technician;

| `technician` | `job_count` |
|---|---:|
| `Beier` | 2 |
| `Klaas` | 1 |
| `Werther` | 1 |

There are 3 distinct technician names in 4 jobs. This supports the intended one-to-many Technician–MaintenanceJob relationship, but technicians are stored as names in the job table rather than as a separate entity with a key.

**Duplicate part numbers:**

SELECT part_no, COUNT(*) AS occurrences
FROM part
GROUP BY part_no
HAVING COUNT(*) > 1;

Result: P-1003 occurs twice. There are 4 part rows but only 3 distinct part_no values, so part_no is not currently a reliable primary key.

# 4. Which relationship types are modeled or hidden?:
- 1:1: No separate 1:1 relationship is modeled. serial_no is just an attribute of Machine; the schema does not model a separate nameplate entity.
- 1:n: Machine–MaintenanceJob and Technician–MaintenanceJob are implied by repeated text values, but neither relationship is enforced by declared keys or foreign keys.
- m:n: MaintenanceJob–Part is hidden inside the comma-separated parts_used column; a junction table such as MAINTENANCE_JOB_PART(job_id, part_no) is needed.

# Task 2

## Integrity defects (proved)
Full output: [task2-defects.txt](outputs/task2-defects.txt)

| No. | Defect | What the query showed | Production impact |
|---|---|---|---|
| 1 | Orphan maintenance job | Job 3 refers to `cnc-05`, which does not exist in the machine table. | Maintenance history cannot be connected to a known machine. |
| 2 | Duplicate part number | `P-1003` appears twice in the part table. | Joins can return duplicate rows and incorrect totals. |
| 3 | Price stored as text | Text comparison gives different results from numeric comparison. | Price filters and cost calculations can be incorrect. |
| 4 | Invalid installation date | Machine `RANDOM-NAME` has `unknown` as its installation date. | Machine age and warranty reports cannot use this value reliably. |
| 5 | Comma-separated parts | Job 1 stores `P-1001,P-1002` in one cell. | Individual parts cannot be joined and validated correctly. |


# Task 3

## Contract: which line fixes which defect
| No. | Defect | Solution in contract.py | Enforced by |
|---|---|---|---|
| 1 | Orphan maintenance job | `ForeignKey("machine.machine_id")` | Database |
| 2 | Duplicate part number | `Column("part_no", String, primary_key=True)` | Database |
| 3 | Price stored as text | `Column("unit_price", Numeric(9, 2), nullable=False)` | Database schema |
| 4 | Invalid installation date | `installed: date` and `Column("installed", Date, nullable=False)` | Pydantic and database schema |
| 5 | Comma-separated parts | `part_nos: list[str]` and the separate `job_part` table | Pydantic and database structure |


## Model vs. database constraints
| Rule | Pydantic (Application Model) | Database (SQLAlchemy) | Why? |
|---|---|---|---|
| Machine ID | Checks that the ID is at least 1. | Primary key identifies each machine. | Prevents invalid IDs and duplicate records. |
| Serial number | Checks the length and `SN-` prefix. | UNIQUE constraint prevents duplicate serial numbers. | Validates the format and uniqueness. |
| Dates | Checks that dates are valid. | DATE columns store the date values. | Prevents invalid date input and defines the correct data type. |
| Machine reference | Does not check whether the machine exists. | Foreign key connects jobs to machines. | Prevents references to missing machines. |
| Parts used | Represents parts as a list. | `job_part` stores each job-part relationship in a separate row. | Avoids storing multiple values in one cell. |
| Part number | No separate validation required here. | Primary key ensures each part number is unique. | Prevents duplicate part records. |
| Unit price | No additional price validator in this version. | NUMERIC(9, 2) defines the intended numeric type. | Stores prices as numeric values instead of text. |


## Why Use Both?

Pydantic validates data before it reaches the database and helps catch mistakes early. SQLAlchemy defines database constraints that protect the stored data.

I use both because application validation provides understandable error messages, while database constraints help maintain data integrity even when data is inserted by another application or script.

One limitation is that SQLite foreign-key enforcement must be enabled on each connection. Also, the improved schema does not automatically clean or migrate the original legacy database.