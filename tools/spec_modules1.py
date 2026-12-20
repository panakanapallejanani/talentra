def T(name, cls, cols, extras=(), part=None, pk=None, post="", purpose="", schema="public", noidx=()):
    return dict(name=name, cls=cls, cols=cols, extras=list(extras), part=part, pk=pk, post=post, purpose=purpose, schema=schema, noidx=noidx)

def M(file, name, title, tables, pre="", post=""):
    return dict(file=file, name=name, title=title, tables=tables, pre=pre, post=post)

PSTART = "DATE '2025-07-01'"   # monthly partitions: 36 months from here

# ------------------------------------------------------------------ 02 MASTER (Member A)
master = M("02_master.sql", "master", "Master data (common)", [
 T("ui_language", "R", """
code v10 uq
display_name v100
is_default bool d=false
is_active bool d=true
sort_order integer d=0""", post="CREATE UNIQUE INDEX uq_ui_language_default ON ui_language (is_default) WHERE is_default;", purpose="Supported UI languages"),
 T("enum_type", "R", """
code v60 uq
description v200""", purpose="Catalogue of enumerations"),
 T("enum_value", "R", """
enum_type_id fk:enum_type cas
code v60
is_active bool d=true
sort_order integer d=0""", ["CONSTRAINT uq_enum_value_code UNIQUE (enum_type_id, code)"], purpose="Every fixed-value code"),
 T("master_label", "R", """
master_table_code v40
master_id bigint
ui_language_id fk:ui_language
label v300""", ["CONSTRAINT uq_master_label UNIQUE (master_table_code, master_id, ui_language_id)"],
   purpose="Per-language names (polymorphic ref, deviation D3, validated by fn_check_master_labels)"),
 T("ui_label_key", "R", """
label_key v150 uq
context_note v200 null -- optional hint for translators""", purpose="UI string keys, never shown"),
 T("ui_label_translation", "R", """
ui_label_key_id fk:ui_label_key cas
ui_language_id fk:ui_language
translated_text v1000""", ["CONSTRAINT uq_ui_label_translation UNIQUE (ui_label_key_id, ui_language_id)"], purpose="One row per key per language; missing row falls back to default language"),
 T("currency", "R", """
code c3 uq
minor_units smallint
is_active bool d=true""", ["CONSTRAINT ck_currency_minor CHECK (minor_units BETWEEN 0 AND 4)"], purpose="ISO 4217"),
 T("country", "R", """
iso2_code c2 uq
iso3_code c3 uq
display_name v150
dial_code v6
default_currency_id fk:currency null snull -- not every territory has one""", purpose="Countries"),
 T("state_region", "R", """
country_id fk:country
code v10
display_name v150""", ["CONSTRAINT uq_state_region_code UNIQUE (country_id, code)"], purpose="States / regions"),
 T("city", "R", """
state_region_id fk:state_region
display_name v150
latitude numeric(9,6) null -- optional geo service
longitude numeric(9,6) null -- optional geo service
coordinate_source_enum_value_id ev:coordinate_source null -- only set when coordinates set
place_reference v100 null -- external map place id, optional""",
   ["CONSTRAINT ck_city_lat CHECK (latitude BETWEEN -90 AND 90)", "CONSTRAINT ck_city_lon CHECK (longitude BETWEEN -180 AND 180)",
    "CONSTRAINT ck_city_coord_src CHECK ((latitude IS NULL AND longitude IS NULL) = (coordinate_source_enum_value_id IS NULL))"],
   post="CREATE UNIQUE INDEX uq_city_place_reference ON city (place_reference) WHERE place_reference IS NOT NULL;\nCREATE UNIQUE INDEX uq_city_state_name ON city (state_region_id, lower(display_name));", purpose="Cities"),
 T("skill", "R", """
display_name v150
skill_category_enum_value_id ev:skill_category
canonical_skill_id fk:skill null -- NULL = canonical; set = alias of another skill
is_active bool d=true""", post="CREATE UNIQUE INDEX uq_skill_canonical_name ON skill (lower(display_name)) WHERE canonical_skill_id IS NULL;", purpose="Skills taxonomy"),
 T("qualification", "R", """
display_name v150
level_enum_value_id ev:qualification_level
is_active bool d=true""", purpose="Education qualifications"),
 T("industry", "R", """
display_name v150
parent_industry_id fk:industry null -- NULL = top level""", ["CONSTRAINT ck_industry_parent CHECK (id <> parent_industry_id)"], purpose="Industries (hierarchy)"),
 T("job_role", "R", """
display_name v150
industry_id fk:industry null -- generic roles are industry-neutral""", purpose="Job roles / designations"),
 T("spoken_language", "R", """
iso_code v10 uq
display_name v100""", purpose="Human languages"),
], post="""
-- Look up an enum code id: fn_enum_id('audit_action', 'login_success')
CREATE FUNCTION fn_enum_id(p_type text, p_code text) RETURNS bigint LANGUAGE sql STABLE AS $f$
  SELECT ev.id FROM enum_value ev JOIN enum_type et ON et.id = ev.enum_type_id WHERE et.code = p_type AND ev.code = p_code
$f$;
-- seed: default language first (exactly one default), then currencies, countries, regions, cities and a starter taxonomy
INSERT INTO ui_language (code, display_name, is_default, sort_order) VALUES
 ('en','English',true,1),('hi','हिन्दी',false,2),('te','తెలుగు',false,3),('ta','தமிழ்',false,4),('ar','العربية',false,5),('zh','中文',false,6);
INSERT INTO currency (code, minor_units) VALUES ('INR',2),('USD',2),('EUR',2),('GBP',2),('AED',2),('SGD',2),('JPY',0);
INSERT INTO country (iso2_code, iso3_code, display_name, dial_code, default_currency_id) VALUES
 ('IN','IND','India','+91',(SELECT id FROM currency WHERE code='INR')),('US','USA','United States','+1',(SELECT id FROM currency WHERE code='USD')),
 ('GB','GBR','United Kingdom','+44',(SELECT id FROM currency WHERE code='GBP')),('AE','ARE','United Arab Emirates','+971',(SELECT id FROM currency WHERE code='AED')),
 ('SG','SGP','Singapore','+65',(SELECT id FROM currency WHERE code='SGD'));
INSERT INTO state_region (country_id, code, display_name) SELECT c.id, v.code, v.name FROM country c JOIN (VALUES
 ('IN','AP','Andhra Pradesh'),('IN','TS','Telangana'),('IN','KA','Karnataka'),('IN','TN','Tamil Nadu'),('IN','MH','Maharashtra'),('IN','DL','Delhi'),('US','CA','California'),('GB','ENG','England'),('AE','DU','Dubai'),('SG','SG','Singapore')) v(iso,code,name) ON v.iso = c.iso2_code;
INSERT INTO city (state_region_id, display_name, latitude, longitude, coordinate_source_enum_value_id) SELECT s.id, v.name, v.lat, v.lon, fn_enum_id('coordinate_source','imported') FROM state_region s JOIN (VALUES
 ('AP','Tirupati',13.6288,79.4192),('AP','Visakhapatnam',17.6868,83.2185),('AP','Vijayawada',16.5062,80.6480),('TS','Hyderabad',17.3850,78.4867),('KA','Bengaluru',12.9716,77.5946),
 ('TN','Chennai',13.0827,80.2707),('MH','Mumbai',19.0760,72.8777),('MH','Pune',18.5204,73.8567),('DL','New Delhi',28.6139,77.2090),('CA','San Francisco',37.7749,-122.4194),
 ('ENG','London',51.5072,-0.1276),('DU','Dubai',25.2048,55.2708),('SG','Singapore',1.3521,103.8198)) v(code,name,lat,lon) ON v.code = s.code;
INSERT INTO industry (display_name) VALUES ('Information Technology'),('Banking and Finance'),('Healthcare'),('Manufacturing'),('Retail'),('Education'),('Logistics'),('Hospitality');
INSERT INTO job_role (display_name, industry_id) SELECT v.r, (SELECT id FROM industry WHERE display_name = v.i) FROM (VALUES
 ('Software Engineer','Information Technology'),('Cloud Engineer','Information Technology'),('Data Analyst','Information Technology'),('Accountant','Banking and Finance'),
 ('Staff Nurse','Healthcare'),('Machine Operator','Manufacturing'),('Store Associate','Retail'),('Teacher','Education'),('Delivery Executive','Logistics'),('Front Desk Executive','Hospitality')) v(r,i);
INSERT INTO skill (display_name, skill_category_enum_value_id) SELECT v.n, fn_enum_id('skill_category', v.c) FROM (VALUES
 ('Java','technical'),('Python','technical'),('SQL','technical'),('PostgreSQL','technical'),('React','technical'),('Node.js','technical'),('AWS','technical'),('Docker','tool'),('Kubernetes','tool'),
 ('Excel','tool'),('Communication','soft'),('Leadership','soft'),('Welding','trade'),('Accounting','domain'),('Nursing','domain'),('Customer Service','soft'),('Driving','trade'),('Machine Learning','technical')) v(n,c);
INSERT INTO skill (display_name, skill_category_enum_value_id, canonical_skill_id) SELECT 'Postgres', fn_enum_id('skill_category','technical'), id FROM skill WHERE display_name = 'PostgreSQL';
INSERT INTO qualification (display_name, level_enum_value_id) SELECT v.n, fn_enum_id('qualification_level', v.l) FROM (VALUES
 ('10th / SSC','school'),('Diploma','diploma'),('B.Tech','bachelor'),('B.Sc','bachelor'),('B.Com','bachelor'),('MBA','master'),('M.Tech','master'),('PhD','doctorate'),('ITI Certificate','certificate')) v(n,l);
INSERT INTO spoken_language (iso_code, display_name) VALUES ('en','English'),('hi','Hindi'),('te','Telugu'),('ta','Tamil'),('ar','Arabic'),('zh','Chinese'),('kn','Kannada'),('mr','Marathi');
INSERT INTO ui_label_key (label_key, context_note) VALUES ('nav.jobs','Main navigation'),('nav.profile','Main navigation'),('faq.q.reset_password','FAQ question'),('faq.a.reset_password','FAQ answer'),
 ('notif.job_alert','Job alert title'),('notif.application_update','Application status change title'),('notif.security','Security notice title');
INSERT INTO ui_label_translation (ui_label_key_id, ui_language_id, translated_text) SELECT k.id, (SELECT id FROM ui_language WHERE is_default), v.t FROM ui_label_key k JOIN (VALUES
 ('nav.jobs','Jobs'),('nav.profile','My profile'),('faq.q.reset_password','How do I reset my password?'),('faq.a.reset_password','Use the Forgot password link on the sign-in page.'),
 ('notif.job_alert','New jobs match your alert'),('notif.application_update','Your application status changed'),('notif.security','Security notice')) v(k,t) ON v.k = k.label_key;
INSERT INTO ui_label_translation (ui_label_key_id, ui_language_id, translated_text) SELECT k.id, (SELECT id FROM ui_language WHERE code='hi'), 'नौकरियाँ' FROM ui_label_key k WHERE k.label_key = 'nav.jobs';

-- Fallback rule (rule group 7): label in requested language, else default language.
CREATE FUNCTION fn_ui_text(p_key text, p_lang text) RETURNS text LANGUAGE sql STABLE AS $f$
  SELECT t.translated_text FROM ui_label_key k
  JOIN ui_label_translation t ON t.ui_label_key_id = k.id
  JOIN ui_language l ON l.id = t.ui_language_id
  WHERE k.label_key = p_key AND (l.code = p_lang OR l.is_default)
  ORDER BY (l.code = p_lang) DESC LIMIT 1
$f$;

-- Orphan check for the polymorphic master_label reference (deviation D3). Returns offending rows (expect 0).
CREATE FUNCTION fn_check_master_labels() RETURNS TABLE (master_table_code text, master_id bigint) LANGUAGE plpgsql STABLE AS $f$
DECLARE r record; n bigint;
BEGIN
  FOR r IN SELECT DISTINCT ml.master_table_code AS t FROM master_label ml LOOP
    IF to_regclass(r.t) IS NULL THEN RETURN QUERY SELECT r.t::text, 0::bigint; CONTINUE; END IF;
    RETURN QUERY EXECUTE format('SELECT ml.master_table_code::text, ml.master_id FROM master_label ml WHERE ml.master_table_code = %L AND NOT EXISTS (SELECT 1 FROM %I x WHERE x.id = ml.master_id)', r.t, r.t);
  END LOOP;
END $f$;
""")

# ------------------------------------------------------------------ 03 ADMINISTRATION (Member A)
admin = M("03_admin.sql", "admin", "Administration (Member A)", [
 T("app_user", "S", """
email v254 uq
account_id fk:account null -- NULL for candidates and guests (no commercial account)
user_type_enum_value_id ev:user_type
display_name v150
preferred_language_id fk:ui_language
status_enum_value_id ev:user_status
email_verified_at ts null
last_login_at ts null""", ["CONSTRAINT ck_app_user_email_lower CHECK (email = lower(email))"],
   post="CREATE INDEX idx_app_user_active ON app_user (id) WHERE deleted_at IS NULL;", purpose="Identity for every actor"),
 T("credential", "R", """
app_user_id fk:app_user cas
credential_type_enum_value_id ev:credential_type
secret_hash v255
must_change bool d=false
failed_attempts smallint d=0
expires_on date null""", ["CONSTRAINT uq_credential_user_type UNIQUE (app_user_id, credential_type_enum_value_id)"], purpose="Password / MFA secrets (Argon2id hash only)"),
 T("role", "R", """
code v60 uq
description v200
is_system bool d=true""", purpose="Roles"),
 T("permission", "R", """
code v100 uq
description v200""", purpose="Atomic permissions"),
 T("role_permission", "R", """
role_id fk:role cas
permission_id fk:permission cas""", ["CONSTRAINT uq_role_permission UNIQUE (role_id, permission_id)"], purpose="Role to permission"),
 T("user_role", "S", """
app_user_id fk:app_user cas
role_id fk:role
scope_organisation_id fk:organisation null -- NULL = global role
valid_from date
valid_to date null""",
   ["CONSTRAINT ck_user_role_dates CHECK (valid_to IS NULL OR valid_to >= valid_from)",
    "valid_during daterange GENERATED ALWAYS AS (daterange(valid_from, valid_to, '[]')) STORED",
    "CONSTRAINT ex_user_role_validity EXCLUDE USING gist (app_user_id WITH =, role_id WITH =, (COALESCE(scope_organisation_id, 0)) WITH =, valid_during WITH &&) WHERE (deleted_at IS NULL)"],
   purpose="User to role, effective dated and scoped"),
 T("consent_record", "A", """
app_user_id fk:app_user
consent_type_enum_value_id ev:consent_type
policy_version v20
is_granted bool
recorded_at ts d=now()
source_ip inet null -- NULL when not captured""", purpose="Consents given or withdrawn"),
 T("block_entry", "S", """
blocker_app_user_id fk:app_user
blocked_app_user_id fk:app_user null -- exactly one of user / organisation is set
blocked_organisation_id fk:organisation null -- exactly one of user / organisation is set
unblocked_at ts null -- NULL = block active""",
   ["CONSTRAINT ck_block_entry_target CHECK ((blocked_app_user_id IS NOT NULL) <> (blocked_organisation_id IS NOT NULL))"],
   post="""CREATE UNIQUE INDEX uq_block_entry_active_user ON block_entry (blocker_app_user_id, blocked_app_user_id) WHERE unblocked_at IS NULL AND deleted_at IS NULL AND blocked_app_user_id IS NOT NULL;
CREATE UNIQUE INDEX uq_block_entry_active_org ON block_entry (blocker_app_user_id, blocked_organisation_id) WHERE unblocked_at IS NULL AND deleted_at IS NULL AND blocked_organisation_id IS NOT NULL;""",
   purpose="Blocking of users or companies"),
 T("audit_event", "A", """
actor_app_user_id fk:app_user null -- NULL for system actor
action_enum_value_id ev:audit_action
entity_table_code v60
entity_id bigint null -- NULL for non-entity actions e.g. failed login (polymorphic ref, deviation D3)
occurred_at ts d=now()
details jsonb null -- masked values only
prev_hash v64 null -- NULL for first event; hash chain for tamper evidence""",
   part=("range", "occurred_at", "month", PSTART, 36),
   post="CREATE INDEX idx_audit_event_entity ON audit_event (entity_table_code, entity_id, occurred_at DESC);", purpose="Append-only audit trail, monthly partitions"),
 T("system_error_log", "A", """
error_code v60
message v1000
context jsonb null -- scrubbed of PII
occurred_at ts d=now()""", purpose="Application error log"),
], post="""
-- Hash chain for tamper evidence (live inserts; seeded bulk loads bypass triggers by design, see docs/decisions.md).
CREATE FUNCTION fn_audit_chain() RETURNS trigger LANGUAGE plpgsql AS $f$
DECLARE prev record;
BEGIN
  PERFORM pg_advisory_xact_lock(724001);          -- serialise chain writers (short critical section)
  SELECT id, action_enum_value_id, entity_table_code, entity_id, prev_hash INTO prev FROM audit_event ORDER BY id DESC LIMIT 1;
  IF FOUND THEN
    NEW.prev_hash := encode(sha256(convert_to(concat_ws('|', prev.id, prev.action_enum_value_id, prev.entity_table_code, prev.entity_id, prev.prev_hash), 'utf8')), 'hex');
  END IF;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_audit_event_chain BEFORE INSERT ON audit_event FOR EACH ROW EXECUTE FUNCTION fn_audit_chain();

-- One helper for all modules: write an audit row (never raises).
CREATE FUNCTION fn_audit(p_action text, p_table text, p_entity bigint, p_details jsonb DEFAULT NULL, p_actor bigint DEFAULT NULL) RETURNS void LANGUAGE plpgsql AS $f$
BEGIN
  INSERT INTO audit_event (actor_app_user_id, action_enum_value_id, entity_table_code, entity_id, details)
  VALUES (COALESCE(p_actor, NULLIF(current_setting('app.user_id', true), '')::bigint), fn_enum_id('audit_action', p_action), p_table, p_entity, p_details);
END $f$;

-- Row trigger for sensitive tables: TG_ARGV = (insert_action, update_action, delete_action). Details hold the operation only (no values).
CREATE FUNCTION fn_audit_row() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = public AS $f$
DECLARE a text; id_ bigint;
BEGIN
  IF TG_OP = 'INSERT' THEN a := TG_ARGV[0]; id_ := NEW.id;
  ELSIF TG_OP = 'UPDATE' THEN a := TG_ARGV[1]; id_ := NEW.id;
  ELSE a := TG_ARGV[2]; id_ := OLD.id; END IF;
  PERFORM fn_audit(a, TG_TABLE_NAME, id_, jsonb_build_object('op', TG_OP));
  RETURN COALESCE(NEW, OLD);
END $f$;
CREATE TRIGGER trg_user_role_audit AFTER INSERT OR UPDATE OR DELETE ON user_role FOR EACH ROW EXECUTE FUNCTION fn_audit_row('role_granted','role_revoked','record_deleted');
CREATE TRIGGER trg_block_entry_audit AFTER INSERT OR UPDATE OR DELETE ON block_entry FOR EACH ROW EXECUTE FUNCTION fn_audit_row('block_created','block_removed','record_deleted');
CREATE TRIGGER trg_credential_audit AFTER INSERT OR UPDATE OR DELETE ON credential FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');
CREATE TRIGGER trg_app_user_audit AFTER INSERT OR UPDATE OR DELETE ON app_user FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');

-- Permission check used inside policies and procedures.
CREATE FUNCTION fn_has_permission(p_code text) RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public AS $f$
  SELECT EXISTS (SELECT 1 FROM user_role ur JOIN role_permission rp ON rp.role_id = ur.role_id JOIN permission p ON p.id = rp.permission_id
                 WHERE ur.app_user_id = fn_current_user_id() AND ur.deleted_at IS NULL AND p.code = p_code
                   AND current_date BETWEEN ur.valid_from AND COALESCE(ur.valid_to, 'infinity'))
$f$;

-- seed: service user (id 1, needed by DEFAULT created_by), roles, permissions
INSERT INTO app_user (email, user_type_enum_value_id, display_name, preferred_language_id, status_enum_value_id, created_by, updated_by)
VALUES ('system@talentra.invalid', fn_enum_id('user_type','system'), 'Service user', (SELECT id FROM ui_language WHERE is_default), fn_enum_id('user_status','active'), 1, 1);
INSERT INTO role (code, description) VALUES ('super_admin','Platform owner'),('admin','Platform administrator'),('account_admin','Administers one commercial account'),('guest','Unauthenticated visitor'),
 ('candidate','Job seeker'),('employer','Employer user'),('recruiter','Recruiter mapped to an organisation'),('consultant','Freelance recruiter'),('tpo','Placement officer (campus organisation)');
INSERT INTO permission (code, description) VALUES ('job_requirement.read','Read job requirements'),('job_requirement.publish','Publish job requirements'),('candidate.search','Search visible candidates'),
 ('candidate.download','Download candidate profiles'),('sourcing.respond','Accept or decline sourcing requests'),('sourcing.request','Create sourcing requests'),('wallet.recharge','Recharge wallet'),
 ('audit.read','Read audit trail'),('user.manage','Manage users and roles'),('licence.manage','Manage licences and sessions');
INSERT INTO role_permission (role_id, permission_id) SELECT r.id, p.id FROM role r JOIN permission p ON
 (r.code IN ('super_admin','admin')) OR (r.code = 'employer' AND p.code IN ('job_requirement.read','job_requirement.publish','candidate.search','candidate.download','sourcing.respond','wallet.recharge'))
 OR (r.code = 'recruiter' AND p.code IN ('job_requirement.read','candidate.search','candidate.download','sourcing.request'))
 OR (r.code = 'consultant' AND p.code IN ('job_requirement.read','candidate.search','sourcing.request'))
 OR (r.code = 'account_admin' AND p.code IN ('user.manage','licence.manage','wallet.recharge'))
 OR (r.code = 'candidate' AND p.code IN ('job_requirement.read'));
""")

# ------------------------------------------------------------------ 05 ORGANISATION (Member B) - listed before 04 in build order? no: file order is by number
profile = M("04_profile.sql", "profile", "Profile (common, Member B writes)", [
 T("candidate_profile", "S", """
app_user_id fk:app_user uq
full_name v150
preferred_name v150 null -- optional
date_of_birth date null -- optional, consent based
gender_enum_value_id ev:gender null -- optional, self declared
headline v200 null -- optional
summary v2000 null -- optional free text
current_city_id fk:city null -- not yet provided at sign up
total_experience_months smallint null -- NULL = unknown, 0 = fresher
notice_period_days smallint null -- NULL = unknown
expected_salary_min m null -- NULL = not disclosed (never 0)
expected_salary_max m null -- NULL = not disclosed
expected_salary_currency_id fk:currency null -- NULL only when no salary is stored
salary_disclosure_enum_value_id ev:salary_disclosure
profile_completion_pct pct d=0
visibility_enum_value_id ev:profile_visibility
last_active_at ts null -- NULL until first activity
dedupe_key v64 null -- hash of normalised name+DOB+phone; non-unique, duplicate detection
legacy_source_enum_value_id ev:legacy_source null -- NULL for natively created profiles
legacy_source_ref v64 null -- NULL for natively created profiles
anonymised_at ts null -- set when erased on request or inactivity""",
   ["CONSTRAINT ck_candidate_profile_dob CHECK (date_of_birth <= current_date)",
    "CONSTRAINT ck_candidate_profile_exp CHECK (total_experience_months >= 0)",
    "CONSTRAINT ck_candidate_profile_notice CHECK (notice_period_days >= 0)",
    "CONSTRAINT ck_candidate_profile_salary CHECK (expected_salary_min > 0 AND (expected_salary_max IS NULL OR expected_salary_max >= expected_salary_min) OR expected_salary_min IS NULL)",
    "CONSTRAINT ck_candidate_profile_salary_ccy CHECK ((expected_salary_min IS NULL AND expected_salary_max IS NULL) OR expected_salary_currency_id IS NOT NULL)",
    "CONSTRAINT ck_candidate_profile_pct CHECK (profile_completion_pct BETWEEN 0 AND 100)",
    "CONSTRAINT ck_candidate_profile_legacy CHECK ((legacy_source_enum_value_id IS NULL) = (legacy_source_ref IS NULL))"],
   post="""CREATE INDEX idx_candidate_profile_city_active ON candidate_profile (current_city_id, last_active_at DESC) WHERE deleted_at IS NULL;
CREATE INDEX idx_candidate_profile_dedupe_key ON candidate_profile (dedupe_key) WHERE dedupe_key IS NOT NULL;
CREATE UNIQUE INDEX uq_candidate_profile_legacy ON candidate_profile (legacy_source_enum_value_id, legacy_source_ref) WHERE legacy_source_ref IS NOT NULL;""",
   purpose="Candidate core record (10M target)"),
 T("candidate_phone", "S", """
candidate_profile_id fk:candidate_profile cas
country_id fk:country
e164_number bytea
e164_hmac bytea
is_primary bool d=false
verified_at ts null -- NULL = not verified""",
   post="""CREATE UNIQUE INDEX uq_candidate_phone_primary ON candidate_phone (candidate_profile_id) WHERE is_primary AND deleted_at IS NULL;
CREATE INDEX idx_candidate_phone_hmac ON candidate_phone (e164_hmac);
-- Validate plaintext E.164 before encrypting (the stored value is ciphertext, so the regex runs on input).
CREATE FUNCTION sp_add_phone(p_profile bigint, p_country bigint, p_e164 text, p_primary boolean DEFAULT false) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE v bigint;
BEGIN
  IF p_e164 !~ '^\\+[1-9][0-9]{6,14}$' THEN RAISE EXCEPTION 'invalid E.164 number' USING ERRCODE = 'check_violation'; END IF;
  INSERT INTO candidate_phone (candidate_profile_id, country_id, e164_number, e164_hmac, is_primary)
  VALUES (p_profile, p_country, fn_encrypt_text(p_e164), fn_blind_index(p_e164), p_primary) RETURNING id INTO v;
  RETURN v;
END $f$;""", purpose="Phone numbers: ciphertext + HMAC blind index (deviation D10)"),
 T("candidate_address", "S", """
candidate_profile_id fk:candidate_profile cas
address_type_enum_value_id ev:address_type
address_line v200
city_id fk:city
postal_code v12 null -- not used in every country""", purpose="Postal addresses"),
 T("candidate_education", "S", """
candidate_profile_id fk:candidate_profile cas
qualification_id fk:qualification
institution_name v200
field_of_study v150 null -- not always applicable
started_on date
ended_on date null -- NULL = ongoing
grade_value numeric(5,2) null -- NULL = not stated (normalised 0..100)""",
   ["CONSTRAINT ck_candidate_education_dates CHECK (ended_on IS NULL OR ended_on >= started_on)", "CONSTRAINT ck_candidate_education_grade CHECK (grade_value BETWEEN 0 AND 100)"], purpose="Education history"),
 T("candidate_work_experience", "S", """
candidate_profile_id fk:candidate_profile cas
organisation_name v200
job_role_id fk:job_role null -- NULL when title is not in master list
job_title_text v150
employment_type_enum_value_id ev:employment_type
started_on date
ended_on date null -- NULL = current employer
description v2000 null -- optional""", ["CONSTRAINT ck_candidate_work_experience_dates CHECK (ended_on IS NULL OR ended_on >= started_on)"], purpose="Employment history"),
 T("candidate_skill", "S", """
candidate_profile_id fk:candidate_profile cas
skill_id fk:skill
proficiency_enum_value_id ev:skill_proficiency null -- NULL = not self-assessed
years_experience numeric(4,1) null -- NULL = unknown
last_used_on date null -- optional (Naukri IT-skills parity)""",
   ["CONSTRAINT uq_candidate_skill UNIQUE (candidate_profile_id, skill_id)", "CONSTRAINT ck_candidate_skill_years CHECK (years_experience BETWEEN 0 AND 60)"],
   post="CREATE INDEX idx_candidate_skill_skill ON candidate_skill (skill_id, candidate_profile_id) WHERE deleted_at IS NULL;", purpose="Skills claimed"),
 T("candidate_language", "S", """
candidate_profile_id fk:candidate_profile cas
spoken_language_id fk:spoken_language
proficiency_enum_value_id ev:language_proficiency null -- NULL = not stated
can_read bool d=false
can_write bool d=false
can_speak bool d=false""", ["CONSTRAINT uq_candidate_language UNIQUE (candidate_profile_id, spoken_language_id)"], purpose="Spoken languages"),
 T("candidate_project", "S", """
candidate_profile_id fk:candidate_profile cas
project_kind_enum_value_id ev:project_kind
gig_assignment_id fk:gig_assignment null snull -- only for gig projects
title v200
role_title v150 null -- optional
started_on date
ended_on date null -- NULL = ongoing
outcome v1000 null -- optional""", ["CONSTRAINT ck_candidate_project_dates CHECK (ended_on IS NULL OR ended_on >= started_on)"],
   post="""CREATE FUNCTION fn_chk_project_kind() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF (NEW.gig_assignment_id IS NOT NULL) <> (NEW.project_kind_enum_value_id = fn_enum_id('project_kind','gig')) THEN
    RAISE EXCEPTION 'candidate_project: gig_assignment_id must be set if and only if kind = gig' USING ERRCODE = 'check_violation';
  END IF; RETURN NEW;
END $f$;
CREATE TRIGGER trg_candidate_project_kind BEFORE INSERT OR UPDATE ON candidate_project FOR EACH ROW EXECUTE FUNCTION fn_chk_project_kind();""",
   purpose="Candidate and gig projects"),
 T("candidate_identity_verification", "R", """
candidate_profile_id fk:candidate_profile
provider_enum_value_id ev:identity_provider
outcome_enum_value_id ev:identity_outcome
verification_token v200
verified_at ts null -- NULL when outcome is failed or pending""",
   ["CONSTRAINT uq_candidate_identity_verification UNIQUE (candidate_profile_id, provider_enum_value_id)"], purpose="Outcome of national identity check; raw ID number never stored"),
 T("resume_template", "R", """
code v60 uq
display_name v100
layout_definition jsonb
is_active bool d=true""", purpose="Resume layouts"),
 T("resume_version", "S", """
candidate_profile_id fk:candidate_profile cas
resume_template_id fk:resume_template null -- NULL for uploaded files
version_no integer
content_language_id fk:spoken_language null -- NULL when language unknown
body_text text null -- unbounded (justified: resume body); NULL for file-only
file_storage_key v300 null -- object store key; NULL for built resumes
is_primary bool d=false""",
   ["CONSTRAINT uq_resume_version UNIQUE (candidate_profile_id, version_no)", "CONSTRAINT ck_resume_version_content CHECK (body_text IS NOT NULL OR file_storage_key IS NOT NULL)"],
   post="CREATE UNIQUE INDEX uq_resume_version_primary ON resume_version (candidate_profile_id) WHERE is_primary AND deleted_at IS NULL;", purpose="Resume versions"),
 T("assessment", "R", """
title v200
skill_id fk:skill null -- generic assessments have no skill
max_score numeric(6,2)""", ["CONSTRAINT ck_assessment_max CHECK (max_score > 0)"], purpose="Assessments available"),
 T("candidate_assessment", "S", """
candidate_profile_id fk:candidate_profile cas
assessment_id fk:assessment
taken_at ts
score numeric(6,2)
is_self_assessed bool d=false""", ["CONSTRAINT ck_candidate_assessment_score CHECK (score >= 0)"],
   post="""CREATE FUNCTION fn_chk_assessment_score() RETURNS trigger LANGUAGE plpgsql AS $f$
BEGIN
  IF NEW.score > (SELECT max_score FROM assessment WHERE id = NEW.assessment_id) THEN
    RAISE EXCEPTION 'score exceeds assessment max_score' USING ERRCODE = 'check_violation'; END IF;
  RETURN NEW;
END $f$;
CREATE TRIGGER trg_candidate_assessment_score BEFORE INSERT OR UPDATE ON candidate_assessment FOR EACH ROW EXECUTE FUNCTION fn_chk_assessment_score();""", purpose="Assessment results"),
 T("course", "R", """
title v200
provider_name v150
skill_id fk:skill null -- optional
duration_hours smallint null -- unknown for some""", ["CONSTRAINT ck_course_duration CHECK (duration_hours > 0)"], purpose="Courses"),
 T("course_enrolment", "S", """
candidate_profile_id fk:candidate_profile cas
course_id fk:course
status_enum_value_id ev:course_status
enrolled_on date
completed_on date null -- NULL until completed""", ["CONSTRAINT ck_course_enrolment_dates CHECK (completed_on IS NULL OR completed_on >= enrolled_on)"], purpose="Course enrolments"),
 T("profile_view_event", "A", """
candidate_profile_id fk:candidate_profile
viewer_app_user_id fk:app_user
viewer_organisation_id fk:organisation null -- NULL for platform staff
source_enum_value_id ev:view_source
viewed_at ts d=now()""", part=("range", "viewed_at", "month", PSTART, 36),
   post="CREATE INDEX idx_profile_view_event_candidate_time ON profile_view_event (candidate_profile_id, viewed_at DESC);", purpose="Who viewed which profile, monthly partitions"),
 T("shortlist_bookmark", "S", """
owner_app_user_id fk:app_user
candidate_profile_id fk:candidate_profile
kind_enum_value_id ev:bookmark_kind
job_requirement_id fk:job_requirement null -- bookmarks need not belong to a job
removed_at ts null -- NULL = still active""", purpose="Shortlist and bookmark history"),
 T("candidate_activity_log", "A", """
candidate_profile_id fk:candidate_profile
activity_type_enum_value_id ev:activity_type
device_id fk:device null -- NULL for server-side events
occurred_at ts d=now()
details jsonb null -- event specific; NULL when none""", part=("range", "occurred_at", "month", PSTART, 36),
   post="CREATE INDEX idx_candidate_activity_log_time ON candidate_activity_log (candidate_profile_id, occurred_at DESC);", purpose="Login, profile update, resume download events"),
 T("candidate_certification", "S", """
candidate_profile_id fk:candidate_profile cas
title v200
issuer_name v200 null -- NULL = not stated
issued_on date null -- NULL = unknown
expires_on date null -- NULL = does not expire""", ["CONSTRAINT ck_candidate_certification_dates CHECK (expires_on IS NULL OR issued_on IS NULL OR expires_on >= issued_on)"], purpose="Certifications and licences"),
 T("candidate_preferred_location", "S", """
candidate_profile_id fk:candidate_profile cas
city_id fk:city
priority_no smallint""", ["CONSTRAINT uq_candidate_preferred_location UNIQUE (candidate_profile_id, city_id)", "CONSTRAINT ck_candidate_preferred_priority CHECK (priority_no > 0)"], purpose="Preferred work locations"),
])

# ------------------------------------------------------------------ 05 ORGANISATION AND ACCOUNT (Member B)
org = M("05_org.sql", "org", "Organisation and account (Member B)", [
 T("account", "S", """
display_name v200
status_enum_value_id ev:account_status
billing_email v254
base_currency_id fk:currency""", ["CONSTRAINT ck_account_email_lower CHECK (billing_email = lower(billing_email))"], purpose="Commercial account (tenant)"),
 T("organisation", "S", """
account_id fk:account
parent_organisation_id fk:organisation null -- NULL = root of the hierarchy
legal_name v250
trade_name v250 null -- NULL if same as legal name
org_type_enum_value_id ev:org_type
industry_id fk:industry null -- optional
verification_status_enum_value_id ev:verification_status
size_band_enum_value_id ev:size_band null -- NULL = unknown""", ["CONSTRAINT ck_organisation_parent CHECK (id <> parent_organisation_id)"], purpose="Employer / client organisation with hierarchy"),
 T("organisation_location", "S", """
organisation_id fk:organisation cas
city_id fk:city
address_line v200
is_head_office bool d=false
latitude numeric(9,6) null -- optional geo
longitude numeric(9,6) null -- optional geo""", ["CONSTRAINT ck_org_location_lat CHECK (latitude BETWEEN -90 AND 90)", "CONSTRAINT ck_org_location_lon CHECK (longitude BETWEEN -180 AND 180)"],
   post="CREATE UNIQUE INDEX uq_organisation_location_head ON organisation_location (organisation_id) WHERE is_head_office AND deleted_at IS NULL;", purpose="Offices"),
 T("organisation_identifier", "S", """
organisation_id fk:organisation cas
country_id fk:country
identifier_type_enum_value_id ev:identifier_type
identifier_value bytea
identifier_hmac bytea
verification_status_enum_value_id ev:verification_status
verified_at ts null -- NULL until verified""",
   post="""CREATE UNIQUE INDEX uq_organisation_identifier_hmac ON organisation_identifier (country_id, identifier_type_enum_value_id, identifier_hmac) WHERE deleted_at IS NULL;
-- Format validation (stated rule): GSTIN 15 chars, PAN 10 chars, EIN 9 digits; validated on plaintext before encryption.
CREATE FUNCTION sp_add_org_identifier(p_org bigint, p_country bigint, p_type text, p_value text) RETURNS bigint LANGUAGE plpgsql AS $f$
DECLARE v bigint; ok boolean;
BEGIN
  ok := CASE p_type WHEN 'gstin' THEN p_value ~ '^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$'
                    WHEN 'pan' THEN p_value ~ '^[A-Z]{5}[0-9]{4}[A-Z]$'
                    WHEN 'ein' THEN p_value ~ '^[0-9]{9}$'
                    ELSE length(p_value) BETWEEN 4 AND 64 END;
  IF NOT ok THEN RAISE EXCEPTION 'invalid % format', p_type USING ERRCODE = 'check_violation'; END IF;
  INSERT INTO organisation_identifier (organisation_id, country_id, identifier_type_enum_value_id, identifier_value, identifier_hmac, verification_status_enum_value_id)
  VALUES (p_org, p_country, fn_enum_id('identifier_type', p_type), fn_encrypt_text(p_value), fn_blind_index(p_country || ':' || p_type || ':' || p_value), fn_enum_id('verification_status','pending')) RETURNING id INTO v;
  RETURN v;
END $f$;
CREATE TRIGGER trg_organisation_identifier_audit AFTER INSERT OR UPDATE OR DELETE ON organisation_identifier FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');""",
   purpose="Tax and registration identifiers: ciphertext + HMAC"),
 T("organisation_recruiter_map", "S", """
organisation_id fk:organisation
recruiter_app_user_id fk:app_user
valid_from date
valid_to date null -- NULL = current mapping""",
   ["CONSTRAINT ck_org_recruiter_dates CHECK (valid_to IS NULL OR valid_to >= valid_from)",
    "valid_during daterange GENERATED ALWAYS AS (daterange(valid_from, valid_to, '[]')) STORED",
    "CONSTRAINT ex_org_recruiter_validity EXCLUDE USING gist (organisation_id WITH =, recruiter_app_user_id WITH =, valid_during WITH &&) WHERE (deleted_at IS NULL)"],
   post="""CREATE INDEX idx_organisation_recruiter_map_recruiter_app_user_id_valid ON organisation_recruiter_map (recruiter_app_user_id, valid_to) INCLUDE (organisation_id, valid_from);
CREATE TRIGGER trg_org_recruiter_map_audit AFTER INSERT OR UPDATE OR DELETE ON organisation_recruiter_map FOR EACH ROW EXECUTE FUNCTION fn_audit_row('record_created','record_updated','record_deleted');""",
   purpose="Recruiter to organisation, effective dated; drives recruiter RLS", noidx=("recruiter_app_user_id",)),
 T("account_admin", "S", """
account_id fk:account cas
app_user_id fk:app_user
is_primary bool d=false""", ["CONSTRAINT uq_account_admin UNIQUE (account_id, app_user_id)"],
   post="CREATE UNIQUE INDEX uq_account_admin_primary ON account_admin (account_id) WHERE is_primary AND deleted_at IS NULL;", purpose="Account administrators"),
 T("account_status_history", "A", """
account_id fk:account
status_enum_value_id ev:account_status
changed_at ts d=now()""", purpose="Account status changes"),
])

M1 = [master, admin, profile, org]
