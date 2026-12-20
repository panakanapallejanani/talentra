-- tests/00_fixture.sql | small deterministic fixture used by the rule and access tests (run as superuser on a freshly built DB)
SET app.enc_key = 'test-enc-key'; SET app.hmac_key = 'test-hmac-key';
INSERT INTO account (display_name, status_enum_value_id, billing_email, base_currency_id) SELECT 'Acme Account', fn_enum_id('account_status','active'), 'billing@acme.test', id FROM currency WHERE code='INR';
INSERT INTO account (display_name, status_enum_value_id, billing_email, base_currency_id) SELECT 'Globex Account', fn_enum_id('account_status','active'), 'billing@globex.test', id FROM currency WHERE code='INR';
INSERT INTO organisation (account_id, legal_name, org_type_enum_value_id, verification_status_enum_value_id) VALUES
 (1,'Acme Ltd',fn_enum_id('org_type','employer'),fn_enum_id('verification_status','verified')),(2,'Globex Ltd',fn_enum_id('org_type','employer'),fn_enum_id('verification_status','verified'));
-- users: 2 recruiter(acme, globex), 3 consultant, 4 employer(acme), 5 candidate, 6 candidate2, 7 blocked-employer(globex recruiter second), 8 admin
INSERT INTO app_user (email,user_type_enum_value_id,display_name,preferred_language_id,status_enum_value_id)
SELECT v.e, fn_enum_id('user_type',v.t), v.e, (SELECT id FROM ui_language WHERE is_default), fn_enum_id('user_status','active')
FROM (VALUES ('rec.acme@t.test','recruiter'),('consultant@t.test','consultant'),('emp.acme@t.test','employer'),('cand1@t.test','candidate'),('cand2@t.test','candidate'),('rec.globex@t.test','recruiter'),('admin@t.test','admin')) v(e,t);
-- ids: 2 rec.acme, 3 consultant, 4 emp.acme, 5 cand1, 6 cand2, 7 rec.globex, 8 admin
INSERT INTO organisation_recruiter_map (organisation_id, recruiter_app_user_id, valid_from) VALUES (1,2,'2025-01-01'),(2,7,'2025-01-01');
INSERT INTO user_role (app_user_id, role_id, scope_organisation_id, valid_from) VALUES (4,(SELECT id FROM role WHERE code='employer'),1,'2025-01-01');
INSERT INTO candidate_profile (app_user_id, full_name, salary_disclosure_enum_value_id, visibility_enum_value_id, current_city_id) VALUES
 (5,'Candidate One',fn_enum_id('salary_disclosure','not_disclosed'),fn_enum_id('profile_visibility','public'),1),
 (6,'Candidate Two',fn_enum_id('salary_disclosure','not_disclosed'),fn_enum_id('profile_visibility','public'),1);
INSERT INTO job_requirement (organisation_id,posted_by_app_user_id,category_enum_value_id,title,description,employment_type_enum_value_id,work_type_enum_value_id,status_enum_value_id,publish_state_enum_value_id,is_open_to_consultants)
VALUES (1,4,fn_enum_id('job_category','permanent'),'Acme Java Dev','desc',fn_enum_id('employment_type','full_time'),fn_enum_id('work_type','onsite'),fn_enum_id('job_status','open'),fn_enum_id('publish_state','published'),true),
       (2,7,fn_enum_id('job_category','permanent'),'Globex Cloud Eng','desc',fn_enum_id('employment_type','full_time'),fn_enum_id('work_type','remote'),fn_enum_id('job_status','open'),fn_enum_id('publish_state','published'),false),
       (1,4,fn_enum_id('job_category','gig'),'Acme gig logo','desc',fn_enum_id('employment_type','freelance'),fn_enum_id('work_type','remote'),fn_enum_id('job_status','open'),fn_enum_id('publish_state','published'),false);
-- licence: 2 devices per user, 5 users
INSERT INTO licence (account_id,max_users,max_devices_per_user,status_enum_value_id) VALUES (1,5,2,fn_enum_id('licence_status','active'));
INSERT INTO licence_seat (licence_id, app_user_id) VALUES (1,2);
INSERT INTO device (app_user_id, device_fingerprint) VALUES (2,'fp-a'),(2,'fp-b'),(2,'fp-c');
INSERT INTO wallet (account_id, currency_id) VALUES (1,(SELECT id FROM currency WHERE code='INR'));
