
-- Module 06a: Create the denormalized reporting table
-- Source: Module05/normalize.db, flat_jobpart

DROP TABLE IF EXISTS report_jobpart;

CREATE TABLE report_jobpart AS
SELECT
    job_id,
    machine_id,
    site,
    technician,
    part_no,
    CAST(part_price AS REAL) AS part_price,
    done_on
FROM flat_jobpart;

-- Check the result
SELECT COUNT(*) AS report_rows
FROM report_jobpart;

-- Check the data types
PRAGMA table_info(report_jobpart);

-- Preview the data
SELECT *
FROM report_jobpart
LIMIT 5;
