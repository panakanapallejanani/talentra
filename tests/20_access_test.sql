-- tests/20_access_test.sql | Member A | access + audit tests (pattern 4.7, B79). Run after 00_fixture.sql and 10_rules_test.sql.
\set ON_ERROR_STOP off
\o /dev/null
SET app.enc_key = 'test-enc-key'; SET app.hmac_key = 'test-hmac-key';
CREATE TEMP TABLE aresults (n text, ok boolean);
GRANT ALL ON aresults TO PUBLIC;
-- helper: run SQL as a role/user inside a savepoint-like block; record rows returned or the error state
CREATE OR REPLACE FUNCTION pg_temp.as_role(p_role text, p_user bigint, p_sql text, OUT cnt bigint, OUT err text) LANGUAGE plpgsql AS $f$
BEGIN
  EXECUTE format('SET LOCAL ROLE %I', p_role); PERFORM set_config('app.user_id', p_user::text, true);
  BEGIN EXECUTE 'SELECT count(*) FROM (' || p_sql || ') q' INTO cnt; err := NULL;
  EXCEPTION WHEN OTHERS THEN cnt := NULL; err := SQLSTATE; END;
  RESET ROLE;
END $f$;
CREATE OR REPLACE FUNCTION pg_temp.as_role_dml(p_role text, p_user bigint, p_sql text) RETURNS text LANGUAGE plpgsql AS $f$
DECLARE e text := 'none';
BEGIN
  EXECUTE format('SET LOCAL ROLE %I', p_role); PERFORM set_config('app.user_id', p_user::text, true);
  BEGIN EXECUTE p_sql; EXCEPTION WHEN OTHERS THEN e := SQLSTATE; END;
  RESET ROLE; RETURN e;
END $f$;
-- (a) recruiter selecting a job of another organisation returns 0 rows; own org returns rows
INSERT INTO aresults SELECT 'a: recruiter(acme) sees 0 rows of globex jobs', (pg_temp.as_role('app_recruiter', 2, 'SELECT * FROM job_requirement WHERE organisation_id = 2')).cnt = 0;
INSERT INTO aresults SELECT 'a: recruiter(acme) sees own company jobs', (pg_temp.as_role('app_recruiter', 2, 'SELECT * FROM job_requirement WHERE organisation_id = 1')).cnt = 2;
INSERT INTO aresults SELECT 'a: recruiter(globex) sees only globex job', (pg_temp.as_role('app_recruiter', 7, 'SELECT * FROM job_requirement')).cnt = 1;
-- (b) consultant sees only open jobs and cannot create request for non-open job
INSERT INTO aresults SELECT 'b: consultant sees only jobs open to consultants', (pg_temp.as_role('app_consultant', 3, 'SELECT * FROM job_requirement')).cnt = 1;
INSERT INTO aresults SELECT 'b: consultant insert for non-open job fails', pg_temp.as_role_dml('app_consultant', 3, $$INSERT INTO sourcing_request (job_requirement_id, organisation_id, requested_by_app_user_id, status_enum_value_id) VALUES (2,2,3,fn_enum_id('sourcing_status','open'))$$) IN ('23503','42501');
-- (c) blocked employer cannot find candidate: cand1 (user 5) blocks organisation 1 (acme) and user 7
INSERT INTO block_entry (blocker_app_user_id, blocked_organisation_id) VALUES (5, 1);
INSERT INTO aresults SELECT 'c: acme recruiter cannot see blocking candidate via view', (pg_temp.as_role('app_recruiter', 2, 'SELECT * FROM v_candidate_visible WHERE id = 1')).cnt = 0;
INSERT INTO aresults SELECT 'c: acme recruiter still sees non-blocking candidate', (pg_temp.as_role('app_recruiter', 2, 'SELECT * FROM v_candidate_visible WHERE id = 2')).cnt = 1;
INSERT INTO aresults SELECT 'c: globex recruiter (not blocked) sees candidate', (pg_temp.as_role('app_recruiter', 7, 'SELECT * FROM v_candidate_visible WHERE id = 1')).cnt = 1;
INSERT INTO aresults SELECT 'c: recruiter cannot read candidate_profile base table', (pg_temp.as_role('app_recruiter', 7, 'SELECT * FROM candidate_profile')).err = '42501';
INSERT INTO aresults SELECT 'c: blocked sender rejected from outreach recipients (trigger)', pg_temp.as_role_dml('app_admin', 8, $$WITH b AS (INSERT INTO outreach_batch (sender_app_user_id, channel_enum_value_id) VALUES (2, fn_enum_id('outreach_channel','email')) RETURNING id) INSERT INTO outreach_recipient (outreach_batch_id, candidate_profile_id, delivery_status_enum_value_id) SELECT id, 1, fn_enum_id('outreach_delivery','queued') FROM b$$) = '42501';
INSERT INTO aresults SELECT 'c: blocked user cannot download blocking candidate', pg_temp.as_role_dml('app_recruiter', 2, 'SELECT sp_download_profile(1, 2, 1, 1, 1, ''k-blocked'')') = '42501';
UPDATE block_entry SET unblocked_at = now() WHERE blocker_app_user_id = 5;
INSERT INTO aresults SELECT 'c: after unblock the recruiter sees the candidate again', (pg_temp.as_role('app_recruiter', 2, 'SELECT * FROM v_candidate_visible WHERE id = 1')).cnt = 1;
-- (d) recruiters cannot register candidates
INSERT INTO aresults SELECT 'd: recruiter INSERT candidate_profile denied (no grant)', pg_temp.as_role_dml('app_recruiter', 2, $$INSERT INTO candidate_profile (app_user_id, full_name, salary_disclosure_enum_value_id, visibility_enum_value_id) VALUES (3,'Fake',1,1)$$) = '42501';
INSERT INTO aresults SELECT 'd: recruiter INSERT app_user denied', pg_temp.as_role_dml('app_recruiter', 2, $$INSERT INTO app_user (email,user_type_enum_value_id,display_name,preferred_language_id,status_enum_value_id) VALUES ('x@y.z',1,'x',1,1)$$) = '42501';
INSERT INTO aresults SELECT 'd: candidate cannot create profile for another user (RLS check)', pg_temp.as_role_dml('app_candidate', 5, $$INSERT INTO candidate_profile (app_user_id, full_name, salary_disclosure_enum_value_id, visibility_enum_value_id) VALUES (3,'Other',1,1)$$) IN ('42501');
INSERT INTO aresults SELECT 'd: candidate reads only own profile row', (pg_temp.as_role('app_candidate', 5, 'SELECT * FROM candidate_profile')).cnt = 1;
INSERT INTO aresults SELECT 'd: candidate sees own applications only', (pg_temp.as_role('app_candidate', 5, 'SELECT * FROM application')).cnt = 1 AND (pg_temp.as_role('app_candidate', 6, 'SELECT * FROM application')).cnt = 0;
-- (e) audit and ledgers cannot be changed by any application role
INSERT INTO aresults SELECT 'e: app_admin UPDATE audit_event denied', pg_temp.as_role_dml('app_admin', 8, 'UPDATE audit_event SET details = NULL') IN ('42501','23000');
INSERT INTO aresults SELECT 'e: app_admin DELETE wallet_ledger_entry denied', pg_temp.as_role_dml('app_admin', 8, 'DELETE FROM wallet_ledger_entry') IN ('42501','23000');
INSERT INTO aresults SELECT 'e: app_admin cannot UPDATE wallet.balance directly', pg_temp.as_role_dml('app_admin', 8, 'UPDATE wallet SET balance = 999999') = '42501';
INSERT INTO aresults SELECT 'e: employer cannot read credential table', (pg_temp.as_role('app_employer', 4, 'SELECT * FROM credential')).err = '42501';
INSERT INTO aresults SELECT 'e: employer cannot read audit_event', (pg_temp.as_role('app_employer', 4, 'SELECT * FROM audit_event')).err = '42501';
-- (f) wallet RLS
INSERT INTO aresults SELECT 'f: employer(acme) sees acme wallet, recruiter(globex) sees none', (pg_temp.as_role('app_employer', 4, 'SELECT * FROM wallet')).cnt = 1 AND (pg_temp.as_role('app_recruiter', 7, 'SELECT * FROM wallet')).cnt = 0;
-- (g) sensitive actions leave audit rows
INSERT INTO aresults SELECT 'g: audit rows exist for role grant, block, download, device limit, revocation',
  (SELECT count(DISTINCT et.code) FROM audit_event a JOIN enum_value ea ON ea.id = a.action_enum_value_id JOIN enum_type et ON et.id = ea.enum_type_id
    WHERE ea.code IN ('role_granted','block_created','profile_downloaded','device_limit_exceeded','session_revoked')) >= 1
  AND (SELECT count(DISTINCT ea.code) FROM audit_event a JOIN enum_value ea ON ea.id = a.action_enum_value_id WHERE ea.code IN ('role_granted','block_created','profile_downloaded','device_limit_exceeded','session_revoked')) = 5;
\o
\echo
SELECT CASE WHEN ok THEN 'PASS' ELSE 'FAIL' END AS result, n AS test FROM aresults ORDER BY ok, n;
SELECT count(*) FILTER (WHERE ok) AS passed, count(*) FILTER (WHERE NOT ok) AS failed FROM aresults;
