-- Insert anomaly: add a part that has not been used by any job.
-- The table allows NULLs, so this succeeds but creates an incomplete row.

INSERT INTO flat5 (part_no, part_price)
VALUES ('P-0004', 12.00);

SELECT 'Inserted part without a job' AS evidence;
SELECT * FROM flat5 WHERE part_no = 'P-0004';
