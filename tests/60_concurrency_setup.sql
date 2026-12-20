-- tests/60_concurrency_setup.sql | Member A | one user, 20 devices, licence limit 2 devices per user, 5 users. 50 concurrent logins must leave at most 2 active sessions.
INSERT INTO account (display_name, status_enum_value_id, billing_email, base_currency_id) SELECT 'Concurrency Co', fn_enum_id('account_status','active'), 'conc@t.test', id FROM currency WHERE code = 'INR';
INSERT INTO licence (account_id, max_users, max_devices_per_user, status_enum_value_id) SELECT max(id), 5, 2, fn_enum_id('licence_status','active') FROM account;
INSERT INTO app_user (email, user_type_enum_value_id, display_name, preferred_language_id, status_enum_value_id)
SELECT 'conc.user@t.test', fn_enum_id('user_type','recruiter'), 'Conc User', (SELECT id FROM ui_language WHERE is_default), fn_enum_id('user_status','active');
INSERT INTO licence_seat (licence_id, app_user_id) SELECT (SELECT max(id) FROM licence), (SELECT id FROM app_user WHERE email = 'conc.user@t.test');
INSERT INTO device (app_user_id, device_fingerprint) SELECT (SELECT id FROM app_user WHERE email = 'conc.user@t.test'), 'conc-fp-' || g FROM generate_series(1, 20) g;
SELECT (SELECT max(id) FROM licence) AS licence_id, (SELECT id FROM app_user WHERE email = 'conc.user@t.test') AS user_id, (SELECT min(id) FROM device WHERE device_fingerprint = 'conc-fp-1') AS first_device \gset
\echo licence=:licence_id user=:user_id first_device=:first_device
