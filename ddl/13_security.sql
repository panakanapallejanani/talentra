-- 13_security.sql | Member A | grants, row-level security, candidate visibility view, extra audit triggers
-- Model: the access layer connects as a login role that is a member of one app_* role and does, per transaction:
--   BEGIN; SET LOCAL ROLE app_recruiter; SET LOCAL app.user_id = '42'; ...; COMMIT;
-- Base tables are owned by the migration owner (RLS does not apply to owners/superusers: never connect the app as owner).

-- 1. Nothing by default
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA analytics FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public, analytics TO app_candidate, app_employer, app_recruiter, app_consultant, app_admin, retention_job;
GRANT EXECUTE ON FUNCTION fn_current_user_id(), fn_enum_id(text, text), fn_ui_text(text, text), fn_has_permission(text), fn_is_blocked(bigint, bigint),
  fn_encrypt_text(text), fn_decrypt_text(bytea), fn_blind_index(text) TO app_candidate, app_employer, app_recruiter, app_consultant, app_admin;

-- 2. Reference data readable by everyone
DO $$ DECLARE t text; BEGIN
  FOREACH t IN ARRAY ARRAY['ui_language','enum_type','enum_value','master_label','ui_label_key','ui_label_translation','currency','country','state_region','city','skill','qualification',
    'industry','job_role','spoken_language','plan','plan_entitlement','resume_template','assessment','course','faq_entry','role','permission','role_permission']
  LOOP EXECUTE format('GRANT SELECT ON %I TO app_candidate, app_employer, app_recruiter, app_consultant, app_admin', t); END LOOP;
END $$;

-- 3. Admin: full DML on soft/reference tables, INSERT+SELECT only on append-only tables (and the trigger blocks the rest even for owners)
DO $$ DECLARE r record; BEGIN
  FOR r IN SELECT c.relname, EXISTS (SELECT 1 FROM pg_trigger g WHERE g.tgrelid = c.oid AND g.tgname LIKE 'trg\_%\_block') AS append_only
             FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind IN ('r','p') AND NOT c.relispartition
  LOOP
    IF r.append_only THEN EXECUTE format('GRANT SELECT, INSERT ON %I TO app_admin', r.relname);
    ELSE EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON %I TO app_admin', r.relname); END IF;
  END LOOP;
END $$;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO app_admin;
REVOKE UPDATE, DELETE ON wallet FROM app_admin;   -- balance changes only through the ledger trigger
REVOKE INSERT ON wallet FROM app_admin; GRANT INSERT ON wallet TO app_admin;  -- (insert allowed, update never)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_candidate, app_employer, app_recruiter, app_consultant, app_admin;

-- 4. Candidate: own profile data
GRANT SELECT, INSERT, UPDATE ON candidate_profile, candidate_phone, candidate_address, candidate_education, candidate_work_experience, candidate_skill, candidate_language,
  candidate_project, candidate_certification, candidate_preferred_location, resume_version, candidate_assessment, course_enrolment, saved_job, job_alert, privacy_setting,
  notification_preference, application, application_answer TO app_candidate;
GRANT INSERT ON candidate_job_search_history, candidate_activity_log, consent_record, application_status_history TO app_candidate;
GRANT SELECT, INSERT, UPDATE ON block_entry TO app_candidate;
GRANT SELECT ON notification, job_requirement, job_position, job_requirement_skill, job_requirement_location, questionnaire, questionnaire_question, questionnaire_option, interview, offer TO app_candidate;
GRANT SELECT, INSERT ON support_ticket, community_post, post_reaction TO app_candidate;

-- 5. Employer / recruiter / consultant: jobs (RLS-scoped), pipeline, wallet, downloads. NO access to candidate_profile base table (view only).
GRANT SELECT, INSERT, UPDATE ON job_requirement, job_position, job_requirement_skill, job_requirement_location, questionnaire, questionnaire_question, questionnaire_option, job_shortlist TO app_employer, app_recruiter;
GRANT SELECT ON application, interview, offer, application_answer TO app_employer, app_recruiter;
GRANT INSERT, UPDATE ON interview, offer TO app_employer, app_recruiter;
GRANT INSERT ON application_status_history, profile_view_event, profile_download_event, outreach_batch, outreach_recipient TO app_employer, app_recruiter;
GRANT SELECT ON wallet, wallet_ledger_entry, subscription, invoice, payment_order, organisation, organisation_location, account TO app_employer, app_recruiter;
GRANT INSERT ON wallet_ledger_entry, payment_order TO app_employer;
GRANT SELECT, INSERT, UPDATE ON sourcing_request TO app_employer, app_recruiter;
GRANT INSERT ON sourcing_decision TO app_employer;
GRANT SELECT ON sourcing_request, sourcing_decision, sourcing_shortlist_entry, job_requirement TO app_consultant;
GRANT SELECT, INSERT, UPDATE ON sourcing_shortlist_entry TO app_consultant;
GRANT INSERT ON sourcing_request, profile_view_event TO app_consultant;
GRANT SELECT ON notification TO app_employer, app_recruiter, app_consultant;
GRANT SELECT ON organisation_recruiter_map TO app_recruiter, app_employer;
GRANT EXECUTE ON FUNCTION sp_start_session(bigint,bigint,bigint,text,interval), sp_end_session(bigint,text), sp_notify(bigint,text,text,jsonb), sp_move_application_status(bigint,bigint,text,text),
  sp_download_profile(bigint,bigint,bigint,bigint,integer,text), sp_recharge_wallet(bigint,numeric,bigint,text), sp_add_phone(bigint,bigint,text,boolean) TO app_candidate, app_employer, app_recruiter, app_consultant, app_admin;
GRANT EXECUTE ON FUNCTION sp_revoke_session(bigint,bigint,text), sp_allocate_seat(bigint,bigint), sp_release_seat(bigint,bigint), sp_add_org_identifier(bigint,bigint,text,text), sp_run_analytics_etl() TO app_admin;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO app_employer;  -- funnel marts (RLS is not applied to marts: funnel is org-keyed, filtered by the access layer)

-- 6. Retention role: may drop partitions and anonymise, never touch ledgers
GRANT SELECT, UPDATE ON candidate_profile TO retention_job;

-- 7. Candidate visibility view (blocked parties see nothing). Runs with OWNER rights (base SELECT is revoked from employer/recruiter/consultant),
--    so the viewer is read from app.user_id and filtered inside (deviation D9, documented). security_barrier prevents predicate leaks.
CREATE VIEW v_candidate_visible WITH (security_barrier = true) AS
SELECT cp.id, cp.app_user_id, cp.full_name, cp.headline, cp.summary, cp.current_city_id, cp.total_experience_months, cp.notice_period_days,
       CASE WHEN sd.code = 'disclosed' THEN cp.expected_salary_min END AS expected_salary_min,
       CASE WHEN sd.code = 'disclosed' THEN cp.expected_salary_max END AS expected_salary_max,
       CASE WHEN sd.code = 'disclosed' THEN cp.expected_salary_currency_id END AS expected_salary_currency_id,
       cp.profile_completion_pct, cp.last_active_at
  FROM candidate_profile cp
  JOIN enum_value sd ON sd.id = cp.salary_disclosure_enum_value_id
  JOIN enum_value vis ON vis.id = cp.visibility_enum_value_id
 WHERE cp.deleted_at IS NULL AND cp.anonymised_at IS NULL AND vis.code <> 'hidden'
   AND NOT fn_is_blocked(cp.id, fn_current_user_id());
GRANT SELECT ON v_candidate_visible TO app_employer, app_recruiter, app_consultant, app_admin;

-- masked support view: email/phone never exposed (PII note)
CREATE VIEW v_support_candidate WITH (security_barrier = true) AS
SELECT cp.id, left(u.email, 2) || '***@' || split_part(u.email, '@', 2) AS email_masked, cp.full_name, cp.current_city_id, cp.profile_completion_pct
  FROM candidate_profile cp JOIN app_user u ON u.id = cp.app_user_id WHERE cp.deleted_at IS NULL;
GRANT SELECT ON v_support_candidate TO app_admin;

-- 8. Row-level security
ALTER TABLE job_requirement ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_requirement FORCE ROW LEVEL SECURITY;      -- applies to the owner too; the migration/seed run as superuser (bypass) on purpose
CREATE POLICY pol_job_requirement_admin ON job_requirement FOR ALL TO app_admin USING (true) WITH CHECK (true);
CREATE POLICY pol_job_requirement_recruiter ON job_requirement FOR SELECT TO app_recruiter
  USING (organisation_id IN (SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = fn_current_user_id() AND deleted_at IS NULL
                                AND current_date >= valid_from AND (valid_to IS NULL OR current_date <= valid_to)));
CREATE POLICY pol_job_requirement_recruiter_write ON job_requirement FOR UPDATE TO app_recruiter
  USING (organisation_id IN (SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = fn_current_user_id() AND deleted_at IS NULL AND current_date >= valid_from AND (valid_to IS NULL OR current_date <= valid_to)))
  WITH CHECK (organisation_id IN (SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = fn_current_user_id() AND deleted_at IS NULL AND current_date >= valid_from AND (valid_to IS NULL OR current_date <= valid_to)));
CREATE POLICY pol_job_requirement_employer ON job_requirement FOR ALL TO app_employer
  USING (organisation_id IN (SELECT scope_organisation_id FROM user_role WHERE app_user_id = fn_current_user_id() AND deleted_at IS NULL AND current_date BETWEEN valid_from AND COALESCE(valid_to, 'infinity')))
  WITH CHECK (organisation_id IN (SELECT scope_organisation_id FROM user_role WHERE app_user_id = fn_current_user_id() AND deleted_at IS NULL AND current_date BETWEEN valid_from AND COALESCE(valid_to, 'infinity')));
CREATE POLICY pol_job_requirement_consultant ON job_requirement FOR SELECT TO app_consultant USING (is_open_to_consultants AND deleted_at IS NULL);
CREATE POLICY pol_job_requirement_candidate ON job_requirement FOR SELECT TO app_candidate
  USING (deleted_at IS NULL AND publish_state_enum_value_id = fn_enum_id('publish_state', 'published'));
-- recruiter/employer/consultant helper views and policies need to read the grant tables inside policies: grant SELECT on them (done above)
GRANT SELECT ON user_role TO app_employer, app_recruiter, app_consultant, app_candidate;

ALTER TABLE candidate_profile ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_profile FORCE ROW LEVEL SECURITY;
CREATE POLICY pol_candidate_profile_admin ON candidate_profile FOR ALL TO app_admin USING (true) WITH CHECK (true);
CREATE POLICY pol_candidate_profile_retention ON candidate_profile FOR ALL TO retention_job USING (true) WITH CHECK (true);
CREATE POLICY pol_candidate_profile_self_read ON candidate_profile FOR SELECT TO app_candidate USING (app_user_id = fn_current_user_id());
CREATE POLICY pol_candidate_profile_self_write ON candidate_profile FOR UPDATE TO app_candidate USING (app_user_id = fn_current_user_id()) WITH CHECK (app_user_id = fn_current_user_id());
CREATE POLICY pol_candidate_profile_self_insert ON candidate_profile FOR INSERT TO app_candidate WITH CHECK (app_user_id = fn_current_user_id());   -- recruiters have no INSERT grant at all

ALTER TABLE application ENABLE ROW LEVEL SECURITY;
ALTER TABLE application FORCE ROW LEVEL SECURITY;
CREATE POLICY pol_application_admin ON application FOR ALL TO app_admin USING (true) WITH CHECK (true);
CREATE POLICY pol_application_candidate ON application FOR ALL TO app_candidate
  USING (candidate_profile_id IN (SELECT id FROM candidate_profile WHERE app_user_id = fn_current_user_id()))
  WITH CHECK (candidate_profile_id IN (SELECT id FROM candidate_profile WHERE app_user_id = fn_current_user_id()));
CREATE POLICY pol_application_org ON application FOR SELECT TO app_recruiter, app_employer
  USING (job_requirement_id IN (SELECT id FROM job_requirement));   -- reuses the job_requirement policies of the calling role
GRANT SELECT ON candidate_profile TO app_candidate;

ALTER TABLE sourcing_request ENABLE ROW LEVEL SECURITY;
ALTER TABLE sourcing_request FORCE ROW LEVEL SECURITY;
CREATE POLICY pol_sourcing_admin ON sourcing_request FOR ALL TO app_admin USING (true) WITH CHECK (true);
CREATE POLICY pol_sourcing_consultant ON sourcing_request FOR ALL TO app_consultant
  USING (consultant_app_user_id IS NULL OR consultant_app_user_id = fn_current_user_id())
  WITH CHECK (requested_by_app_user_id = fn_current_user_id());
CREATE POLICY pol_sourcing_org ON sourcing_request FOR ALL TO app_employer, app_recruiter
  USING (organisation_id IN (SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = fn_current_user_id() AND deleted_at IS NULL AND current_date BETWEEN valid_from AND COALESCE(valid_to, 'infinity')
                             UNION SELECT scope_organisation_id FROM user_role WHERE app_user_id = fn_current_user_id() AND deleted_at IS NULL AND scope_organisation_id IS NOT NULL))
  WITH CHECK (true);

ALTER TABLE wallet ENABLE ROW LEVEL SECURITY;
ALTER TABLE wallet FORCE ROW LEVEL SECURITY;
CREATE POLICY pol_wallet_admin ON wallet FOR ALL TO app_admin USING (true) WITH CHECK (true);
CREATE POLICY pol_wallet_org ON wallet FOR SELECT TO app_employer, app_recruiter
  USING (account_id IN (SELECT o.account_id FROM organisation o WHERE o.id IN (SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = fn_current_user_id() AND deleted_at IS NULL
                         UNION SELECT scope_organisation_id FROM user_role WHERE app_user_id = fn_current_user_id() AND deleted_at IS NULL AND scope_organisation_id IS NOT NULL)));
GRANT SELECT ON organisation, organisation_recruiter_map, user_role TO app_employer, app_recruiter;

-- 9. Audit triggers on remaining sensitive tables (the rest are attached in their module files)
CREATE TRIGGER trg_candidate_identity_audit AFTER INSERT OR UPDATE ON candidate_identity_verification FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');
CREATE TRIGGER trg_account_status_audit AFTER INSERT ON account_status_history FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_created','record_created');
CREATE TRIGGER trg_profile_view_audit AFTER INSERT ON profile_view_event FOR EACH ROW EXECUTE FUNCTION fn_audit_row('profile_viewed','profile_viewed','profile_viewed');
