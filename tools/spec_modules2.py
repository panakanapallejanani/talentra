from spec_modules1 import T, M, PSTART

# ------------------------------------------------------------------ 06 JOBS AND APPLICATIONS (Member C)
jobs = M("06_jobs.sql", "jobs", "Jobs and Applications (common, Member C writes)", [
 T("job_requirement", "S", """
organisation_id fk:organisation
posted_by_app_user_id fk:app_user
category_enum_value_id ev:job_category
title v200
description text
description_language_id fk:spoken_language null -- NULL when unknown
job_role_id fk:job_role null -- optional
industry_id fk:industry null -- optional
employment_type_enum_value_id ev:employment_type
work_type_enum_value_id ev:work_type
status_enum_value_id ev:job_status
publish_state_enum_value_id ev:publish_state
is_open_to_consultants bool d=false
salary_min m null -- NULL = not disclosed (never 0)
salary_max m null -- NULL = not disclosed or no upper bound
salary_currency_id fk:currency null -- NULL only when no salary stored
min_experience_months smallint null -- NULL = no requirement
published_on date null -- NULL until published
expires_on date null -- NULL = no expiry""",
   ["CONSTRAINT uq_job_requirement_org UNIQUE (id, organisation_id)",
    "CONSTRAINT uq_job_requirement_consultant UNIQUE (id, is_open_to_consultants)",
    "CONSTRAINT ck_job_requirement_salary CHECK ((salary_min IS NULL OR salary_min > 0) AND (salary_max IS NULL OR salary_max > 0) AND (salary_max IS NULL OR salary_min IS NULL OR salary_max >= salary_min))",
    "CONSTRAINT ck_job_requirement_salary_ccy CHECK ((salary_min IS NULL AND salary_max IS NULL) = (salary_currency_id IS NULL))",
    "CONSTRAINT ck_job_requirement_exp CHECK (min_experience_months >= 0)",
    "CONSTRAINT ck_job_requirement_expiry CHECK (expires_on IS NULL OR published_on IS NULL OR expires_on >= published_on)"],
   post="""CREATE INDEX idx_job_requirement_status_published ON job_requirement (status_enum_value_id, published_on DESC) WHERE deleted_at IS NULL;
CREATE INDEX idx_job_requirement_title_trgm ON job_requirement USING gin (title gin_trgm_ops);
CREATE FUNCTION fn_job_status_history() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF TG_OP = 'INSERT' OR NEW.status_enum_value_id IS DISTINCT FROM OLD.status_enum_value_id THEN
    INSERT INTO job_requirement_status_history (job_requirement_id, from_status_enum_value_id, to_status_enum_value_id)
    VALUES (NEW.id, CASE WHEN TG_OP = 'UPDATE' THEN OLD.status_enum_value_id END, NEW.status_enum_value_id);
  END IF; RETURN NEW;
END $f$;""", purpose="Job requirement supertype for ALL eight categories incl. gig (decision G1)"),
 T("job_position", "S", """
job_requirement_id fk:job_requirement cas
position_title v200
vacancy_count smallint
filled_count smallint d=0""", ["CONSTRAINT ck_job_position_vacancy CHECK (vacancy_count > 0)", "CONSTRAINT ck_job_position_filled CHECK (filled_count BETWEEN 0 AND vacancy_count)"], purpose="Positions within a requirement"),
 T("job_requirement_skill", "R", """
job_requirement_id fk:job_requirement cas
skill_id fk:skill
importance_enum_value_id ev:importance
min_years numeric(4,1) null -- NULL = no minimum""", ["CONSTRAINT uq_job_requirement_skill UNIQUE (job_requirement_id, skill_id)", "CONSTRAINT ck_job_requirement_skill_years CHECK (min_years >= 0)"], purpose="Required skills"),
 T("job_requirement_location", "R", """
job_requirement_id fk:job_requirement cas
city_id fk:city""", ["CONSTRAINT uq_job_requirement_location UNIQUE (job_requirement_id, city_id)"], purpose="Job locations"),
 T("job_requirement_status_history", "A", """
job_requirement_id fk:job_requirement
from_status_enum_value_id ev:job_status null -- NULL on creation
to_status_enum_value_id ev:job_status
changed_at ts d=now()""", post="""CREATE TRIGGER trg_job_requirement_status AFTER INSERT OR UPDATE OF status_enum_value_id ON job_requirement FOR EACH ROW EXECUTE FUNCTION fn_job_status_history();""", purpose="Status changes"),
 T("questionnaire", "S", """
job_requirement_id fk:job_requirement cas
title v200""", purpose="Screening questionnaire"),
 T("questionnaire_question", "S", """
questionnaire_id fk:questionnaire cas
question_text v500
answer_type_enum_value_id ev:answer_type
is_required bool d=true
sort_order integer d=0""", purpose="Questions"),
 T("questionnaire_option", "S", """
questionnaire_question_id fk:questionnaire_question cas
option_text v300
is_knockout bool d=false""", purpose="Options for choice questions"),
 T("application", "S", """
job_requirement_id fk:job_requirement
candidate_profile_id fk:candidate_profile
current_status_enum_value_id ev:application_status
resume_version_id fk:resume_version null -- NULL if applied with profile only
source_enum_value_id ev:application_source
applied_at ts d=now()""",
   ["CONSTRAINT uq_application_job_candidate UNIQUE (job_requirement_id, candidate_profile_id)"],
   pk=("job_requirement_id", "id"), part=("hash", "job_requirement_id", 64),
   post="""CREATE INDEX idx_application_id ON application (id);
CREATE INDEX idx_application_pipeline ON application (job_requirement_id, current_status_enum_value_id);
CREATE INDEX idx_application_candidate_applied ON application (candidate_profile_id, applied_at DESC) INCLUDE (job_requirement_id, current_status_enum_value_id);""",
   purpose="100M target, HASH(job_requirement_id) x 64, PK includes partition key (deviation D8)", noidx=("candidate_profile_id",)),
 T("application_answer", "S", """
application_id bigint
job_requirement_id fk:job_requirement
questionnaire_question_id fk:questionnaire_question
questionnaire_option_id fk:questionnaire_option null -- NULL for free-text answers
answer_text v2000 null -- NULL for option answers""",
   ["CONSTRAINT fk_application_answer_application FOREIGN KEY (job_requirement_id, application_id) REFERENCES application (job_requirement_id, id) ON DELETE CASCADE ON UPDATE RESTRICT",
    "CONSTRAINT ck_application_answer_value CHECK (questionnaire_option_id IS NOT NULL OR answer_text IS NOT NULL)"],
   post="CREATE INDEX idx_application_answer_application ON application_answer (job_requirement_id, application_id);\nCREATE TRIGGER trg_application_answer_copy BEFORE INSERT ON application_answer FOR EACH ROW EXECUTE FUNCTION fn_copy_job_requirement_id();"),
 T("application_status_history", "A", """
application_id bigint
job_requirement_id fk:job_requirement
from_status_enum_value_id ev:application_status null -- NULL on first status
to_status_enum_value_id ev:application_status
changed_at ts d=now()
reason v500 null -- optional""",
   ["CONSTRAINT fk_application_status_history_application FOREIGN KEY (job_requirement_id, application_id) REFERENCES application (job_requirement_id, id) ON DELETE RESTRICT ON UPDATE RESTRICT"],
   post="CREATE INDEX idx_application_status_history_application ON application_status_history (job_requirement_id, application_id, changed_at);\nCREATE TRIGGER trg_application_status_history_copy BEFORE INSERT ON application_status_history FOR EACH ROW EXECUTE FUNCTION fn_copy_job_requirement_id();"),
 T("interview", "S", """
application_id bigint
job_requirement_id fk:job_requirement
mode_enum_value_id ev:interview_mode
scheduled_start ts
scheduled_end ts
outcome_enum_value_id ev:interview_outcome null -- NULL until held""",
   ["CONSTRAINT fk_interview_application FOREIGN KEY (job_requirement_id, application_id) REFERENCES application (job_requirement_id, id) ON DELETE CASCADE ON UPDATE RESTRICT",
    "CONSTRAINT ck_interview_times CHECK (scheduled_end > scheduled_start)"],
   post="CREATE INDEX idx_interview_application ON interview (job_requirement_id, application_id);\nCREATE TRIGGER trg_interview_copy BEFORE INSERT ON interview FOR EACH ROW EXECUTE FUNCTION fn_copy_job_requirement_id();"),
 T("offer", "S", """
application_id bigint
job_requirement_id fk:job_requirement
offered_salary m null -- NULL = not disclosed
offered_currency_id fk:currency null -- required with salary
offered_on date
response_enum_value_id ev:offer_response null -- NULL until candidate responds
joining_on date null -- NULL until agreed""",
   ["CONSTRAINT fk_offer_application FOREIGN KEY (job_requirement_id, application_id) REFERENCES application (job_requirement_id, id) ON DELETE CASCADE ON UPDATE RESTRICT",
    "CONSTRAINT ck_offer_salary CHECK ((offered_salary IS NULL OR offered_salary > 0) AND ((offered_salary IS NULL) = (offered_currency_id IS NULL)))"],
   post="CREATE INDEX idx_offer_application ON offer (job_requirement_id, application_id);\nCREATE TRIGGER trg_offer_copy BEFORE INSERT ON offer FOR EACH ROW EXECUTE FUNCTION fn_copy_job_requirement_id();"),
 T("job_shortlist", "S", """
job_requirement_id fk:job_requirement
candidate_profile_id fk:candidate_profile
shortlisted_by_app_user_id fk:app_user
origin_enum_value_id ev:shortlist_origin""", ["CONSTRAINT uq_job_shortlist UNIQUE (job_requirement_id, candidate_profile_id)"], purpose="Employer shortlists"),
 T("candidate_job_search_history", "A", """
candidate_profile_id fk:candidate_profile
query_text v300 null -- NULL for filter-only searches
filters jsonb null -- NULL if none
result_count integer
searched_at ts d=now()""", purpose="Search history (retention 12 months)"),
 T("saved_job", "S", """
candidate_profile_id fk:candidate_profile cas
job_requirement_id fk:job_requirement""", ["CONSTRAINT uq_saved_job UNIQUE (candidate_profile_id, job_requirement_id)"], purpose="Jobs saved by candidates"),
], pre="""
-- Partition-key copy for children of application (deviation D8): the composite FK needs job_requirement_id.
CREATE FUNCTION fn_copy_job_requirement_id() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF NEW.job_requirement_id IS NULL THEN
    SELECT a.job_requirement_id INTO NEW.job_requirement_id FROM application a WHERE a.id = NEW.application_id;
  END IF; RETURN NEW;
END $f$;""")

# ------------------------------------------------------------------ 07 GIG (Member C)
gig = M("07_gig.sql", "gig", "Gig marketplace (Member C)", [
 T("gig_worker_profile", "S", """
app_user_id fk:app_user uq
candidate_profile_id fk:candidate_profile null -- optional link when the same person is also a candidate
headline v200
base_city_id fk:city null -- optional
default_charge_rate m null -- NULL = not set
rate_currency_id fk:currency null -- required with rate
rate_unit_enum_value_id ev:gig_rate_unit null -- required with rate
avg_rating numeric(3,2) null -- derived, NULL until rated""",
   ["CONSTRAINT ck_gig_worker_rate CHECK (default_charge_rate IS NULL OR (default_charge_rate > 0 AND rate_currency_id IS NOT NULL AND rate_unit_enum_value_id IS NOT NULL))",
    "CONSTRAINT ck_gig_worker_avg CHECK (avg_rating BETWEEN 1 AND 5)"], purpose="Separate gig worker profile (decision G1)"),
 T("gig_service_offering", "S", """
gig_worker_profile_id fk:gig_worker_profile cas
skill_id fk:skill
charge_rate m null -- NULL = use profile default
rate_currency_id fk:currency null -- required with rate""",
   ["CONSTRAINT uq_gig_service_offering UNIQUE (gig_worker_profile_id, skill_id)", "CONSTRAINT ck_gig_offering_rate CHECK (charge_rate IS NULL OR (charge_rate > 0 AND rate_currency_id IS NOT NULL))"], purpose="Services offered"),
 T("gig_availability", "S", """
gig_worker_profile_id fk:gig_worker_profile
start_ts ts
end_ts ts""",
   ["CONSTRAINT ck_gig_availability_window CHECK (end_ts > start_ts)",
    "available_during tstzrange GENERATED ALWAYS AS (tstzrange(start_ts, end_ts, '[)')) STORED",
    "CONSTRAINT ex_gig_availability_worker EXCLUDE USING gist (gig_worker_profile_id WITH =, available_during WITH &&) WHERE (deleted_at IS NULL)"], purpose="Worker availability windows, overlap rejected"),
 T("gig_request", "S", """
job_requirement_id fk:job_requirement uq
window_start ts
window_end ts
price_model_enum_value_id ev:gig_price_model
price_amount m
price_currency_id fk:currency""",
   ["CONSTRAINT ck_gig_request_window CHECK (window_end > window_start)", "CONSTRAINT ck_gig_request_price CHECK (price_amount > 0)"],
   post="""CREATE FUNCTION fn_chk_gig_category() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF (SELECT category_enum_value_id FROM job_requirement WHERE id = NEW.job_requirement_id) <> fn_enum_id('job_category','gig') THEN
    RAISE EXCEPTION 'gig_request requires job_requirement.category = gig' USING ERRCODE = 'check_violation'; END IF;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_gig_request_category BEFORE INSERT OR UPDATE OF job_requirement_id ON gig_request FOR EACH ROW EXECUTE FUNCTION fn_chk_gig_category();""", purpose="1:1 extension of job_requirement, category must be gig"),
 T("gig_application", "S", """
gig_request_id fk:gig_request
gig_worker_profile_id fk:gig_worker_profile
proposed_amount m null -- NULL = accept listed price
status_enum_value_id ev:gig_application_status
decided_by_app_user_id fk:app_user null -- NULL until requester decides""",
   ["CONSTRAINT uq_gig_application UNIQUE (gig_request_id, gig_worker_profile_id)", "CONSTRAINT ck_gig_application_amount CHECK (proposed_amount > 0)"], purpose="Worker applies (one direction only)"),
 T("gig_assignment", "S", """
gig_application_id fk:gig_application uq
gig_worker_profile_id fk:gig_worker_profile
assigned_during tstzrange
handoff_reference v100 null -- NULL until external ack
status_enum_value_id ev:gig_assignment_status
status_is_active bool d=true
last_reconciled_at ts null -- NULL = never reconciled""",
   ["CONSTRAINT ck_gig_assignment_range CHECK (NOT isempty(assigned_during))",
    "CONSTRAINT ex_gig_assignment_worker_window EXCLUDE USING gist (gig_worker_profile_id WITH =, assigned_during WITH &&) WHERE (status_is_active AND deleted_at IS NULL)"],
   post="""CREATE UNIQUE INDEX uq_gig_assignment_handoff ON gig_assignment (handoff_reference) WHERE handoff_reference IS NOT NULL;
CREATE FUNCTION fn_gig_assignment_active() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  NEW.status_is_active := NEW.status_enum_value_id IN (fn_enum_id('gig_assignment_status','handoff_pending'), fn_enum_id('gig_assignment_status','handed_off'), fn_enum_id('gig_assignment_status','in_progress'));
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_gig_assignment_active BEFORE INSERT OR UPDATE ON gig_assignment FOR EACH ROW EXECUTE FUNCTION fn_gig_assignment_active();""",
   purpose="Accepted application + handoff; active windows per worker never overlap"),
 T("gig_earning_reference", "A", """
gig_assignment_id fk:gig_assignment
earning_kind_enum_value_id ev:earning_kind
amount m
currency_id fk:currency
external_event_id v100 uq
source_asof ts""", ["CONSTRAINT ck_gig_earning_amount CHECK (amount >= 0)"], purpose="Earnings mirrored from external system, idempotent by external_event_id"),
 T("gig_worker_list", "S", """
requester_app_user_id fk:app_user
gig_worker_profile_id fk:gig_worker_profile
list_kind_enum_value_id ev:gig_list_kind""", ["CONSTRAINT uq_gig_worker_list UNIQUE (requester_app_user_id, gig_worker_profile_id)"], purpose="Favourite / blacklist"),
 T("gig_rating", "S", """
gig_assignment_id fk:gig_assignment uq
rating_value smallint
comment_text v1000 null -- optional""", ["CONSTRAINT ck_gig_rating_value CHECK (rating_value BETWEEN 1 AND 5)"],
   post="""CREATE FUNCTION fn_gig_rating_avg() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  UPDATE gig_worker_profile w SET avg_rating = (SELECT round(avg(r.rating_value)::numeric, 2) FROM gig_rating r JOIN gig_assignment a ON a.id = r.gig_assignment_id
                                                 WHERE a.gig_worker_profile_id = w.id AND r.deleted_at IS NULL)
   WHERE w.id = (SELECT gig_worker_profile_id FROM gig_assignment WHERE id = NEW.gig_assignment_id);
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_gig_rating_avg AFTER INSERT OR UPDATE ON gig_rating FOR EACH ROW EXECUTE FUNCTION fn_gig_rating_avg();""", purpose="Requester rates completed gig"),
])

# ------------------------------------------------------------------ 08 LICENCES, SEATS, DEVICES, SESSIONS (Member A)
lic = M("08_licence.sql", "licence", "Licences, seats, devices and sessions (Member A)", [
 T("licence", "S", """
account_id fk:account
subscription_id fk:subscription null -- NULL for complimentary licences
max_users integer
max_devices_per_user integer
status_enum_value_id ev:licence_status""", ["CONSTRAINT ck_licence_max_users CHECK (max_users > 0)", "CONSTRAINT ck_licence_max_devices CHECK (max_devices_per_user > 0)"],
   post="CREATE TRIGGER trg_licence_audit AFTER INSERT OR UPDATE OR DELETE ON licence FOR EACH ROW EXECUTE FUNCTION fn_audit_row('licence_changed','licence_changed','record_deleted');", purpose="Licence with hard limits"),
 T("licence_seat", "S", """
licence_id fk:licence
app_user_id fk:app_user
released_at ts null -- NULL = seat held""",
   post="""CREATE UNIQUE INDEX uq_licence_seat_active ON licence_seat (licence_id, app_user_id) WHERE released_at IS NULL AND deleted_at IS NULL;
CREATE TRIGGER trg_licence_seat_audit AFTER INSERT OR UPDATE ON licence_seat FOR EACH ROW EXECUTE FUNCTION fn_audit_row('seat_allocated','seat_released','record_deleted');""", purpose="Seat allocation"),
 T("device", "S", """
app_user_id fk:app_user
device_fingerprint v128
device_label v100 null -- optional
registered_at ts d=now()
revoked_at ts null -- NULL = active""", ["CONSTRAINT uq_device_user_fingerprint UNIQUE (app_user_id, device_fingerprint)"], purpose="Registered devices"),
 T("user_session", "S", """
app_user_id fk:app_user
device_id fk:device
licence_id fk:licence
session_token_hash v64 uq
started_at ts d=now()
last_activity_at ts d=now()
ended_at ts null -- NULL = active
end_reason_enum_value_id ev:session_end_reason null -- NULL while active""",
   ["CONSTRAINT ck_user_session_end CHECK ((ended_at IS NULL) = (end_reason_enum_value_id IS NULL))"],
   post="""CREATE UNIQUE INDEX uq_user_session_device ON user_session (app_user_id, device_id) WHERE ended_at IS NULL;   -- constraint backstop for the device limit
CREATE INDEX idx_user_session_active ON user_session (app_user_id, last_activity_at) WHERE ended_at IS NULL;""", purpose="Sessions counted against the device limit"),
 T("login_attempt", "A", """
app_user_id fk:app_user null -- NULL if email unknown
outcome_enum_value_id ev:login_outcome
device_fingerprint v128 null -- not available before device registration
attempted_at ts d=now()""", part=("range", "attempted_at", "month", PSTART, 36),
   post="CREATE INDEX idx_login_attempt_user_time ON login_attempt (app_user_id, attempted_at DESC);", purpose="Login history incl. limit breaches"),
 T("session_revocation", "A", """
user_session_id fk:user_session
revoked_by_app_user_id fk:app_user
reason v300 null -- optional
revoked_at ts d=now()""", post="CREATE TRIGGER trg_session_revocation_audit AFTER INSERT ON session_revocation FOR EACH ROW EXECUTE FUNCTION fn_audit_row('session_revoked','session_revoked','session_revoked');", purpose="Revocations"),
], post="""
-- ---- Pattern 4.5: seats and device limit under concurrency ----
-- Mechanism: SELECT ... FOR UPDATE on the licence row serialises logins per licence; partial unique index uq_user_session_device is the backstop.
-- Session counting: ended_at IS NULL AND last_activity_at > now() - idle (distinct devices). Release: logout, idle timeout, revocation set ended_at + end_reason.
-- The procedure RETURNS a code instead of RAISE so that the login_attempt + audit_event rows of a breach COMMIT.
CREATE FUNCTION sp_log_login(p_user bigint, p_outcome text, p_fp text) RETURNS void LANGUAGE sql AS $f$
  INSERT INTO login_attempt (app_user_id, outcome_enum_value_id, device_fingerprint) VALUES (p_user, fn_enum_id('login_outcome', p_outcome), p_fp)
$f$;

CREATE FUNCTION sp_start_session(p_user bigint, p_device bigint, p_licence bigint, p_token_hash text, p_idle interval DEFAULT interval '30 minutes')
RETURNS text LANGUAGE plpgsql AS $f$
DECLARE v_max int; v_status bigint; v_active int; v_fp text; v_owner bigint;
BEGIN
  SELECT max_devices_per_user, status_enum_value_id INTO v_max, v_status FROM licence WHERE id = p_licence AND deleted_at IS NULL FOR UPDATE;   -- serialises logins
  IF NOT FOUND THEN RETURN 'NO_LICENCE'; END IF;
  SELECT device_fingerprint, app_user_id INTO v_fp, v_owner FROM device WHERE id = p_device AND revoked_at IS NULL AND deleted_at IS NULL;
  IF NOT FOUND OR v_owner <> p_user THEN RETURN 'BAD_DEVICE'; END IF;
  IF v_status <> fn_enum_id('licence_status', 'active') THEN
    PERFORM sp_log_login(p_user, 'licence_inactive', v_fp); PERFORM fn_audit('licence_inactive', 'licence', p_licence, NULL, p_user); RETURN 'LICENCE_INACTIVE';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM licence_seat WHERE licence_id = p_licence AND app_user_id = p_user AND released_at IS NULL AND deleted_at IS NULL) THEN
    PERFORM sp_log_login(p_user, 'no_seat', v_fp); PERFORM fn_audit('no_seat', 'licence', p_licence, NULL, p_user); RETURN 'NO_SEAT';
  END IF;
  UPDATE user_session SET ended_at = now(), end_reason_enum_value_id = fn_enum_id('session_end_reason', 'idle_timeout')
   WHERE app_user_id = p_user AND ended_at IS NULL AND last_activity_at <= now() - p_idle;                                   -- release expired sessions
  IF EXISTS (SELECT 1 FROM user_session WHERE app_user_id = p_user AND device_id = p_device AND ended_at IS NULL) THEN        -- same device: refresh
    UPDATE user_session SET session_token_hash = p_token_hash, last_activity_at = now() WHERE app_user_id = p_user AND device_id = p_device AND ended_at IS NULL;
    PERFORM sp_log_login(p_user, 'success', v_fp); RETURN 'OK';
  END IF;
  SELECT count(DISTINCT device_id) INTO v_active FROM user_session WHERE app_user_id = p_user AND ended_at IS NULL AND last_activity_at > now() - p_idle;
  IF v_active >= v_max THEN
    PERFORM sp_log_login(p_user, 'device_limit', v_fp);
    PERFORM fn_audit('device_limit_exceeded', 'user_session', NULL, jsonb_build_object('licence_id', p_licence, 'limit', v_max, 'active', v_active), p_user);
    RETURN 'DEVICE_LIMIT';
  END IF;
  INSERT INTO user_session (app_user_id, device_id, licence_id, session_token_hash) VALUES (p_user, p_device, p_licence, p_token_hash);
  UPDATE app_user SET last_login_at = now() WHERE id = p_user;
  PERFORM sp_log_login(p_user, 'success', v_fp); PERFORM fn_audit('login_success', 'app_user', p_user, NULL, p_user);
  RETURN 'OK';
END $f$;

CREATE FUNCTION sp_end_session(p_session bigint, p_reason text DEFAULT 'logout') RETURNS void LANGUAGE sql AS $f$
  UPDATE user_session SET ended_at = now(), end_reason_enum_value_id = fn_enum_id('session_end_reason', p_reason) WHERE id = p_session AND ended_at IS NULL
$f$;

-- Revoking a session is auditable: closes it, writes session_revocation (which triggers the audit row).
CREATE FUNCTION sp_revoke_session(p_session bigint, p_by bigint, p_reason text DEFAULT NULL) RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  PERFORM sp_end_session(p_session, 'revoked');
  INSERT INTO session_revocation (user_session_id, revoked_by_app_user_id, reason) VALUES (p_session, p_by, p_reason);
END $f$;

-- Seat allocation uses the same licence lock; seat count must stay below max_users.
CREATE FUNCTION sp_allocate_seat(p_licence bigint, p_user bigint) RETURNS text LANGUAGE plpgsql AS $f$
DECLARE v_max int; v_used int;
BEGIN
  SELECT max_users INTO v_max FROM licence WHERE id = p_licence AND deleted_at IS NULL FOR UPDATE;
  IF NOT FOUND THEN RETURN 'NO_LICENCE'; END IF;
  IF EXISTS (SELECT 1 FROM licence_seat WHERE licence_id = p_licence AND app_user_id = p_user AND released_at IS NULL AND deleted_at IS NULL) THEN RETURN 'OK'; END IF;
  SELECT count(*) INTO v_used FROM licence_seat WHERE licence_id = p_licence AND released_at IS NULL AND deleted_at IS NULL;
  IF v_used >= v_max THEN PERFORM fn_audit('licence_changed', 'licence', p_licence, jsonb_build_object('seat_limit', v_max)); RETURN 'SEAT_LIMIT'; END IF;
  INSERT INTO licence_seat (licence_id, app_user_id) VALUES (p_licence, p_user); RETURN 'OK';
END $f$;

CREATE FUNCTION sp_release_seat(p_licence bigint, p_user bigint) RETURNS void LANGUAGE sql AS $f$
  UPDATE licence_seat SET released_at = now() WHERE licence_id = p_licence AND app_user_id = p_user AND released_at IS NULL
$f$;
""")

# ------------------------------------------------------------------ 09 SOURCING (Member B)
src = M("09_sourcing.sql", "sourcing", "Sourcing and consultant requests (Member B)", [
 T("sourcing_request", "S", """
job_requirement_id fk:job_requirement
organisation_id fk:organisation
requested_by_app_user_id fk:app_user
consultant_app_user_id fk:app_user null -- NULL = broadcast to consultants
open_to_consultants bool d=true
status_enum_value_id ev:sourcing_status""",
   ["CONSTRAINT ck_sourcing_request_open CHECK (open_to_consultants = true)",
    "CONSTRAINT fk_sourcing_request_job_open FOREIGN KEY (job_requirement_id, open_to_consultants) REFERENCES job_requirement (id, is_open_to_consultants) ON DELETE RESTRICT ON UPDATE RESTRICT",
    "CONSTRAINT fk_sourcing_request_job_org FOREIGN KEY (job_requirement_id, organisation_id) REFERENCES job_requirement (id, organisation_id) ON DELETE RESTRICT ON UPDATE RESTRICT"],
   purpose="Consultant rule enforced by composite FK (B46): a non-open job cannot be referenced"),
 T("sourcing_decision", "A", """
sourcing_request_id fk:sourcing_request
decided_by_app_user_id fk:app_user
decision_enum_value_id ev:sourcing_decision
reason v500 null -- optional
decided_at ts d=now()""", post="""CREATE FUNCTION fn_sourcing_decision_apply() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  UPDATE sourcing_request SET status_enum_value_id = fn_enum_id('sourcing_status', (SELECT code FROM enum_value WHERE id = NEW.decision_enum_value_id)) WHERE id = NEW.sourcing_request_id;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_sourcing_decision_apply AFTER INSERT ON sourcing_decision FOR EACH ROW EXECUTE FUNCTION fn_sourcing_decision_apply();""", purpose="Acceptance or decline"),
 T("sourcing_shortlist_entry", "S", """
sourcing_request_id fk:sourcing_request
candidate_profile_id fk:candidate_profile
job_shortlist_id fk:job_shortlist null -- NULL until employer accepts""", ["CONSTRAINT uq_sourcing_shortlist_entry UNIQUE (sourcing_request_id, candidate_profile_id)"], purpose="Candidates a consultant proposes"),
 T("outreach_batch", "S", """
sender_app_user_id fk:app_user
job_requirement_id fk:job_requirement null -- NULL for generic outreach
channel_enum_value_id ev:outreach_channel
credit_ledger_entry_id fk:wallet_ledger_entry null -- NULL for free-tier outreach
sent_at ts null -- NULL = draft""", purpose="Bulk outreach"),
 T("outreach_recipient", "S", """
outreach_batch_id fk:outreach_batch cas
candidate_profile_id fk:candidate_profile
delivery_status_enum_value_id ev:outreach_delivery""", ["CONSTRAINT uq_outreach_recipient UNIQUE (outreach_batch_id, candidate_profile_id)"],
   post="""CREATE FUNCTION fn_reject_blocked_recipient() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF fn_is_blocked(NEW.candidate_profile_id, (SELECT sender_app_user_id FROM outreach_batch WHERE id = NEW.outreach_batch_id)) THEN
    RAISE EXCEPTION 'candidate has blocked this sender' USING ERRCODE = 'insufficient_privilege'; END IF;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_outreach_recipient_blocked BEFORE INSERT OR UPDATE OF candidate_profile_id ON outreach_recipient FOR EACH ROW EXECUTE FUNCTION fn_reject_blocked_recipient();""",
   purpose="Recipients per batch; blocked candidates rejected by trigger"),
], pre="""
-- Has the candidate blocked this viewer (user) or one of the viewer's organisations? Used by v_candidate_visible, outreach trigger, tests.
CREATE FUNCTION fn_is_blocked(p_candidate_profile bigint, p_viewer bigint) RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS $f$
  SELECT EXISTS (
    SELECT 1 FROM candidate_profile cp JOIN block_entry b ON b.blocker_app_user_id = cp.app_user_id
     WHERE cp.id = p_candidate_profile AND b.unblocked_at IS NULL AND b.deleted_at IS NULL
       AND (b.blocked_app_user_id = p_viewer
            OR b.blocked_organisation_id IN (SELECT m.organisation_id FROM organisation_recruiter_map m
                                              WHERE m.recruiter_app_user_id = p_viewer AND m.deleted_at IS NULL AND current_date BETWEEN m.valid_from AND COALESCE(m.valid_to, 'infinity')
                                             UNION SELECT ur.scope_organisation_id FROM user_role ur
                                              WHERE ur.app_user_id = p_viewer AND ur.deleted_at IS NULL AND ur.scope_organisation_id IS NOT NULL AND current_date BETWEEN ur.valid_from AND COALESCE(ur.valid_to, 'infinity'))))
$f$;""")

# ------------------------------------------------------------------ 10 MONEY (Member C)
money = M("10_money.sql", "money", "Subscriptions, wallet, payments, downloads (Member C)", [
 T("plan", "R", """
code v60 uq
display_name v100
price m
currency_id fk:currency
billing_period_enum_value_id ev:billing_period""", ["CONSTRAINT ck_plan_price CHECK (price >= 0)"], purpose="Plans"),
 T("plan_entitlement", "R", """
plan_id fk:plan cas
entitlement_enum_value_id ev:entitlement
limit_value integer null -- NULL = unlimited""", ["CONSTRAINT uq_plan_entitlement UNIQUE (plan_id, entitlement_enum_value_id)", "CONSTRAINT ck_plan_entitlement_limit CHECK (limit_value >= 0)"], purpose="Entitlements per plan"),
 T("subscription", "S", """
account_id fk:account
plan_id fk:plan
licence_scope_id bigint
starts_on date
ends_on date
status_enum_value_id ev:subscription_status
cancelled_at ts null -- NULL = not cancelled""",
   ["CONSTRAINT ck_subscription_dates CHECK (ends_on >= starts_on)",
    "period daterange GENERATED ALWAYS AS (daterange(starts_on, ends_on, '[]')) STORED",
    "CONSTRAINT ex_subscription_period EXCLUDE USING gist (licence_scope_id WITH =, period WITH &&) WHERE (deleted_at IS NULL)"],
   post="CREATE TRIGGER trg_subscription_audit AFTER INSERT OR UPDATE ON subscription FOR EACH ROW EXECUTE FUNCTION fn_audit_row('subscription_changed','subscription_changed','record_deleted');", purpose="Subscription periods never overlap per licence scope"),
 T("wallet", "S", """
account_id fk:account
currency_id fk:currency
balance m d=0""", ["CONSTRAINT uq_wallet_account_currency UNIQUE (account_id, currency_id)", "CONSTRAINT ck_wallet_balance CHECK (balance >= 0)"], purpose="Wallet per account and currency; balance changed only by ledger trigger"),
 T("payment_order", "S", """
account_id fk:account
gateway_reference v100 uq
amount m
currency_id fk:currency
status_enum_value_id ev:payment_status
paid_at ts null -- NULL until captured""", ["CONSTRAINT ck_payment_order_amount CHECK (amount > 0)"],
   post="CREATE TRIGGER trg_payment_order_audit AFTER INSERT OR UPDATE ON payment_order FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');", purpose="Gateway orders: token only, no card data"),
 T("wallet_ledger_entry", "A", """
wallet_id fk:wallet
entry_kind_enum_value_id ev:ledger_entry_kind
amount m
currency_id fk:currency
reverses_entry_id fk:wallet_ledger_entry null -- NULL unless a correction
payment_order_id fk:payment_order null -- NULL for consumption entries
idempotency_key v100 uq
created_for_ref v100 null -- optional business reference""", ["CONSTRAINT ck_wallet_ledger_amount CHECK (amount <> 0)"],
   post="""CREATE UNIQUE INDEX uq_wallet_ledger_entry_reverses ON wallet_ledger_entry (reverses_entry_id) WHERE reverses_entry_id IS NOT NULL;
CREATE INDEX idx_wallet_ledger_entry_wallet_id_created_at ON wallet_ledger_entry (wallet_id, created_at DESC);
CREATE FUNCTION fn_ledger_validate() RETURNS trigger LANGUAGE plpgsql AS $f$
DECLARE w record; o record; k text := (SELECT code FROM enum_value WHERE id = NEW.entry_kind_enum_value_id);
BEGIN
  SELECT currency_id INTO w FROM wallet WHERE id = NEW.wallet_id;
  IF w.currency_id <> NEW.currency_id THEN RAISE EXCEPTION 'ledger currency differs from wallet currency' USING ERRCODE = 'check_violation'; END IF;
  IF (NEW.reverses_entry_id IS NOT NULL) <> (k = 'correction') THEN RAISE EXCEPTION 'reverses_entry_id must be set if and only if kind = correction' USING ERRCODE = 'check_violation'; END IF;
  IF NEW.reverses_entry_id IS NOT NULL THEN
    SELECT wallet_id, amount INTO o FROM wallet_ledger_entry WHERE id = NEW.reverses_entry_id;
    IF o.wallet_id <> NEW.wallet_id OR o.amount <> -NEW.amount THEN RAISE EXCEPTION 'correction must fully reverse the original entry' USING ERRCODE = 'check_violation'; END IF;
  END IF;
  IF k = 'consume' AND NEW.amount >= 0 THEN RAISE EXCEPTION 'consume entries are negative' USING ERRCODE = 'check_violation'; END IF;
  IF k IN ('recharge','refund') AND NEW.amount <= 0 THEN RAISE EXCEPTION '% entries are positive', k USING ERRCODE = 'check_violation'; END IF;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_wallet_ledger_validate BEFORE INSERT ON wallet_ledger_entry FOR EACH ROW EXECUTE FUNCTION fn_ledger_validate();
-- Balance maintained only here; SECURITY DEFINER because roles have no UPDATE on wallet. CHECK (balance >= 0) rejects overdraft.
CREATE FUNCTION fn_ledger_apply() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $f$
DECLARE k text := (SELECT code FROM enum_value WHERE id = NEW.entry_kind_enum_value_id);
BEGIN
  UPDATE wallet SET balance = balance + NEW.amount WHERE id = NEW.wallet_id;
  PERFORM fn_audit(CASE WHEN k = 'consume' THEN 'wallet_consumed' WHEN k = 'refund' THEN 'refund_issued' ELSE 'wallet_recharged' END, 'wallet_ledger_entry', NEW.id, jsonb_build_object('kind', k));
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_wallet_ledger_apply AFTER INSERT ON wallet_ledger_entry FOR EACH ROW EXECUTE FUNCTION fn_ledger_apply();""", purpose="Append-only signed ledger; corrections reference the original"),
 T("invoice", "S", """
payment_order_id fk:payment_order
invoice_number v40 uq
tax_amount m
total_amount m
currency_id fk:currency
issued_on date""", ["CONSTRAINT ck_invoice_amounts CHECK (tax_amount >= 0 AND total_amount >= tax_amount)"], purpose="Invoices"),
 T("refund", "A", """
payment_order_id fk:payment_order
amount m
currency_id fk:currency
gateway_refund_reference v100 null -- NULL until gateway ack
refunded_at ts d=now()""", ["CONSTRAINT ck_refund_amount CHECK (amount > 0)"],
   post="""CREATE FUNCTION fn_refund_limit() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF (SELECT coalesce(sum(amount),0) FROM refund WHERE payment_order_id = NEW.payment_order_id) > (SELECT amount FROM payment_order WHERE id = NEW.payment_order_id) THEN
    RAISE EXCEPTION 'refunds exceed payment amount' USING ERRCODE = 'check_violation'; END IF;
  PERFORM fn_audit('refund_issued', 'refund', NEW.id); RETURN NEW;
END $f$;
CREATE CONSTRAINT TRIGGER trg_refund_limit AFTER INSERT ON refund DEFERRABLE INITIALLY IMMEDIATE FOR EACH ROW EXECUTE FUNCTION fn_refund_limit();""", purpose="Refunds"),
 T("profile_download_event", "A", """
candidate_profile_id fk:candidate_profile
downloader_app_user_id fk:app_user
organisation_id fk:organisation
wallet_ledger_entry_id fk:wallet_ledger_entry null -- NULL when entitlement covers it
credits_deducted integer
downloaded_at ts d=now()""", ["CONSTRAINT ck_profile_download_credits CHECK (credits_deducted >= 0)"],
   post="""CREATE TRIGGER trg_profile_download_audit AFTER INSERT ON profile_download_event FOR EACH ROW EXECUTE FUNCTION fn_audit_row('profile_downloaded','profile_downloaded','profile_downloaded');
CREATE INDEX idx_profile_download_event_candidate_time ON profile_download_event (candidate_profile_id, downloaded_at DESC);""", purpose="Who downloaded which profile, under which credit deduction"),
], post="""
-- Query Q8: recharge, then consume credit for a profile download. Both idempotent through idempotency_key.
CREATE FUNCTION sp_recharge_wallet(p_wallet bigint, p_amount numeric, p_payment_order bigint, p_key text) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE v bigint; cur bigint;
BEGIN
  SELECT id INTO v FROM wallet_ledger_entry WHERE idempotency_key = p_key; IF FOUND THEN RETURN v; END IF;
  SELECT currency_id INTO cur FROM wallet WHERE id = p_wallet;
  INSERT INTO wallet_ledger_entry (wallet_id, entry_kind_enum_value_id, amount, currency_id, payment_order_id, idempotency_key)
  VALUES (p_wallet, fn_enum_id('ledger_entry_kind','recharge'), p_amount, cur, p_payment_order, p_key) RETURNING id INTO v;
  RETURN v;
END $f$;

CREATE FUNCTION sp_download_profile(p_candidate bigint, p_user bigint, p_org bigint, p_wallet bigint, p_credits integer, p_key text) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE led bigint; ev bigint; cur bigint;
BEGIN
  IF fn_is_blocked(p_candidate, p_user) THEN RAISE EXCEPTION 'candidate has blocked this user' USING ERRCODE = 'insufficient_privilege'; END IF;
  IF p_credits > 0 THEN
    SELECT id INTO led FROM wallet_ledger_entry WHERE idempotency_key = p_key;
    IF led IS NULL THEN
      SELECT currency_id INTO cur FROM wallet WHERE id = p_wallet;
      INSERT INTO wallet_ledger_entry (wallet_id, entry_kind_enum_value_id, amount, currency_id, idempotency_key, created_for_ref)
      VALUES (p_wallet, fn_enum_id('ledger_entry_kind','consume'), -p_credits, cur, p_key, 'download:' || p_candidate) RETURNING id INTO led;
    END IF;
  END IF;
  INSERT INTO profile_download_event (candidate_profile_id, downloader_app_user_id, organisation_id, wallet_ledger_entry_id, credits_deducted)
  VALUES (p_candidate, p_user, p_org, led, p_credits) RETURNING id INTO ev;
  RETURN ev;
END $f$;
""")

# ------------------------------------------------------------------ 11 NOTIFICATIONS AND COMMUNITY (Member D)
notify = M("11_notify.sql", "notify", "Notifications, preferences, community (Member D)", [
 T("notification_preference", "S", """
app_user_id fk:app_user cas
channel_enum_value_id ev:notification_channel
topic_enum_value_id ev:notification_topic
is_enabled bool d=true""", ["CONSTRAINT uq_notification_preference UNIQUE (app_user_id, channel_enum_value_id, topic_enum_value_id)"], purpose="Per-user preferences"),
 T("job_alert", "S", """
candidate_profile_id fk:candidate_profile cas
criteria jsonb
frequency_enum_value_id ev:alert_frequency""", purpose="Saved job alert criteria"),
 T("privacy_setting", "S", """
app_user_id fk:app_user
setting_enum_value_id ev:privacy_setting_key
value_enum_value_id ev:privacy_value""", ["CONSTRAINT uq_privacy_setting UNIQUE (app_user_id, setting_enum_value_id)"], purpose="Privacy settings"),
 T("notification", "S", """
app_user_id fk:app_user
template_key_id fk:ui_label_key
payload jsonb null -- minimal; NULL when the template needs no data
created_for_event_ref v100 uq
read_at ts null -- NULL = unread""", ["CONSTRAINT ck_notification_payload_size CHECK (payload IS NULL OR pg_column_size(payload) < 2048)"],
   post="CREATE INDEX idx_notification_user_unread ON notification (app_user_id, created_at DESC) WHERE read_at IS NULL AND deleted_at IS NULL;", purpose="Notification content (short, idempotent by event ref)"),
 T("notification_delivery", "A", """
notification_id fk:notification
channel_enum_value_id ev:notification_channel
provider_message_id v100 null -- NULL until provider ack
status_enum_value_id ev:delivery_status
status_at ts d=now()""", part=("range", "status_at", "day", "(current_date - 7)", 30),
   post="CREATE INDEX idx_notification_delivery_status ON notification_delivery (status_enum_value_id, status_at);", purpose="High-volume delivery, DAILY partitions notification_delivery_pYYYYMMDD"),
 T("community_post", "S", """
author_app_user_id fk:app_user
body v4000
content_language_id fk:spoken_language null -- NULL = unknown""", purpose="Community posts"),
 T("post_reaction", "R", """
community_post_id fk:community_post cas
app_user_id fk:app_user
reaction_enum_value_id ev:reaction""", ["CONSTRAINT uq_post_reaction UNIQUE (community_post_id, app_user_id, reaction_enum_value_id)"], purpose="Reactions"),
 T("support_ticket", "S", """
raised_by_app_user_id fk:app_user
subject v200
description v4000
status_enum_value_id ev:ticket_status
assigned_to_app_user_id fk:app_user null -- NULL = unassigned""", purpose="Support tickets"),
 T("faq_entry", "R", """
question_key_id fk:ui_label_key
answer_key_id fk:ui_label_key
is_active bool d=true""", purpose="FAQs, text via ui_label_key"),
 T("referral_event", "A", """
referrer_app_user_id fk:app_user
referred_app_user_id fk:app_user null -- NULL until sign-up
referral_code v40
occurred_at ts d=now()""", purpose="Referral tracking"),
 T("social_share_event", "A", """
app_user_id fk:app_user null -- NULL for guests
job_requirement_id fk:job_requirement
network_enum_value_id ev:share_network
shared_at ts d=now()""", purpose="Outbound share events"),
], post="""
-- Notification helper: idempotent by event ref (duplicate events are ignored). In-app delivery row is always written.
CREATE FUNCTION sp_notify(p_user bigint, p_template text, p_event_ref text, p_payload jsonb DEFAULT NULL) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE v bigint;
BEGIN
  INSERT INTO notification (app_user_id, template_key_id, payload, created_for_event_ref)
  VALUES (p_user, (SELECT id FROM ui_label_key WHERE label_key = p_template), p_payload, p_event_ref)
  ON CONFLICT (created_for_event_ref) DO NOTHING RETURNING id INTO v;
  IF v IS NOT NULL THEN
    INSERT INTO notification_delivery (notification_id, channel_enum_value_id, status_enum_value_id)
    VALUES (v, fn_enum_id('notification_channel','in_app'), fn_enum_id('delivery_status','queued'));
  END IF;
  RETURN v;
END $f$;

-- Query Q6: move an application: update + history + notification in one transaction (partition-pruned by job id).
CREATE FUNCTION sp_move_application_status(p_job bigint, p_application bigint, p_to text, p_reason text DEFAULT NULL) RETURNS void LANGUAGE plpgsql AS $f$
DECLARE old_s bigint; cand_user bigint;
BEGIN
  SELECT a.current_status_enum_value_id, cp.app_user_id INTO old_s, cand_user
    FROM application a JOIN candidate_profile cp ON cp.id = a.candidate_profile_id
   WHERE a.job_requirement_id = p_job AND a.id = p_application FOR UPDATE OF a;
  IF NOT FOUND THEN RAISE EXCEPTION 'application not found'; END IF;
  UPDATE application SET current_status_enum_value_id = fn_enum_id('application_status', p_to) WHERE job_requirement_id = p_job AND id = p_application;
  INSERT INTO application_status_history (application_id, job_requirement_id, from_status_enum_value_id, to_status_enum_value_id, reason)
  VALUES (p_application, p_job, old_s, fn_enum_id('application_status', p_to), p_reason);
  PERFORM sp_notify(cand_user, 'notif.application_update', 'app:' || p_application || ':' || p_to);
END $f$;
""")

# ------------------------------------------------------------------ 12 ANALYTICS (Member D)
A = "analytics"
analytics = M("12_analytics.sql", "analytics", "Analytics layer, schema analytics (Member D)", [
 T("an_dim_date", "R", """
date_key integer uq
calendar_date date uq
year_no smallint
quarter_no smallint
month_no smallint
day_no smallint
iso_week_no smallint
is_weekend bool""", schema=A, purpose="Date dimension"),
 T("an_dim_job", "R", """
job_requirement_id bigint
title v200
category_code v60
valid_from ts
valid_to ts null -- NULL = current row
is_current bool d=true""", ["validity tstzrange GENERATED ALWAYS AS (tstzrange(valid_from, valid_to, '[)')) STORED",
                            "CONSTRAINT ex_an_dim_job_validity EXCLUDE USING gist (job_requirement_id WITH =, validity WITH &&)"],
   post="CREATE UNIQUE INDEX uq_an_dim_job_current ON analytics.an_dim_job (job_requirement_id) WHERE is_current;", schema=A, purpose="SCD2: business key without OLTP FK (deviation D4)"),
 T("an_dim_candidate", "R", """
candidate_profile_id bigint
experience_band v30 null -- NULL = unknown experience
city_code v40 null -- NULL = unknown city
valid_from ts
valid_to ts null -- NULL = current row
is_current bool d=true""", ["validity tstzrange GENERATED ALWAYS AS (tstzrange(valid_from, valid_to, '[)')) STORED",
                            "CONSTRAINT ex_an_dim_candidate_validity EXCLUDE USING gist (candidate_profile_id WITH =, validity WITH &&)"],
   post="CREATE UNIQUE INDEX uq_an_dim_candidate_current ON analytics.an_dim_candidate (candidate_profile_id) WHERE is_current;", schema=A, purpose="SCD2, pseudonymised: no name, contact or DOB"),
 T("an_dim_organisation", "R", """
organisation_id bigint
industry_code v60 null -- NULL = unknown industry
valid_from ts
valid_to ts null -- NULL = current row
is_current bool d=true""", ["validity tstzrange GENERATED ALWAYS AS (tstzrange(valid_from, valid_to, '[)')) STORED",
                            "CONSTRAINT ex_an_dim_organisation_validity EXCLUDE USING gist (organisation_id WITH =, validity WITH &&)"],
   post="CREATE UNIQUE INDEX uq_an_dim_organisation_current ON analytics.an_dim_organisation (organisation_id) WHERE is_current;", schema=A, purpose="SCD2"),
 T("an_fact_application", "R", """
application_id bigint uq
an_dim_date_id fk:an_dim_date
an_dim_job_id fk:an_dim_job
an_dim_candidate_id fk:an_dim_candidate
an_dim_organisation_id fk:an_dim_organisation
status_code v60
application_count integer d=1
days_to_status integer null -- NULL for non-terminal""", post="CREATE INDEX idx_an_fact_application_date_brin ON analytics.an_fact_application USING brin (an_dim_date_id);", schema=A, purpose="Application grain fact"),
 T("an_fact_wallet_txn", "R", """
ledger_entry_id bigint uq
an_dim_date_id fk:an_dim_date
an_dim_organisation_id fk:an_dim_organisation
entry_kind_code v60
amount m
currency_code c3""", schema=A, purpose="Credit and revenue fact"),
 T("an_fact_gig_fulfilment", "R", """
gig_assignment_id bigint uq
an_dim_date_id fk:an_dim_date
an_dim_job_id fk:an_dim_job
earned_amount m null -- NULL until reconciled
currency_code c3 null -- NULL until reconciled""", ["CONSTRAINT ck_an_fact_gig_ccy CHECK ((earned_amount IS NULL) = (currency_code IS NULL))"], schema=A, purpose="Gig outcome fact"),
 T("an_agg_daily_funnel", "R", """
an_dim_date_id fk:an_dim_date
an_dim_organisation_id fk:an_dim_organisation
status_code v60
application_count integer
refreshed_at ts d=now()""", ["CONSTRAINT uq_an_agg_daily_funnel UNIQUE (an_dim_date_id, an_dim_organisation_id, status_code)"], schema=A,
   purpose="Aggregate: application funnel per day and organisation (nightly upsert)"),
], post="""
-- ---- date dimension ----
INSERT INTO analytics.an_dim_date (date_key, calendar_date, year_no, quarter_no, month_no, day_no, iso_week_no, is_weekend)
SELECT to_char(d, 'YYYYMMDD')::int, d, extract(year FROM d), extract(quarter FROM d), extract(month FROM d), extract(day FROM d), extract(week FROM d), extract(isodow FROM d) IN (6, 7)
FROM generate_series(DATE '2024-01-01', DATE '2030-12-31', interval '1 day') g(d);

-- ---- SCD2 loads (idempotent: close changed current rows, insert new current rows) ----
CREATE FUNCTION sp_load_an_dim_job() RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  DROP TABLE IF EXISTS pg_temp.src; CREATE TEMP TABLE src AS SELECT j.id, j.title, c.code AS cat FROM job_requirement j JOIN enum_value c ON c.id = j.category_enum_value_id WHERE j.deleted_at IS NULL;
  UPDATE analytics.an_dim_job d SET valid_to = now(), is_current = false FROM src s WHERE d.job_requirement_id = s.id AND d.is_current AND (d.title, d.category_code) IS DISTINCT FROM (s.title, s.cat);
  INSERT INTO analytics.an_dim_job (job_requirement_id, title, category_code, valid_from) SELECT s.id, s.title, s.cat, now() FROM src s
   WHERE NOT EXISTS (SELECT 1 FROM analytics.an_dim_job d WHERE d.job_requirement_id = s.id AND d.is_current);
END $f$;
CREATE FUNCTION sp_load_an_dim_candidate() RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  DROP TABLE IF EXISTS pg_temp.src; CREATE TEMP TABLE src AS SELECT p.id,
    CASE WHEN p.total_experience_months IS NULL THEN NULL WHEN p.total_experience_months < 12 THEN '0-1y' WHEN p.total_experience_months < 36 THEN '1-3y' WHEN p.total_experience_months < 84 THEN '3-7y' ELSE '7y+' END AS band,
    p.current_city_id::text AS city FROM candidate_profile p WHERE p.deleted_at IS NULL AND p.anonymised_at IS NULL;
  UPDATE analytics.an_dim_candidate d SET valid_to = now(), is_current = false FROM src s WHERE d.candidate_profile_id = s.id AND d.is_current AND (d.experience_band, d.city_code) IS DISTINCT FROM (s.band, s.city);
  INSERT INTO analytics.an_dim_candidate (candidate_profile_id, experience_band, city_code, valid_from) SELECT s.id, s.band, s.city, now() FROM src s
   WHERE NOT EXISTS (SELECT 1 FROM analytics.an_dim_candidate d WHERE d.candidate_profile_id = s.id AND d.is_current);
END $f$;
CREATE FUNCTION sp_load_an_dim_organisation() RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  DROP TABLE IF EXISTS pg_temp.src; CREATE TEMP TABLE src AS SELECT o.id, i.display_name AS ind FROM organisation o LEFT JOIN industry i ON i.id = o.industry_id WHERE o.deleted_at IS NULL;
  UPDATE analytics.an_dim_organisation d SET valid_to = now(), is_current = false FROM src s WHERE d.organisation_id = s.id AND d.is_current AND d.industry_code IS DISTINCT FROM s.ind;
  INSERT INTO analytics.an_dim_organisation (organisation_id, industry_code, valid_from) SELECT s.id, s.ind, now() FROM src s
   WHERE NOT EXISTS (SELECT 1 FROM analytics.an_dim_organisation d WHERE d.organisation_id = s.id AND d.is_current);
END $f$;

-- ---- fact loads (upsert by business key) ----
CREATE FUNCTION sp_load_an_fact_application(p_since timestamptz DEFAULT '-infinity') RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE n bigint;
BEGIN
  INSERT INTO analytics.an_fact_application (application_id, an_dim_date_id, an_dim_job_id, an_dim_candidate_id, an_dim_organisation_id, status_code, days_to_status)
  SELECT a.id, dd.id, dj.id, dc.id, dorg.id, st.code,
         CASE WHEN st.code IN ('joined','rejected') THEN (SELECT max(h.changed_at)::date - a.applied_at::date FROM application_status_history h WHERE h.job_requirement_id = a.job_requirement_id AND h.application_id = a.id) END
    FROM application a
    JOIN job_requirement j ON j.id = a.job_requirement_id
    JOIN enum_value st ON st.id = a.current_status_enum_value_id
    JOIN analytics.an_dim_date dd ON dd.calendar_date = a.applied_at::date
    JOIN analytics.an_dim_job dj ON dj.job_requirement_id = j.id AND dj.is_current
    JOIN analytics.an_dim_candidate dc ON dc.candidate_profile_id = a.candidate_profile_id AND dc.is_current
    JOIN analytics.an_dim_organisation dorg ON dorg.organisation_id = j.organisation_id AND dorg.is_current
   WHERE a.updated_at >= p_since
  ON CONFLICT (application_id) DO UPDATE SET status_code = EXCLUDED.status_code, days_to_status = EXCLUDED.days_to_status;
  GET DIAGNOSTICS n = ROW_COUNT; RETURN n;
END $f$;
CREATE FUNCTION sp_load_an_fact_wallet_txn() RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE n bigint;
BEGIN
  INSERT INTO analytics.an_fact_wallet_txn (ledger_entry_id, an_dim_date_id, an_dim_organisation_id, entry_kind_code, amount, currency_code)
  SELECT l.id, dd.id, dorg.id, k.code, l.amount, cu.code
    FROM wallet_ledger_entry l JOIN wallet w ON w.id = l.wallet_id JOIN enum_value k ON k.id = l.entry_kind_enum_value_id JOIN currency cu ON cu.id = l.currency_id
    JOIN analytics.an_dim_date dd ON dd.calendar_date = l.created_at::date
    JOIN LATERAL (SELECT o.id FROM organisation o WHERE o.account_id = w.account_id AND o.parent_organisation_id IS NULL ORDER BY o.id LIMIT 1) ro ON true
    JOIN analytics.an_dim_organisation dorg ON dorg.organisation_id = ro.id AND dorg.is_current
  ON CONFLICT (ledger_entry_id) DO NOTHING;
  GET DIAGNOSTICS n = ROW_COUNT; RETURN n;
END $f$;
CREATE FUNCTION sp_load_an_fact_gig() RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE n bigint;
BEGIN
  INSERT INTO analytics.an_fact_gig_fulfilment (gig_assignment_id, an_dim_date_id, an_dim_job_id, earned_amount, currency_code)
  SELECT a.id, dd.id, dj.id, e.amount, cu.code
    FROM gig_assignment a JOIN gig_application ga ON ga.id = a.gig_application_id JOIN gig_request gr ON gr.id = ga.gig_request_id
    JOIN analytics.an_dim_job dj ON dj.job_requirement_id = gr.job_requirement_id AND dj.is_current
    JOIN analytics.an_dim_date dd ON dd.calendar_date = lower(a.assigned_during)::date
    LEFT JOIN LATERAL (SELECT amount, currency_id FROM gig_earning_reference r WHERE r.gig_assignment_id = a.id ORDER BY source_asof DESC LIMIT 1) e ON true
    LEFT JOIN currency cu ON cu.id = e.currency_id
  ON CONFLICT (gig_assignment_id) DO UPDATE SET earned_amount = EXCLUDED.earned_amount, currency_code = EXCLUDED.currency_code;
  GET DIAGNOSTICS n = ROW_COUNT; RETURN n;
END $f$;

-- ---- aggregate refresh rule: nightly recompute of the trailing p_days days by upsert (p_days = NULL -> full rebuild) ----
CREATE FUNCTION sp_refresh_an_agg_daily_funnel(p_days int DEFAULT 7) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE n bigint;
BEGIN
  INSERT INTO analytics.an_agg_daily_funnel (an_dim_date_id, an_dim_organisation_id, status_code, application_count, refreshed_at)
  SELECT f.an_dim_date_id, f.an_dim_organisation_id, f.status_code, sum(f.application_count), now()
    FROM analytics.an_fact_application f JOIN analytics.an_dim_date d ON d.id = f.an_dim_date_id
   WHERE p_days IS NULL OR d.calendar_date >= current_date - p_days
   GROUP BY 1, 2, 3
  ON CONFLICT (an_dim_date_id, an_dim_organisation_id, status_code) DO UPDATE SET application_count = EXCLUDED.application_count, refreshed_at = EXCLUDED.refreshed_at;
  GET DIAGNOSTICS n = ROW_COUNT; RETURN n;
END $f$;

CREATE FUNCTION sp_run_analytics_etl() RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  PERFORM sp_load_an_dim_job(); PERFORM sp_load_an_dim_candidate(); PERFORM sp_load_an_dim_organisation();
  PERFORM sp_load_an_fact_application(); PERFORM sp_load_an_fact_wallet_txn(); PERFORM sp_load_an_fact_gig();
  PERFORM sp_refresh_an_agg_daily_funnel(NULL);
END $f$;
""")

M2 = [jobs, gig, lic, src, money, notify, analytics]
