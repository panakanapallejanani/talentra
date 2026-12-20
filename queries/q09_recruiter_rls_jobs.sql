-- Q9 (security): recruiter sees own company jobs with RLS on. Run as role app_recruiter with the user id of a mapped recruiter.
BEGIN;
SET LOCAL ROLE app_recruiter;
SELECT set_config('app.user_id', (SELECT recruiter_app_user_id::text FROM organisation_recruiter_map WHERE valid_to IS NULL ORDER BY id LIMIT 1), true);
SELECT count(*), min(published_on) FROM job_requirement;
ROLLBACK;
