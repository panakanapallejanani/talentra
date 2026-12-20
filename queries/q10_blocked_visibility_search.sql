-- Q10 (security / performance): candidate search through v_candidate_visible (anti-join to active blocks) as a recruiter.
BEGIN;
SET LOCAL ROLE app_recruiter;
SELECT set_config('app.user_id', (SELECT recruiter_app_user_id::text FROM organisation_recruiter_map WHERE valid_to IS NULL ORDER BY id LIMIT 1), true);
SELECT v.id, v.full_name FROM v_candidate_visible v WHERE v.current_city_id = 1 ORDER BY v.last_active_at DESC NULLS LAST LIMIT 20;
ROLLBACK;
