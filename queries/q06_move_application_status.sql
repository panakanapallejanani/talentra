-- Q6 (transactional): move application status = update + history + notification in one transaction (rolled back so it is repeatable).
BEGIN;
SELECT sp_move_application_status(a.job_requirement_id, a.id, 'shortlisted', 'benchmark')
  FROM (SELECT job_requirement_id, id FROM application WHERE current_status_enum_value_id = fn_enum_id('application_status','applied') ORDER BY job_requirement_id, id LIMIT 1) a;
ROLLBACK;
