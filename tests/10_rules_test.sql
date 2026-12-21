-- tests/10_rules_test.sql | database rule tests (B67-B69, B79). Each case prints PASS/FAIL. Run after 00_fixture.sql.
\set ON_ERROR_STOP off
\o /dev/null
SET app.enc_key = 'test-enc-key'; SET app.hmac_key = 'test-hmac-key';
CREATE TEMP TABLE results (n text, ok boolean);
CREATE OR REPLACE FUNCTION pg_temp.expect_error(p_name text, p_sql text, p_state text DEFAULT NULL) RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  BEGIN EXECUTE p_sql; INSERT INTO results VALUES (p_name || ' (expected an error, got none)', false);
  EXCEPTION WHEN OTHERS THEN INSERT INTO results VALUES (p_name || ' [' || SQLSTATE || ']', p_state IS NULL OR SQLSTATE = p_state); END;
END $f$;
SELECT pg_temp.expect_error('C: consultant sourcing_request for NON-open job fails (composite FK)', 'INSERT INTO sourcing_request (job_requirement_id, organisation_id, requested_by_app_user_id, status_enum_value_id) VALUES (2,2,3,fn_enum_id(''sourcing_status'',''open''))', '23503');
INSERT INTO sourcing_request (job_requirement_id, organisation_id, requested_by_app_user_id, status_enum_value_id) VALUES (1,1,3,fn_enum_id('sourcing_status','open'));
INSERT INTO results SELECT 'C: sourcing_request for open job succeeds', EXISTS (SELECT 1 FROM sourcing_request WHERE job_requirement_id=1);
SELECT pg_temp.expect_error(
    'C: closing openness while sourcing requests exist is blocked',
    'UPDATE job_requirement SET is_open_to_consultants = false WHERE id = 1',
    '23001'
);
SELECT pg_temp.expect_error('B: recruiter mapping overlap rejected (exclusion)', 'INSERT INTO organisation_recruiter_map (organisation_id, recruiter_app_user_id, valid_from) VALUES (1,2,''2025-06-01'')', '23P01');
SELECT pg_temp.expect_error('A: user_role overlap rejected (exclusion)', 'INSERT INTO user_role (app_user_id, role_id, scope_organisation_id, valid_from) VALUES (4,(SELECT id FROM role WHERE code=''employer''),1,''2025-06-01'')', '23P01');
SELECT pg_temp.expect_error('A: UPDATE audit_event blocked', 'UPDATE audit_event SET details = NULL', '23000');
SELECT pg_temp.expect_error('A: DELETE audit_event blocked', 'DELETE FROM audit_event', '23000');
SELECT pg_temp.expect_error('A: TRUNCATE audit_event blocked', 'TRUNCATE audit_event', '23000');
-- device limit
INSERT INTO results SELECT 'A: login on device 1 OK', sp_start_session(2,1,1,'tok1') = 'OK';
INSERT INTO results SELECT 'A: login on device 2 OK', sp_start_session(2,2,1,'tok2') = 'OK';
INSERT INTO results SELECT 'A: 3rd device rejected with DEVICE_LIMIT', sp_start_session(2,3,1,'tok3') = 'DEVICE_LIMIT';
INSERT INTO results SELECT 'A: limit breach written to login_attempt', EXISTS (SELECT 1 FROM login_attempt WHERE app_user_id=2 AND outcome_enum_value_id = fn_enum_id('login_outcome','device_limit'));
INSERT INTO results SELECT 'A: limit breach written to audit_event', EXISTS (SELECT 1 FROM audit_event WHERE action_enum_value_id = fn_enum_id('audit_action','device_limit_exceeded'));
SELECT sp_revoke_session((SELECT id FROM user_session WHERE device_id=1 AND ended_at IS NULL), 8, 'test');
INSERT INTO results SELECT 'A: revoked session audited', EXISTS (SELECT 1 FROM audit_event WHERE action_enum_value_id = fn_enum_id('audit_action','session_revoked'));
INSERT INTO results SELECT 'A: after revoke, 3rd device allowed (revoked not counted)', sp_start_session(2,3,1,'tok3b') = 'OK';
SELECT pg_temp.expect_error('A: duplicate active session per device blocked by partial unique backstop', 'INSERT INTO user_session (app_user_id, device_id, licence_id, session_token_hash) VALUES (2,2,1,''dup'')', '23505');
SELECT pg_temp.expect_error('A: licence max_devices_per_user must be > 0', 'INSERT INTO licence (account_id,max_users,max_devices_per_user,status_enum_value_id) VALUES (1,1,0,fn_enum_id(''licence_status'',''active''))', '23514');
INSERT INTO results SELECT 'A: seat allocation beyond max_users returns SEAT_LIMIT', (SELECT string_agg(sp_allocate_seat(1, u), ',') FROM generate_series(3,8) u) LIKE '%SEAT_LIMIT%';
-- gig
INSERT INTO gig_worker_profile (app_user_id, headline) VALUES (5,'Designer'), (6,'Writer');
SELECT pg_temp.expect_error('C: gig_request on non-gig job rejected', 'INSERT INTO gig_request (job_requirement_id, window_start, window_end, price_model_enum_value_id, price_amount, price_currency_id) VALUES (1, now(), now()+interval ''1 day'', fn_enum_id(''gig_price_model'',''fixed''), 100, 1)', '23514');
INSERT INTO gig_request (job_requirement_id, window_start, window_end, price_model_enum_value_id, price_amount, price_currency_id) VALUES (3, now(), now()+interval '10 day', fn_enum_id('gig_price_model','fixed'), 100, 1);
INSERT INTO gig_application (gig_request_id, gig_worker_profile_id, status_enum_value_id) SELECT (SELECT id FROM gig_request WHERE job_requirement_id=3), w.id, fn_enum_id('gig_application_status','accepted') FROM gig_worker_profile w;
INSERT INTO gig_assignment (gig_application_id, gig_worker_profile_id, assigned_during, status_enum_value_id) SELECT ga.id, ga.gig_worker_profile_id, tstzrange(now(), now()+interval '3 day'), fn_enum_id('gig_assignment_status','handoff_pending') FROM gig_application ga ORDER BY ga.id LIMIT 1;
SELECT pg_temp.expect_error('C: second overlapping assignment for the same worker rejected', $$INSERT INTO gig_assignment (gig_application_id, gig_worker_profile_id, assigned_during, status_enum_value_id) SELECT ga.id, (SELECT gig_worker_profile_id FROM gig_assignment LIMIT 1), tstzrange(now()+interval '1 day', now()+interval '2 day'), fn_enum_id('gig_assignment_status','in_progress') FROM gig_application ga ORDER BY ga.id DESC LIMIT 1$$, '23P01');
SELECT pg_temp.expect_error('C: gig_availability overlap rejected', 'INSERT INTO gig_availability (gig_worker_profile_id,start_ts,end_ts) VALUES (1,now(),now()+interval ''2 day''), (1,now()+interval ''1 day'',now()+interval ''3 day'')', '23P01');
SELECT pg_temp.expect_error('C: gig_rating outside 1..5 rejected', 'INSERT INTO gig_rating (gig_assignment_id, rating_value) SELECT id, 6 FROM gig_assignment LIMIT 1', '23514');
-- money
INSERT INTO payment_order (account_id, gateway_reference, amount, currency_id, status_enum_value_id) VALUES (1,'gw_tok_1',1000,1,fn_enum_id('payment_status','captured'));
SELECT sp_recharge_wallet(1, 1000, 1, 'k-recharge-1');
SELECT sp_recharge_wallet(1, 1000, 1, 'k-recharge-1');
INSERT INTO results SELECT 'C: recharge is idempotent (balance 1000, one ledger row)', (SELECT balance = 1000 FROM wallet WHERE id=1) AND (SELECT count(*) = 1 FROM wallet_ledger_entry);
SELECT sp_download_profile(1, 2, 1, 1, 5, 'k-dl-1');
INSERT INTO results SELECT 'C: download deducts 5 credits and logs event', (SELECT balance = 995 FROM wallet WHERE id=1) AND EXISTS (SELECT 1 FROM profile_download_event WHERE credits_deducted = 5);
SELECT pg_temp.expect_error('C: overdraft rejected by balance CHECK', 'SELECT sp_download_profile(1,2,1,1,100000,''k-dl-2'')', '23514');
SELECT pg_temp.expect_error('C: UPDATE wallet_ledger_entry blocked', 'UPDATE wallet_ledger_entry SET amount = 1', '23000');
INSERT INTO refund (payment_order_id, amount, currency_id) VALUES (1, 100, 1);
SELECT pg_temp.expect_error('C: DELETE refund blocked', 'DELETE FROM refund', '23000');
SELECT pg_temp.expect_error('C: UPDATE profile_download_event blocked', 'UPDATE profile_download_event SET credits_deducted = 0', '23000');
SELECT pg_temp.expect_error('C: correction that does not fully reverse the original rejected', $$INSERT INTO wallet_ledger_entry (wallet_id, entry_kind_enum_value_id, amount, currency_id, reverses_entry_id, idempotency_key) VALUES (1, fn_enum_id('ledger_entry_kind','correction'), -500, 1, 1, 'k-corr-bad')$$, '23514');
SELECT pg_temp.expect_error('C: reverses_entry_id on non-correction kind rejected', $$INSERT INTO wallet_ledger_entry (wallet_id, entry_kind_enum_value_id, amount, currency_id, reverses_entry_id, idempotency_key) VALUES (1, fn_enum_id('ledger_entry_kind','recharge'), -1000, 1, 1, 'k-corr-bad2')$$, '23514');
INSERT INTO wallet_ledger_entry (wallet_id, entry_kind_enum_value_id, amount, currency_id, reverses_entry_id, idempotency_key) SELECT 1, fn_enum_id('ledger_entry_kind','correction'), -amount, 1, id, 'k-corr-1' FROM wallet_ledger_entry WHERE idempotency_key = 'k-dl-1';
INSERT INTO results SELECT 'C: correction row reverses the download charge (balance back to 1000)', (SELECT balance = 1000 FROM wallet WHERE id=1);
SELECT pg_temp.expect_error('C: overlapping subscription periods rejected', $$INSERT INTO subscription (account_id, plan_id, licence_scope_id, starts_on, ends_on, status_enum_value_id) VALUES (1,1,7,'2026-01-01','2026-12-31',fn_enum_id('subscription_status','active')), (1,1,7,'2026-06-01','2027-06-01',fn_enum_id('subscription_status','active'))$$, '23P01');
-- jobs
SELECT pg_temp.expect_error('C: salary_max < salary_min rejected', 'UPDATE job_requirement SET salary_min=100, salary_max=50, salary_currency_id=1 WHERE id=1', '23514');
SELECT pg_temp.expect_error('C: salary without currency rejected', 'UPDATE job_requirement SET salary_min=100 WHERE id=1', '23514');
SELECT pg_temp.expect_error('C: salary 0 as "missing" rejected', 'UPDATE job_requirement SET salary_min=0, salary_currency_id=1 WHERE id=1', '23514');
SELECT pg_temp.expect_error('C: vacancy_count must be > 0', 'INSERT INTO job_position (job_requirement_id, position_title, vacancy_count) VALUES (1,''x'',0)', '23514');
INSERT INTO application (job_requirement_id, candidate_profile_id, current_status_enum_value_id, source_enum_value_id) VALUES (1,1,fn_enum_id('application_status','applied'),fn_enum_id('application_source','search'));
SELECT pg_temp.expect_error('C: duplicate application for same job + candidate rejected', 'INSERT INTO application (job_requirement_id, candidate_profile_id, current_status_enum_value_id, source_enum_value_id) VALUES (1,1,fn_enum_id(''application_status'',''applied''),fn_enum_id(''application_source'',''search''))', '23505');
SELECT sp_move_application_status(1, 1, 'shortlisted', 'screen passed');
INSERT INTO results SELECT 'C: move status writes history + notification', EXISTS (SELECT 1 FROM application_status_history WHERE application_id=1 AND job_requirement_id=1) AND EXISTS (SELECT 1 FROM notification);
INSERT INTO results SELECT 'C: child row got partition key by copy trigger', (SELECT job_requirement_id FROM application_status_history LIMIT 1) = 1;
-- profile / master
SELECT pg_temp.expect_error('B: invalid E.164 rejected', 'SELECT sp_add_phone(1, 1, ''12345'')', '23514');
SELECT sp_add_phone(1, 1, '+919876543210', true);
INSERT INTO results SELECT 'B: phone stored encrypted, decryptable, blind index lookup works', (SELECT fn_decrypt_text(e164_number) = '+919876543210' AND e164_number::text NOT LIKE '%9876543210%' FROM candidate_phone) AND EXISTS (SELECT 1 FROM candidate_phone WHERE e164_hmac = fn_blind_index('+919876543210'));
SELECT pg_temp.expect_error('B: second primary phone rejected', 'SELECT sp_add_phone(1, 1, ''+919876543211'', true)', '23505');
SELECT pg_temp.expect_error('B: ended_on before started_on rejected', 'INSERT INTO candidate_education (candidate_profile_id, qualification_id, institution_name, started_on, ended_on) VALUES (1,1,''X'',''2020-01-01'',''2019-01-01'')', '23514');
SELECT pg_temp.expect_error('B: empty string instead of NULL rejected', 'UPDATE candidate_profile SET headline = '''' WHERE id = 1', '23514');
SELECT pg_temp.expect_error('B: invalid GSTIN rejected', 'SELECT sp_add_org_identifier(1,1,''gstin'',''BAD'')', '23514');
SELECT sp_add_org_identifier(1,1,'pan','ABCDE1234F');
SELECT pg_temp.expect_error('B: duplicate tax id (same country/type) rejected via HMAC unique', 'SELECT sp_add_org_identifier(2,1,''pan'',''ABCDE1234F'')', '23505');
SELECT pg_temp.expect_error('A: email must be lowercase', 'INSERT INTO app_user (email,user_type_enum_value_id,display_name,preferred_language_id,status_enum_value_id) VALUES (''UPPER@t.test'',1,''x'',1,1)', '23514');
SELECT pg_temp.expect_error('A: block_entry needs exactly one target', 'INSERT INTO block_entry (blocker_app_user_id) VALUES (5)', '23514');
INSERT INTO results SELECT 'A: master_label orphan check returns 0 rows', (SELECT count(*) = 0 FROM fn_check_master_labels());
INSERT INTO results SELECT 'A: UI label falls back to default language (te missing -> en)', fn_ui_text('nav.profile','te') = 'My profile' AND fn_ui_text('nav.jobs','hi') <> 'Jobs';
\o
\echo
SELECT CASE WHEN ok THEN 'PASS' ELSE 'FAIL' END AS result, n AS test FROM results ORDER BY ok, n;
SELECT count(*) FILTER (WHERE ok) AS passed, count(*) FILTER (WHERE NOT ok) AS failed FROM results;
