-- Q5 (aggregate): pipeline counts per job (applied / shortlisted / ...) - partition pruning on job_requirement_id.
SELECT e.code AS status, count(*) AS applications
  FROM application a JOIN enum_value e ON e.id = a.current_status_enum_value_id
 WHERE a.job_requirement_id = (SELECT job_requirement_id FROM application GROUP BY job_requirement_id ORDER BY count(*) DESC LIMIT 1) AND a.deleted_at IS NULL
 GROUP BY e.code ORDER BY 2 DESC;
