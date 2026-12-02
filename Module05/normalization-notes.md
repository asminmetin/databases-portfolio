# Task 1 See it:

## 1- Dependency
FD 1: job_id → machine_id
Job 1 appears twice, and both times its machine is cnc-01. This is logical because one maintenance job belongs to one machine.
FD 2: job_id → technician
Job 1 is always assigned to tech-0, even though the job uses two parts. The technician belongs to the job, not to each individual part.
FD 3: machine_id → site
Machine cnc-01 appears in Jobs 1 and 3. Its site is Gütersloh in both cases. In this model, a machine has one current location.
FD 4: part_no → part_price
Part P-0001 appears in Jobs 1 and 2, and its price is €6 in both. Its catalog price should be stored once instead of repeated for every job.
FD 5: job_id → site

This is a transitive dependency:
job_idmachine_idsite
If we know the job, we know its machine. If we know the machine, we know the site. Therefore, the job also determines the site.

job_idpart_id

job_id alone is insufficient: Job 1 uses multiple parts.
part_no alone is insufficient: Part P-0001 is used by multiple jobs.
Together, (job_id, part_no) identifies one job-part combination.

## 2- Two ER Sketches:

![ER-diagram1](image.png)

![ER-diagram2](image-1.png)

## 3- LLM Functional Dependency Comparison:

I asked an LLM to independently identify the functional dependencies in my flat maintenance table and compared its answer with my own list.

The results were mostly consistent. Both identified that `job_id` determines the machine, technician and completion date, while `machine_id` determines the site and `part_no` determines the part price.

The candidate key is `(job_id, part_no)` because one maintenance job can contain multiple parts, and each part can be identified within that job.

An important point from the comparison was that functional dependencies cannot be proven only by looking at sample rows. They must be supported by the actual business rules. For example, `job_id → part_no` would not be valid because one job can use several different parts.

This comparison helped me understand why the flat table contains redundant information and why separating JOB, MACHINE, PART and JOB_PART improves the database structure.


# Task 2 Break it:
## 1 - Update anomaly:
To  move cnc-01 to Bielefeld instead of Gutersloh. We now have five rows. We notice that cnc-01 appears three times, and its site, Gütersloh, is repeated in all three rows. After running;

UPDATE flat5
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-01';

we realized The update statement touches 3 rows, because cnc-01 appears three times.
job_id
machine_id
site
part_no
1
cnc-01
Bielefeld
P-0001
1
cnc-01
Bielefeld
P-0002
2
cnc-02
Gütersloh
P-0001
2
cnc-02
Gütersloh
P-0003
3
cnc-01
Bielefeld
P-0003

This is called an update anomaly: the same fact is stored multiple times, so changing it requires updating every occurrence.
If two people use separate database sessions, SQLite generally serializes writes. One writer may have to wait or receive a SQLITE_BUSY error. If two users make conflicting changes, the final successful update may overwrite the earlier value. The SQL statement above updates all matching rows atomically, but the repeated data still makes the design unnecessarily error-prone.

## 2 — Insert anomaly:
Our goal is try to add a new part to the flat table even though no job has used it yet.
The problem is that our flat5 table combines job information and part information. A new part cannot be inserted without also providing a job_id and other job-related details.
so we run;

INSERT INTO flat5 (part_no, part_price)
VALUES ('P-0004', 12.00);
After checking what happened we received this outcome;
1|cnc-01|Bielefeld|tech-0|P-0001|6.0
1|cnc-01|Bielefeld|tech-0|P-0002|7.0
2|cnc-02|Gütersloh|tech-1|P-0001|6.0
2|cnc-02|Gütersloh|tech-1|P-0003|8.5
3|cnc-01|Bielefeld|tech-0|P-0003|8.5
||||P-0004|12.0

The insert actually succeeds because we did not define any columns as NOT NULL.
However, the new row contains NULL values for job_id, machine_id, site, and technician.

job_id
machine_id
site
technician
part_no
part_price
NULL
NULL
NULL
NULL
P-0004
12.00

This is the insert anomaly: we are forced to store incomplete or meaningless job information just to register a new part.

## 3 - Delete anomaly:
Our goal for this part is to delete the last job that used a particular part and see what other information disappears.
To check which parts are used by which jobs we run;

SELECT job_id, part_no, part_price
FROM flat5
ORDER BY part_no, job_id;

and received;
1|P-0001|6.0
2|P-0001|6.0
1|P-0002|7.0
2|P-0003|8.5
3|P-0003|8.5
|P-0004|12.0

We realized P-0002 is only used in job 1.

and then we delete the job-part row;
DELETE FROM flat5
WHERE job_id = 1
AND part_no = 'P-0002';

1|cnc-01|Bielefeld|tech-0|P-0001|6.0
2|cnc-02|Gütersloh|tech-1|P-0001|6.0
2|cnc-02|Gütersloh|tech-1|P-0003|8.5
3|cnc-01|Bielefeld|tech-0|P-0003|8.5
||||P-0004|12.0

As the final result the database has lost two facts:
Job 1 used part P-0002.
Part P-0002 exists and costs €7.00.
The second fact is the important problem: we accidentally deleted the part's price and its existence information just because we deleted its last job usage.
This is called a delete anomaly.

# Task 3 Build it:
In this task, we created a database called normalize.db inside the Module05 folder. The goal was to build a large unnormalized table and then decompose it into a normalized 3NF structure to reduce data duplication and prevent anomalies.

First, we created the flat_jobpart table with seven columns: job_id, machine_id, site, technician, part_no, part_price and done_on. We used a recursive CTE (WITH RECURSIVE) to generate 20,000 jobs with exactly 10 parts each, resulting in 200,000 rows. We also created an index on machine_id. The part_price column was intentionally stored as TEXT to demonstrate a data type issue.

CREATE INDEX ix_flat_machine
ON flat_jobpart(machine_id);

Next, we decomposed the original table into four separate tables: machine, part, job and job_part. Each table stores specific information, reducing unnecessary repetition. We used SELECT DISTINCT to avoid duplicate records and CAST(part_price AS REAL) to convert part prices from TEXT into numeric values.

INSERT INTO part
SELECT DISTINCT part_no, CAST(part_price AS REAL)
FROM flat_jobpart;

After transferring the data, we checked whether the decomposition preserved all job-part relationships:

SELECT
    (SELECT COUNT(*) FROM flat_jobpart) AS flat_rows,
    (SELECT COUNT(*) FROM job_part) AS normalized_rows;

    Result: 200,000 | 200,000

We also checked the individual table sizes:
Table	Rows
machine	50
part	10
job	20,000
job_part	200,000

The part table contains only 10 rows because our recursive CTE generated only 10 unique part numbers, even though the formula used % 40.

Finally, we tested foreign-key enforcement using:
PRAGMA foreign_keys = ON;
PRAGMA foreign_keys;

The output was 1, confirming that foreign keys were enabled for that SQLite connection. We also tested an invalid machine reference and received FOREIGN KEY constraint failed, confirming that SQLite prevented the invalid insertion.


7. Harvest:

on part 4 denormalized one was faster and it was a shocking finding for us.
part 5 in the normalized table we only changed 1 row but on the other one 4000 rows. there was a storage problem 3978 gb, but in the denormalized 10.8 mb. how can me make it read indexes faster? on task 4 why denormalized become faster?
