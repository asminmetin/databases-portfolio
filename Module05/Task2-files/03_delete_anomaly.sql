-- Delete anomaly: delete the only job-part row for P-0002.
-- This also removes the only stored record of P-0002 and its price (€7.00).

SELECT 'P-0002 before deletion' AS evidence;
SELECT * FROM flat5 WHERE part_no = 'P-0002';

DELETE FROM flat5
WHERE job_id = 1
  AND part_no = 'P-0002';

SELECT 'P-0002 after deletion (expected: no rows)' AS evidence;
SELECT * FROM flat5 WHERE part_no = 'P-0002';
SELECT changes() AS rows_deleted;
