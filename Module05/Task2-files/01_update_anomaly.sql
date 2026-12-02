-- Update anomaly: move cnc-01 to Bielefeld.
-- Expected: 3 rows are affected because cnc-01 occurs three times.

SELECT 'Before update' AS evidence;
SELECT * FROM flat5 WHERE machine_id = 'cnc-01' ORDER BY job_id, part_no;

UPDATE flat5
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-01';

SELECT 'After update' AS evidence;
SELECT * FROM flat5 ORDER BY job_id, part_no;
SELECT changes() AS rows_changed_by_update;
