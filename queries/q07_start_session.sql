-- Q7 (transactional): start a session under the device limit (locks the licence row). For 50 concurrent logins use tests/pgbench_device_limit.sql.
BEGIN;
SELECT sp_start_session(s.app_user_id, d.id, s.licence_id, md5(random()::text))
  FROM licence_seat ls JOIN user_session s ON s.app_user_id = ls.app_user_id AND s.licence_id = ls.licence_id AND s.ended_at IS NULL JOIN device d ON d.id = s.device_id
 LIMIT 1;
ROLLBACK;
