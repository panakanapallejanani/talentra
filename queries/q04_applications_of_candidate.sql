-- Q4 (lookup): applications of one candidate with status (hash-partitioned table: all 64 partitions are probed).
SELECT a.id, a.job_requirement_id, e.code AS status, a.applied_at
  FROM application a JOIN enum_value e ON e.id = a.current_status_enum_value_id
 WHERE a.candidate_profile_id = 100 AND a.deleted_at IS NULL ORDER BY a.applied_at DESC;
