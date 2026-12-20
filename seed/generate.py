#!/usr/bin/env python3
"""Talentra seed generator (Member D). Python 3 + numpy + psycopg (COPY).

  python3 seed/generate.py --scale 1.0      # 1M candidates, 100K jobs, 5M applications (laptop scale)
  python3 seed/generate.py --scale 0.002    # quick smoke test (2K candidates, 200 jobs, 10K applications)

Load rules (see docs/seed_rules.md):
  * run on a freshly built, empty database (ddl/00_build_all.sql); ids are assigned by the identity sequences in COPY order,
    so every foreign key value is computed as base_id + position. The script aborts if a sequence is not aligned.
  * session_replication_role = replica (superuser) skips FK/trigger work during COPY; tests/50_seed_validation.sql re-checks every FK (orphans).
  * secondary indexes are dropped before and recreated after (seed/pre_load.sql, seed/post_load.sql).
  * after the bulk load, "attempt" scenarios run with triggers ON: overlapping gig/subscription inserts and device-limit logins. Rejections are counted
    into seed/seed_attempts.json (they MUST be rejected by the database).
Distributions: skills Zipf(s=1.1), 3..12 per candidate; applications per job log-normal (median 20, tail to 5000); ~5 per candidate;
  funnel 100/35/15/5/3 + 40% rejected; 60% disclose salary; 3% duplicate candidates; 15% NULL optionals; multilingual names (6 scripts).
"""
import argparse, datetime as dt, hashlib, json, math, os, secrets, sys, time
import numpy as np
import psycopg

NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
p = argparse.ArgumentParser()
p.add_argument("--scale", type=float, default=1.0)
p.add_argument("--dsn", default=os.environ.get("TALENTRA_DSN", "dbname=talentra"))
p.add_argument("--seed", type=int, default=42)
p.add_argument("--no-index-drop", action="store_true")
A = p.parse_args()
rng = np.random.default_rng(A.seed)
S = A.scale


def n(base, lo=10):
    return max(lo, int(base * S))


N_CAND, N_JOB, N_APP = n(1_000_000, 500), n(100_000, 50), n(5_000_000, 2000)
N_ACC, N_ORG = n(3000, 10), n(5000, 15)
N_ADMIN, N_RECR, N_CONS = 20, n(10000, 20), n(2000, 5)
N_SKILL = 300

conn = psycopg.connect(A.dsn, autocommit=False)
cur = conn.cursor()
T0 = time.time()


def log(m): print(f"[{time.time()-T0:7.1f}s] {m}", flush=True)


# ---------- reference lookups ----------
cur.execute("SELECT et.code, ev.code, ev.id FROM enum_value ev JOIN enum_type et ON et.id = ev.enum_type_id")
ENUM = {(a, b): i for a, b, i in cur.fetchall()}
def E(t, c): return ENUM[(t, c)]
CUR = dict(cur.execute("SELECT code, id FROM currency").fetchall()); INR = CUR["INR"]
CITIES = [r[0] for r in cur.execute("SELECT id FROM city ORDER BY id").fetchall()]
COUNTRY_IN = cur.execute("SELECT id FROM country WHERE iso2_code='IN'").fetchone()[0]
LANG_UI = cur.execute("SELECT id FROM ui_language WHERE is_default").fetchone()[0]
SPOKEN = [r[0] for r in cur.execute("SELECT id FROM spoken_language ORDER BY id").fetchall()]
QUALS = [r[0] for r in cur.execute("SELECT id FROM qualification ORDER BY id").fetchall()]
ROLES = [r[0] for r in cur.execute("SELECT id FROM job_role ORDER BY id").fetchall()]
INDS = [r[0] for r in cur.execute("SELECT id FROM industry ORDER BY id").fetchall()]
ROLE_CODE = dict(cur.execute("SELECT code, id FROM role").fetchall())
cur.execute("SET app.enc_key = 'seed-enc-key'; SET app.hmac_key = 'seed-hmac-key'")  # laptop fallback keys (KMS in production)
cur.execute("SET session_replication_role = replica")


def base_id(table):
    mx = cur.execute(f"SELECT coalesce(max(id),0) FROM {table}").fetchone()[0]
    seq = cur.execute("SELECT pg_get_serial_sequence(%s,'id')", (table,)).fetchone()[0]
    lv, called = cur.execute(f"SELECT last_value, is_called FROM {seq}").fetchone()
    exp = lv if called else 0
    if exp != mx:
        sys.exit(f"sequence for {table} is not aligned (max id {mx}, sequence {exp}): rebuild the database before seeding")
    return mx


def load(table, cols, rows, n_expected=None):
    t = time.time(); k = 0
    with cur.copy(f"COPY {table} ({', '.join(cols)}) FROM STDIN") as cp:
        for r in rows:
            cp.write_row(r); k += 1
    conn.commit()
    cur.execute("SET session_replication_role = replica")  # commit resets nothing, but keep explicit
    log(f"{table:34s} {k:>10,} rows  ({time.time()-t:5.1f}s)")
    return k


def ts(days_ago_max=365, days_ago_min=0):
    return NOW - dt.timedelta(days=float(rng.uniform(days_ago_min, days_ago_max)), seconds=float(rng.integers(0, 86400)))


# ---------- drop secondary indexes for the bulk load ----------
if not A.no_index_drop:
    cur.execute(open(os.path.join(os.path.dirname(__file__), "pre_load.sql")).read()); conn.commit()
    log("secondary indexes dropped (definitions saved in seed_index_defs)")

# ---------- master data growth: skills up to N_SKILL ----------
b = base_id("skill")
cats = [E("skill_category", c) for c in ("technical", "domain", "soft", "tool", "trade")]
load("skill", ["display_name", "skill_category_enum_value_id"], ((f"Skill {i:03d}", cats[i % 5]) for i in range(b + 1, N_SKILL + 1)))
SKILLS = [r[0] for r in cur.execute("SELECT id FROM skill WHERE canonical_skill_id IS NULL ORDER BY id").fetchall()]
cur.execute("SET session_replication_role = replica")
plans = [("free", 0, "monthly"), ("starter", 4999, "monthly"), ("pro", 14999, "monthly"), ("enterprise", 99999, "annual")]
load("plan", ["code", "display_name", "price", "currency_id", "billing_period_enum_value_id"], ((c, c.title(), pr, INR, E("billing_period", bp)) for c, pr, bp in plans))
ent = [(i + 1, E("entitlement", e), lim) for i, (e, lim) in enumerate([("job_posts", 5)] * 0)]
rows = []
for pid, lim in ((1, 1), (2, 10), (3, 50), (4, None)):
    for e in ("job_posts", "profile_downloads", "outreach_credits"):
        rows.append((pid, E("entitlement", e), None if lim is None else lim * (10 if e != "job_posts" else 1)))
load("plan_entitlement", ["plan_id", "entitlement_enum_value_id", "limit_value"], rows)

# ---------- accounts, organisations, users ----------
load("account", ["display_name", "status_enum_value_id", "billing_email", "base_currency_id"],
     ((f"Account {i}", E("account_status", "active"), f"billing{i}@acct.test", INR) for i in range(1, N_ACC + 1)))
org_account = [0] * (N_ORG + 1); org_parent = [None] * (N_ORG + 1)
for i in range(1, N_ORG + 1):
    if i <= N_ACC: org_account[i] = i
    else:
        par = int(rng.integers(1, N_ACC + 1)); org_parent[i] = par; org_account[i] = org_account[par]
ver = [E("verification_status", c) for c in ("verified", "verified", "verified", "pending")]
sizes = [E("size_band", c) for c in ("1_10", "11_50", "51_200", "201_1000", "1001_5000", "5000_plus")]
load("organisation", ["account_id", "parent_organisation_id", "legal_name", "trade_name", "org_type_enum_value_id", "industry_id", "verification_status_enum_value_id", "size_band_enum_value_id"],
     ((org_account[i], org_parent[i], f"Org {i} Pvt Ltd", f"Org {i}" if i % 3 else None, E("org_type", "employer" if i % 7 else "consultant_firm"),
       INDS[i % len(INDS)], ver[i % 4], sizes[i % 6] if i % 9 else None) for i in range(1, N_ORG + 1)))

UI_LANGS = [LANG_UI] * 8 + [r[0] for r in cur.execute("SELECT id FROM ui_language WHERE NOT is_default").fetchall()]
ADMIN_TYPES = ["super_admin", "account_admin", "tpo", "guest"]
U0 = base_id("app_user")                      # 1 (service user)
ADMIN0 = U0 + 1; EMP0 = ADMIN0 + N_ADMIN; REC0 = EMP0 + N_ORG; CON0 = REC0 + N_RECR; CAND0 = CON0 + N_CONS   # user id = X0 + index (1-based)
def uid_cand(i): return CAND0 + i - 1
active = E("user_status", "active")
def users():
    for i in range(1, N_ADMIN + 1): yield (f"admin{i}@talentra.test", None, E("user_type", ADMIN_TYPES[i - 1] if i <= 4 else "admin"), f"Admin {i}", LANG_UI, active, ts(300), ts(5))
    for i in range(1, N_ORG + 1): yield (f"employer{i}@org.test", org_account[i], E("user_type", "employer"), f"Employer {i}", LANG_UI, active, ts(300), ts(30))
    for i in range(1, N_RECR + 1): yield (f"recruiter{i}@org.test", org_account[(i - 1) % N_ORG + 1], E("user_type", "recruiter"), f"Recruiter {i}", LANG_UI, active, ts(300), ts(30))
    for i in range(1, N_CONS + 1): yield (f"consultant{i}@cons.test", None, E("user_type", "consultant"), f"Consultant {i}", LANG_UI, active, ts(300), ts(30))
    ct = E("user_type", "candidate")
    langs = UI_LANGS
    for i in range(1, N_CAND + 1): yield (f"cand{i}@mail.test", None, ct, f"Candidate {i}", langs[i % len(langs)], active, ts(300) if i % 10 else None, ts(60) if i % 4 else None)
load("app_user", ["email", "account_id", "user_type_enum_value_id", "display_name", "preferred_language_id", "status_enum_value_id", "email_verified_at", "last_login_at"], users())
h = "$argon2id$v=19$m=65536,t=3,p=4$"
def creds():
    pw = E("credential_type", "password")
    for u in range(U0 + 1, CAND0 + N_CAND): yield (u, pw, h + secrets.token_hex(12) + "$" + secrets.token_hex(16))
load("credential", ["app_user_id", "credential_type_enum_value_id", "secret_hash"], creds())
rid = lambda c: ROLE_CODE[c]
def uroles():
    for i in range(1, N_ADMIN + 1): yield (ADMIN0 + i - 1, rid(ADMIN_TYPES[i - 1] if i <= 4 else "admin"), None, dt.date(2025, 1, 1), None)
    for i in range(1, N_ORG + 1): yield (EMP0 + i - 1, rid("employer"), i, dt.date(2025, 1, 1), None)
    for i in range(1, N_CONS + 1): yield (CON0 + i - 1, rid("consultant"), None, dt.date(2025, 1, 1), None)
    # candidate role is implied by user_type (no 1M user_role rows / exclusion-index maintenance)
load("user_role", ["app_user_id", "role_id", "scope_organisation_id", "valid_from", "valid_to"], uroles())
rec_org = [(i - 1) % N_ORG + 1 for i in range(1, N_RECR + 1)]
def rmap():
    for i in range(1, N_RECR + 1):
        o = rec_org[i - 1]
        if i % 33 == 0:   # historic mapping to another org that ended, then current mapping (no overlap)
            yield (o, REC0 + i - 1, dt.date(2024, 1, 1), dt.date(2024, 12, 31)); yield (o % N_ORG + 1, REC0 + i - 1, dt.date(2025, 1, 1), None)
        else: yield (o, REC0 + i - 1, dt.date(2025, 1, 1), None)
load("organisation_recruiter_map", ["organisation_id", "recruiter_app_user_id", "valid_from", "valid_to"], rmap())
# note: recruiters i%33==0 have mapping to (o%N+1) as current; keep that in the org lookup used later
for i in range(1, N_RECR + 1):
    if i % 33 == 0: rec_org[i - 1] = rec_org[i - 1] % N_ORG + 1
load("organisation_location", ["organisation_id", "city_id", "address_line", "is_head_office"], ((i, CITIES[i % len(CITIES)], f"{i} Main Road", True) for i in range(1, N_ORG + 1)))
def org_ident():
    for i in range(1, N_ORG + 1):
        pan = "ABCDE%04dF" % (i % 10000) if i < 10000 else None
        v = f"{i:09d}"
        yield (i, COUNTRY_IN, E("identifier_type", "ein"), v, f"{COUNTRY_IN}:ein:{v}", E("verification_status", "verified"), ts(200))
cur.execute("CREATE UNLOGGED TABLE IF NOT EXISTS stg_org_ident (organisation_id bigint, country_id bigint, type_id bigint, v text, hk text, vs bigint, verified_at timestamptz)")
load("stg_org_ident", ["organisation_id", "country_id", "type_id", "v", "hk", "vs", "verified_at"], org_ident())
cur.execute("INSERT INTO organisation_identifier (organisation_id,country_id,identifier_type_enum_value_id,identifier_value,identifier_hmac,verification_status_enum_value_id,verified_at) SELECT organisation_id,country_id,type_id,fn_encrypt_text(v),fn_blind_index(hk),vs,verified_at FROM stg_org_ident; DROP TABLE stg_org_ident"); conn.commit()
load("account_admin", ["account_id", "app_user_id", "is_primary"], ((i, EMP0 + i - 1, True) for i in range(1, N_ACC + 1)))

# ---------- candidates ----------
FIRST = {"latin": ["Ravi", "Anita", "Suresh", "Priya", "Kiran", "Lakshmi", "Arjun", "Meena", "Vikram", "Divya", "Rahul", "Sneha", "Mohan", "Kavya", "Sanjay"],
         "deva": ["रवि", "अनीता", "सुरेश", "प्रिया", "किरण", "राहुल", "स्नेहा"], "telugu": ["రవి", "అనిత", "సురేష్", "ప్రియ", "కిరణ్", "లక్ష్మి"],
         "tamil": ["ரவி", "அனிதா", "சுரேஷ்", "பிரியா", "கிரண்"], "arabic": ["أحمد", "فاطمة", "خالد", "ليلى", "عمر"], "chinese": ["伟", "芳", "娜", "敏", "静"]}
LAST = {"latin": ["Reddy", "Sharma", "Naidu", "Iyer", "Patel", "Kumar", "Rao", "Singh", "Das", "Gupta"], "deva": ["शर्मा", "वर्मा", "गुप्ता", "सिंह"], "telugu": ["రెడ్డి", "నాయుడు", "రావు"],
        "tamil": ["ஐயர்", "குமார்", "பிள்ளை"], "arabic": ["الحسن", "الكريم", "السعيد"], "chinese": ["王", "李", "张", "刘"]}
SCR = ["latin"] * 55 + ["deva"] * 15 + ["telugu"] * 12 + ["tamil"] * 8 + ["arabic"] * 5 + ["chinese"] * 5
disc = [E("salary_disclosure", c) for c in ("disclosed", "not_disclosed", "negotiable")]
vis = [E("profile_visibility", c) for c in ("public", "recruiters_only", "hidden")]
DUPS = {}
cand_name, cand_city = [None] * (N_CAND + 1), [0] * (N_CAND + 1)
cand_exp = [0] * (N_CAND + 1)
dedupe = [None] * (N_CAND + 1)
phone_of = [None] * (N_CAND + 1)
def prof():
    for i in range(1, N_CAND + 1):
        sc = SCR[int(rng.integers(0, 100))]; fn = FIRST[sc][int(rng.integers(0, len(FIRST[sc])))]; ln = LAST[sc][int(rng.integers(0, len(LAST[sc])))]
        name = f"{fn} {ln}" if sc != "chinese" else f"{ln}{fn}"
        phone = "+91" + str(int(rng.integers(6, 10))) + "%09d" % int(rng.integers(0, 10**9))
        dob = dt.date(1970, 1, 1) + dt.timedelta(days=int(rng.integers(0, 12000)))
        if i > 100 and rng.random() < 0.03:              # 3% duplicates: same person, different spelling/case, same dedupe_key
            o = int(rng.integers(1, i)); dedupe[i] = dedupe[o]; name = cand_name[o].upper() if i % 2 else cand_name[o].replace("a", "aa", 1); phone = phone_of[o]
        else:
            dedupe[i] = hashlib.md5(f"{fn}{ln}|{dob}|{phone}".lower().encode()).hexdigest()
        cand_name[i] = name; phone_of[i] = phone
        city = CITIES[int(rng.integers(0, len(CITIES)))]; cand_city[i] = city
        expm = 0 if rng.random() < 0.3 else int(min(360, rng.lognormal(4.0, 0.8)))
        cand_exp[i] = expm
        d = rng.random()
        sal = (disc[0], int(rng.lognormal(13.6, 0.5) / 1000) * 1000) if d < 0.60 else ((disc[1], None) if d < 0.90 else (disc[2], None))
        smax = int(sal[1] * 1.2 / 1000) * 1000 if sal[1] else None
        r = rng.random(5)
        yield (uid_cand(i), name, None if r[0] < 0.15 else fn, None if r[1] < 0.15 else dob, None, f"Professional with {expm // 12} years experience" if r[2] > 0.15 else None,
               None if r[3] < 0.05 else city, None if r[4] < 0.10 else expm, None if r[4] < 0.15 else int(rng.choice([15, 30, 60, 90])),
               sal[1], smax, INR if sal[1] else None, sal[0], round(float(rng.uniform(20, 100)), 2),
               vis[int(rng.choice(3, p=[0.70, 0.25, 0.05]))], ts(365) if rng.random() > 0.10 else None, dedupe[i],
               E("legacy_source", "legacy_candidates") if i % 10 == 0 else None, f"LEG-{i}" if i % 10 == 0 else None)
load("candidate_profile", ["app_user_id", "full_name", "preferred_name", "date_of_birth", "gender_enum_value_id", "summary", "current_city_id", "total_experience_months", "notice_period_days",
                           "expected_salary_min", "expected_salary_max", "expected_salary_currency_id", "salary_disclosure_enum_value_id", "profile_completion_pct", "visibility_enum_value_id",
                           "last_active_at", "dedupe_key", "legacy_source_enum_value_id", "legacy_source_ref"], prof())
cur.execute("CREATE UNLOGGED TABLE IF NOT EXISTS stg_phone (pid bigint, ctry bigint, phone text)")
load("stg_phone", ["pid", "ctry", "phone"], ((i, COUNTRY_IN, phone_of[i]) for i in range(1, N_CAND + 1)))
cur.execute("INSERT INTO candidate_phone (candidate_profile_id,country_id,e164_number,e164_hmac,is_primary,verified_at) SELECT pid,ctry,fn_encrypt_text(phone),fn_blind_index(phone),true,CASE WHEN pid%3=0 THEN now() END FROM stg_phone ORDER BY pid; DROP TABLE stg_phone"); conn.commit()
log("candidate_phone (encrypted + blind index)")
load("candidate_address", ["candidate_profile_id", "address_type_enum_value_id", "address_line", "city_id", "postal_code"],
     ((i, E("address_type", "home"), f"{i} Gandhi Road", cand_city[i], None if i % 6 == 0 else "%06d" % (500000 + i % 99999)) for i in range(1, N_CAND + 1) if i % 10 < 7))
def edu():
    for i in range(1, N_CAND + 1):
        for k in range(1 + (rng.random() < 0.3)):
            s = dt.date(2008 + k * 4 + int(rng.integers(0, 6)), 6, 1)
            yield (i, QUALS[int(rng.integers(0, len(QUALS)))], f"Institute {int(rng.integers(1, 5000))}", None if rng.random() < 0.5 else "Computer Science", s, None if rng.random() < 0.05 else s + dt.timedelta(days=1460),
                   None if rng.random() < 0.3 else round(float(rng.uniform(45, 98)), 2))
load("candidate_education", ["candidate_profile_id", "qualification_id", "institution_name", "field_of_study", "started_on", "ended_on", "grade_value"], edu())
def work():
    et = E("employment_type", "full_time")
    for i in range(1, N_CAND + 1):
        if cand_exp[i] == 0: continue
        for k in range(1 + (rng.random() < 0.4)):
            s = dt.date(2015, 1, 1) + dt.timedelta(days=int(rng.integers(0, 3000)))
            yield (i, f"Company {int(rng.integers(1, 9000))}", None if rng.random() < 0.3 else ROLES[int(rng.integers(0, len(ROLES)))], "Engineer", et, s, None if k == 0 and rng.random() < 0.5 else s + dt.timedelta(days=int(rng.integers(200, 1500))), None)
load("candidate_work_experience", ["candidate_profile_id", "organisation_name", "job_role_id", "job_title_text", "employment_type_enum_value_id", "started_on", "ended_on", "description"], work())
w = 1.0 / np.arange(1, len(SKILLS) + 1) ** 1.1; w /= w.sum()
prof_lv = [E("skill_proficiency", c) for c in ("beginner", "intermediate", "advanced", "expert")]
def cskills():
    CH = 50000
    for s0 in range(1, N_CAND + 1, CH):
        m = min(CH, N_CAND - s0 + 1)
        draw = np.sort(rng.choice(len(SKILLS), size=(m, 14), p=w), axis=1); ks = rng.integers(3, 13, size=m)
        for r in range(m):
            row, seen = draw[r], -1; c = 0
            for sid in row:
                if sid != seen:
                    seen = sid; c += 1
                    if c > ks[r]: break
                    yield (s0 + r, SKILLS[sid], None if rng.random() < 0.2 else prof_lv[int(rng.integers(0, 4))], None if rng.random() < 0.3 else round(float(rng.uniform(0, 12)), 1), None)
load("candidate_skill", ["candidate_profile_id", "skill_id", "proficiency_enum_value_id", "years_experience", "last_used_on"], cskills())
load("candidate_language", ["candidate_profile_id", "spoken_language_id", "proficiency_enum_value_id", "can_read", "can_write", "can_speak"],
     ((i, SPOKEN[0] if k == 0 else SPOKEN[1 + i % (len(SPOKEN) - 1)], E("language_proficiency", "fluent"), True, k == 0, True) for i in range(1, N_CAND + 1) for k in range(1 + (i % 3 == 0))))
load("candidate_preferred_location", ["candidate_profile_id", "city_id", "priority_no"], ((i, CITIES[(i + k) % len(CITIES)], k + 1) for i in range(1, N_CAND + 1) if i % 2 == 0 for k in range(2)))
load("candidate_certification", ["candidate_profile_id", "title", "issuer_name", "issued_on", "expires_on"], ((i, f"Certification {i % 50}", None if i % 5 == 0 else "Issuer Inc", dt.date(2023, 1, 1), None) for i in range(1, N_CAND + 1) if i % 4 == 0))
load("resume_template", ["code", "display_name", "layout_definition"], (("classic", "Classic", '{"columns":1}'), ("modern", "Modern", '{"columns":2}')))
load("resume_version", ["candidate_profile_id", "resume_template_id", "version_no", "content_language_id", "body_text", "file_storage_key", "is_primary"],
     ((i, 1 + i % 2, 1, SPOKEN[0], f"Resume of candidate {i}", None, True) for i in range(1, N_CAND + 1) if i % 10 < 6))
RESUME_OF = {}   # candidate -> resume id (only i%10<6, id = rank)
rk = 0
for i in range(1, N_CAND + 1):
    if i % 10 < 6: rk += 1; RESUME_OF[i] = rk
load("candidate_identity_verification", ["candidate_profile_id", "provider_enum_value_id", "outcome_enum_value_id", "verification_token", "verified_at"],
     ((i, E("identity_provider", "national_id_provider"), E("identity_outcome", "verified"), "tok_" + secrets.token_hex(8), ts(100)) for i in range(1, N_CAND + 1) if i % 3 == 0))
load("assessment", ["title", "skill_id", "max_score"], ((f"Assessment {k}", SKILLS[k % len(SKILLS)], 100) for k in range(20)))
load("candidate_assessment", ["candidate_profile_id", "assessment_id", "taken_at", "score", "is_self_assessed"], ((i, 1 + i % 20, ts(300), round(float(rng.uniform(20, 100)), 2), i % 5 == 0) for i in range(1, N_CAND + 1) if i % 5 < 2))
load("course", ["title", "provider_name", "skill_id", "duration_hours"], ((f"Course {k}", "LearnCo", SKILLS[k % len(SKILLS)], None if k % 7 == 0 else 10 + k) for k in range(30)))
load("course_enrolment", ["candidate_profile_id", "course_id", "status_enum_value_id", "enrolled_on", "completed_on"], ((i, 1 + i % 30, E("course_status", "completed"), dt.date(2026, 1, 1), dt.date(2026, 3, 1)) for i in range(1, N_CAND + 1) if i % 6 == 0))

# ---------- jobs ----------
cat_codes = ["gig", "staffing", "professional", "permanent", "apprentice", "campus", "consultant", "remote"]
cat_p = [0.25, 0.12, 0.15, 0.25, 0.05, 0.08, 0.05, 0.05]
job_cat = rng.choice(len(cat_codes), size=N_JOB, p=cat_p)
job_org = rng.integers(1, N_ORG + 1, size=N_JOB)
job_open_cons = (rng.random(N_JOB) < 0.18) | (job_cat == 6)
job_pub = [dt.date(2025, 7, 1) + dt.timedelta(days=int(d)) for d in rng.integers(0, 520, size=N_JOB)]
st_codes = ["open", "open", "open", "paused", "closed", "draft"]
def jobs():
    for j in range(N_JOB):
        cat = cat_codes[job_cat[j]]; o = int(job_org[j]); st = st_codes[j % 6]; sal = rng.random() < 0.6
        smin = int(rng.lognormal(13.2, 0.5) / 1000) * 1000 if sal else None
        yield (o, EMP0 + o - 1, E("job_category", cat), f"{cat.title()} role {j + 1} {['Engineer','Analyst','Operator','Executive'][j % 4]}", f"Responsibilities for job {j + 1}. " * 5, SPOKEN[0],
               ROLES[j % len(ROLES)], INDS[j % len(INDS)], E("employment_type", "freelance" if cat == "gig" else "full_time"), E("work_type", ["onsite", "hybrid", "remote"][j % 3]),
               E("job_status", st), E("publish_state", "unpublished" if st == "draft" else "published"), bool(job_open_cons[j]), smin, int(smin * 1.4 / 1000) * 1000 if sal else None, INR if sal else None,
               None if rng.random() < 0.2 else int(rng.integers(0, 120)), None if st == "draft" else job_pub[j], None if (st == "draft" or rng.random() < 0.5) else job_pub[j] + dt.timedelta(days=60))
load("job_requirement", ["organisation_id", "posted_by_app_user_id", "category_enum_value_id", "title", "description", "description_language_id", "job_role_id", "industry_id", "employment_type_enum_value_id",
                         "work_type_enum_value_id", "status_enum_value_id", "publish_state_enum_value_id", "is_open_to_consultants", "salary_min", "salary_max", "salary_currency_id", "min_experience_months",
                         "published_on", "expires_on"], jobs())
load("job_position", ["job_requirement_id", "position_title", "vacancy_count", "filled_count"], ((j + 1, f"Position {j + 1}", 1 + j % 5, 0) for j in range(N_JOB)))
load("job_requirement_skill", ["job_requirement_id", "skill_id", "importance_enum_value_id", "min_years"],
     ((j + 1, SKILLS[(j * 7 + k * 13) % 40 if k < 3 else 40 + j % (len(SKILLS) - 40)], E("importance", "must" if k < 2 else "nice"), None if k % 2 else float(k)) for j in range(N_JOB) for k in range(4)))
load("job_requirement_location", ["job_requirement_id", "city_id"], ((j + 1, CITIES[j % len(CITIES)]) for j in range(N_JOB)))
load("job_requirement_status_history", ["job_requirement_id", "from_status_enum_value_id", "to_status_enum_value_id"], ((j + 1, None, E("job_status", st_codes[j % 6])) for j in range(N_JOB)))
qj = [j + 1 for j in range(N_JOB) if j % 5 == 0]
load("questionnaire", ["job_requirement_id", "title"], ((j, "Screening") for j in qj))
load("questionnaire_question", ["questionnaire_id", "question_text", "answer_type_enum_value_id", "is_required", "sort_order"], ((q, f"Question {k}", E("answer_type", "yes_no"), True, k) for q in range(1, len(qj) + 1) for k in range(2)))
load("questionnaire_option", ["questionnaire_question_id", "option_text", "is_knockout"], ((q, o, o == "No") for q in range(1, 2 * len(qj) + 1) for o in ("Yes", "No")))
Q_OF_JOB = {j: i for i, j in enumerate(qj)}      # job -> questionnaire index (0-based); questions ids 2*idx+1, 2*idx+2; options 4*idx+...

# ---------- applications (log-normal per job, scaled to N_APP) ----------
cnt = np.minimum(5000, np.maximum(1, rng.lognormal(math.log(20), 1.2, size=N_JOB)))
cnt = np.minimum(np.maximum(1, np.round(cnt * N_APP / cnt.sum()).astype(int)), min(5000, N_CAND))
published = [j for j in range(N_JOB) if st_codes[j % 6] != "draft"]
for j in range(N_JOB):
    if st_codes[j % 6] == "draft": cnt[j] = 0
log(f"applications planned: {int(cnt.sum()):,} (median per job {int(np.median(cnt[cnt>0]))})")
stat = ["applied", "shortlisted", "interviewed", "offered", "joined", "rejected"]
stat_p = [0.25, 0.20, 0.10, 0.02, 0.03, 0.40]
src = [E("application_source", c) for c in ("search", "alert", "sourcing", "consultant", "referral")]
hist, iv, offers, answers, jshort = [], [], [], [], []
app_rows = []
def apps():
    aid = 0
    for j in range(N_JOB):
        k = int(cnt[j])
        if not k: continue
        cands = rng.choice(N_CAND, size=k, replace=False) + 1
        sts = rng.choice(6, size=k, p=stat_p)
        for c, s in zip(cands.tolist(), sts.tolist()):
            aid += 1
            at = dt.datetime.combine(job_pub[j], dt.time(9, 0), tzinfo=dt.timezone.utc) + dt.timedelta(minutes=int(rng.integers(0, 60 * 24 * 30)))
            app_rows.append((j + 1, aid, s, at, c))
            yield (j + 1, c, E("application_status", stat[s]), RESUME_OF.get(c), src[int(rng.integers(0, 5))], at)
load("application", ["job_requirement_id", "candidate_profile_id", "current_status_enum_value_id", "resume_version_id", "source_enum_value_id", "applied_at"], apps())
# children: history (cumulative path), interviews, offers, answers, shortlist  (applications are 1..aid in generation order; ids are NOT sequential per job but sequential overall)
path = {0: [0], 1: [0, 1], 2: [0, 1, 2], 3: [0, 1, 2, 3], 4: [0, 1, 2, 3, 4], 5: [0, 1, 5]}
def a_hist():
    for (j, a, s, at, c) in app_rows:
        prev = None; t = at
        for st in (path[s] if s != 5 else [0, 5] if a % 2 else [0, 1, 5]):
            yield (a, j, prev, E("application_status", stat[st]), t, None); prev = E("application_status", stat[st]); t = t + dt.timedelta(days=2)
load("application_status_history", ["application_id", "job_requirement_id", "from_status_enum_value_id", "to_status_enum_value_id", "changed_at", "reason"], a_hist())
load("interview", ["application_id", "job_requirement_id", "mode_enum_value_id", "scheduled_start", "scheduled_end", "outcome_enum_value_id"],
     ((a, j, E("interview_mode", "video"), at + dt.timedelta(days=5), at + dt.timedelta(days=5, hours=1), E("interview_outcome", "passed") if s >= 3 else None) for (j, a, s, at, c) in app_rows if s in (2, 3, 4)))
load("offer", ["application_id", "job_requirement_id", "offered_salary", "offered_currency_id", "offered_on", "response_enum_value_id", "joining_on"],
     ((a, j, None if a % 4 == 0 else 900000, None if a % 4 == 0 else INR, (at + dt.timedelta(days=9)).date(), E("offer_response", "accepted") if s == 4 else None, (at + dt.timedelta(days=40)).date() if s == 4 else None) for (j, a, s, at, c) in app_rows if s in (3, 4)))
load("application_answer", ["application_id", "job_requirement_id", "questionnaire_question_id", "questionnaire_option_id", "answer_text"],
     ((a, j, 2 * Q_OF_JOB[j] + 1 + k, 4 * Q_OF_JOB[j] + 1 + 2 * k, None) for (j, a, s, at, c) in app_rows if j in Q_OF_JOB for k in range(2)))
load("job_shortlist", ["job_requirement_id", "candidate_profile_id", "shortlisted_by_app_user_id", "origin_enum_value_id"],
     ((j, c, EMP0 + int(job_org[j - 1]) - 1, E("shortlist_origin", "employer")) for (j, a, s, at, c) in app_rows if s in (1, 2, 3, 4) and a % 3 == 0))
JS = [(j, c) for (j, a, s, at, c) in app_rows if s in (1, 2, 3, 4) and a % 3 == 0]
load("saved_job", ["candidate_profile_id", "job_requirement_id"], ((c, j) for (j, a, s, at, c) in app_rows if a % 10 == 0))
del hist, iv, offers, answers
load("candidate_job_search_history", ["candidate_profile_id", "query_text", "filters", "result_count", "searched_at"], ((i, None if i % 3 == 0 else "java developer", '{"city":"Tirupati"}' if i % 3 == 0 else None, int(rng.integers(0, 500)), ts(300)) for i in range(1, N_CAND + 1) if i % 2 == 0))

# ---------- block entries, views, downloads helpers ----------
N_BLOCK = n(50_000, 5)
blocks_org, blocks_user = set(), set()
def blocks():
    seen = set()
    while len(seen) < N_BLOCK:
        c = int(rng.integers(1, N_CAND + 1))
        if rng.random() < 0.7: o = int(rng.integers(1, N_ORG + 1)); key = (c, "o", o)
        else: o = int(rng.integers(1, N_RECR + 1)); key = (c, "u", o)
        if key in seen: continue
        seen.add(key)
        (blocks_org if key[1] == "o" else blocks_user).add((c, o))
        yield (uid_cand(c), None if key[1] == "o" else REC0 + o - 1, o if key[1] == "o" else None)
load("block_entry", ["blocker_app_user_id", "blocked_app_user_id", "blocked_organisation_id"], blocks())

# ---------- gig ----------
gig_jobs = [j for j in range(N_JOB) if cat_codes[job_cat[j]] == "gig" and st_codes[j % 6] != "draft"]
workers = sorted(set(int(x) + 1 for x in rng.choice(N_CAND, size=min(N_CAND, n(50_000, 20)), replace=False)))
rate_u = [E("gig_rate_unit", c) for c in ("hour", "day", "fixed")]
load("gig_worker_profile", ["app_user_id", "candidate_profile_id", "headline", "base_city_id", "default_charge_rate", "rate_currency_id", "rate_unit_enum_value_id"],
     ((uid_cand(c), c, "Freelance professional", None if c % 8 == 0 else cand_city[c], 500 if c % 3 else None, INR if c % 3 else None, rate_u[c % 3] if c % 3 else None) for c in workers))
W = len(workers)
load("gig_service_offering", ["gig_worker_profile_id", "skill_id", "charge_rate", "rate_currency_id"], ((w + 1, SKILLS[(w + k) % len(SKILLS)], None, None) for w in range(W) for k in range(2)))
def avail():
    for w in range(W):
        s = NOW + dt.timedelta(days=60 * 24 // 24 + w % 30)
        yield (w + 1, s, s + dt.timedelta(days=5)); yield (w + 1, s + dt.timedelta(days=10), s + dt.timedelta(days=15))
load("gig_availability", ["gig_worker_profile_id", "start_ts", "end_ts"], avail())
req_win = {}
def greq():
    for r, j in enumerate(gig_jobs):
        s = NOW + dt.timedelta(days=int(rng.integers(-60, 60))); req_win[r + 1] = s
        yield (j + 1, s, s + dt.timedelta(days=int(rng.integers(3, 20))), E("gig_price_model", "fixed" if r % 2 else "rate"), 1000 + 500 * (r % 10), INR)
load("gig_request", ["job_requirement_id", "window_start", "window_end", "price_model_enum_value_id", "price_amount", "price_currency_id"], greq())
gapps, gass, free_at = [], [], {}
ga_st = [E("gig_application_status", c) for c in ("applied", "accepted", "rejected", "withdrawn")]
def gapp():
    for r in range(1, len(gig_jobs) + 1):
        for w in rng.choice(W, size=min(3, W), replace=False).tolist():
            st = int(rng.choice(4, p=[0.2, 0.4, 0.3, 0.1])); gapps.append((r, w + 1, st))
            yield (r, w + 1, None, ga_st[st], None if st == 0 else EMP0)
load("gig_application", ["gig_request_id", "gig_worker_profile_id", "proposed_amount", "status_enum_value_id", "decided_by_app_user_id"], gapp())
as_codes = ["handoff_pending", "handed_off", "in_progress", "completed", "completed", "completed", "cancelled"]
assign_rows = []
def gassign():
    for gi, (r, w, st) in enumerate(gapps, 1):
        if st != 1: continue
        start = max(req_win[r], free_at.get(w, NOW - dt.timedelta(days=90))); end = start + dt.timedelta(days=int(rng.integers(1, 5))); free_at[w] = end + dt.timedelta(hours=1)
        sc = as_codes[len(assign_rows) % 7]; assign_rows.append((gi, w, sc, start, end))
        yield (gi, w, psycopg.types.range.Range(start, end, "[)"), None if sc == "handoff_pending" else f"HO-{gi}", E("gig_assignment_status", sc), sc in ("handoff_pending", "handed_off", "in_progress"), None if sc == "handoff_pending" else NOW)
load("gig_assignment", ["gig_application_id", "gig_worker_profile_id", "assigned_during", "handoff_reference", "status_enum_value_id", "status_is_active", "last_reconciled_at"], gassign())
def gearn():
    for ai, (gi, w, sc, s, e) in enumerate(assign_rows, 1):
        yield (ai, E("earning_kind", "estimated"), 1000, INR, f"ev-{ai}-est", NOW)
        if sc == "completed": yield (ai, E("earning_kind", "total"), 1100, INR, f"ev-{ai}-tot", NOW)
load("gig_earning_reference", ["gig_assignment_id", "earning_kind_enum_value_id", "amount", "currency_id", "external_event_id", "source_asof"], gearn())
load("gig_rating", ["gig_assignment_id", "rating_value", "comment_text"], ((ai, 3 + ai % 3, None if ai % 2 else "Good work") for ai, (gi, w, sc, s, e) in enumerate(assign_rows, 1) if sc == "completed" and ai % 10 < 7))
cur.execute("UPDATE gig_worker_profile w SET avg_rating = x.a FROM (SELECT a.gig_worker_profile_id id, round(avg(r.rating_value)::numeric,2) a FROM gig_rating r JOIN gig_assignment a ON a.id=r.gig_assignment_id GROUP BY 1) x WHERE x.id = w.id"); conn.commit()
load("gig_worker_list", ["requester_app_user_id", "gig_worker_profile_id", "list_kind_enum_value_id"], ((EMP0 + i % N_ORG, 1 + i, E("gig_list_kind", "favourite" if i % 4 else "blacklist")) for i in range(min(W, n(10000, 5))) ))
load("candidate_project", ["candidate_profile_id", "project_kind_enum_value_id", "gig_assignment_id", "title", "role_title", "started_on", "ended_on", "outcome"],
     [(workers[w - 1], E("project_kind", "gig"), ai, f"Gig project {ai}", None, s.date(), e.date(), None) for ai, (gi, w, sc, s, e) in enumerate(assign_rows, 1) if sc == "completed"][:50000] +
     [(i, E("project_kind", "candidate"), None, f"Project {i}", None, dt.date(2024, 1, 1), None, None) for i in range(1, N_CAND + 1) if i % 5 == 0])

# ---------- licences, seats, devices, sessions, logins ----------
def LIC_ST(a): return "expired" if a % 40 == 7 else "suspended" if a % 40 == 8 else "active"
lic_dev = [1 + (a % 3) for a in range(N_ACC)]; lic_users = [5 + (a % 46) for a in range(N_ACC)]
acct_users = {a: [] for a in range(1, N_ACC + 1)}
for i in range(1, N_ORG + 1): acct_users[org_account[i]].append(EMP0 + i - 1)
for i in range(1, N_RECR + 1): acct_users[org_account[rec_org[i - 1]]].append(REC0 + i - 1)
subs_per_acct = [1 + (a % 3) for a in range(N_ACC)]; sub_start = {}
def subs():
    for a in range(1, N_ACC + 1):
        s = dt.date(2024, 7, 1)
        for k in range(subs_per_acct[a - 1]):
            e = s + dt.timedelta(days=364); yield (a, 1 + (a + k) % 4, a, s, e, E("subscription_status", "active" if k == subs_per_acct[a - 1] - 1 else "expired")); s = e + dt.timedelta(days=1)
load("subscription", ["account_id", "plan_id", "licence_scope_id", "starts_on", "ends_on", "status_enum_value_id"], subs())
sub_last, c = {}, 0
for a in range(1, N_ACC + 1): c += subs_per_acct[a - 1]; sub_last[a] = c
load("licence", ["account_id", "subscription_id", "max_users", "max_devices_per_user", "status_enum_value_id"],
     ((a, sub_last[a] if a % 10 else None, lic_users[a - 1], lic_dev[a - 1], E("licence_status", LIC_ST(a))) for a in range(1, N_ACC + 1)))
seat_users = {a: acct_users[a][:lic_users[a - 1]] for a in acct_users}
load("licence_seat", ["licence_id", "app_user_id"], ((a, u) for a in seat_users for u in seat_users[a]))
dev_rows, dev_id = [], 0
def devs():
    global dev_id
    for a in seat_users:
        for u in seat_users[a]:
            for k in range(min(3, 1 + (u % 3))):
                dev_id += 1; dev_rows.append((dev_id, a, u, k)); yield (u, f"fp-{u}-{k}", None, ts(200))
load("device", ["app_user_id", "device_fingerprint", "device_label", "registered_at"], devs())
def sess():
    for (d, a, u, k) in dev_rows:
        if k < lic_dev[a - 1]: yield (u, d, a, hashlib.sha256(f"s{d}".encode()).hexdigest(), ts(5), NOW - dt.timedelta(minutes=int(rng.integers(0, 20))), None, None)   # active
        else: yield (u, d, a, hashlib.sha256(f"s{d}".encode()).hexdigest(), ts(60, 10), ts(40, 10), ts(9, 6), E("session_end_reason", "idle_timeout"))
load("user_session", ["app_user_id", "device_id", "licence_id", "session_token_hash", "started_at", "last_activity_at", "ended_at", "end_reason_enum_value_id"], sess())
LO = [c for (t, c) in ENUM if t == "login_outcome"]; lo = [E("login_outcome", c) for c in LO]
load("login_attempt", ["app_user_id", "outcome_enum_value_id", "device_fingerprint", "attempted_at"],
     ((REC0 + int(rng.integers(0, N_RECR)), lo[int(rng.choice(len(lo), p=[0.86, 0.06, 0.02, 0.02, 0.02, 0.02]))], None, ts(170, 1)) for _ in range(n(300_000, 200))))
AUD = [c for (t, c) in ENUM if t == "audit_action"]; act = [E("audit_action", c) for c in AUD]
load("audit_event", ["actor_app_user_id", "action_enum_value_id", "entity_table_code", "entity_id", "occurred_at", "details"],
     ((REC0 + int(rng.integers(0, N_RECR)), act[i % len(act)], "app_user", None if AUD[i % len(act)] == "login_failed" else i, ts(170, 1), None if i % 3 else '{"op":"seed"}') for i in range(n(500_000, 300))))
load("consent_record", ["app_user_id", "consent_type_enum_value_id", "policy_version", "is_granted", "recorded_at", "source_ip"], ((uid_cand(i), E("consent_type", "terms"), "v1", True, ts(300), None if i % 4 == 0 else "10.0.0.1") for i in range(1, N_CAND + 1)))

# ---------- money ----------
wallet_acct = list(range(1, N_ACC + 1))
load("wallet", ["account_id", "currency_id", "balance"], ((a, INR, 0) for a in wallet_acct))     # balance patched after ledger load
PO, LED, INV, REF, DL, bal = [], [], [], [], [], {}
def money():
    po_id = led_id = 0
    for a in wallet_acct:
        b = 0; entries = []; nrec = 0
        for k in range(int(rng.integers(5, 40))):
            r = rng.random()
            if k == 0 or r < 0.30 or b < 50:
                amt = int(rng.integers(1, 20)) * 1000; po_id += 1; led_id += 1; b += amt
                PO.append((a, "gw_" + secrets.token_hex(10), amt, INR, E("payment_status", "captured"), ts(300, 5)))
                LED.append((a, E("ledger_entry_kind", "recharge"), amt, INR, None, po_id, f"rch-{led_id}", None)); entries.append((led_id, amt, True))
                INV.append((po_id, f"INV-{po_id:08d}", round(amt * 0.18 / 1.18, 2), amt, INR, (NOW - dt.timedelta(days=int(rng.integers(5, 300)))).date()))
                if rng.random() < 0.03: REF.append((po_id, min(amt, 500), INR, "rf_" + secrets.token_hex(6), ts(100, 1)))
            elif r < 0.93:   # credit refunded to the wallet (failed download)
                cr = int(rng.integers(1, 10)); led_id += 1; b += cr
                LED.append((a, E("ledger_entry_kind", "refund"), cr, INR, None, None, f"rfd-{led_id}", None)); entries.append((led_id, cr, True))
            elif r < 0.96:
                cr = int(rng.integers(1, 20)); led_id += 1; b -= cr
                LED.append((a, E("ledger_entry_kind", "consume"), -cr, INR, None, None, f"dl-{led_id}", f"download:{a}")); entries.append((led_id, -cr, True))
                cand = int(rng.integers(1, N_CAND + 1)); usr = seat_users[a][int(rng.integers(0, len(seat_users[a])))] if seat_users[a] else EMP0
                DL.append((cand, usr, org_account.index(a) if False else a, led_id, cr, ts(200, 1)))
            else:   # correction: full reversal of an earlier unreversed entry that keeps balance >= 0
                cands = [e for e in entries if e[2] and b - e[1] >= 0]
                if cands:
                    e = cands[int(rng.integers(0, len(cands)))]; led_id += 1; b -= e[1]; entries[entries.index(e)] = (e[0], e[1], False)
                    LED.append((a, E("ledger_entry_kind", "correction"), -e[1], INR, e[0], None, f"corr-{led_id}", None))
        bal[a] = b
money()
load("payment_order", ["account_id", "gateway_reference", "amount", "currency_id", "status_enum_value_id", "paid_at"], PO)
load("wallet_ledger_entry", ["wallet_id", "entry_kind_enum_value_id", "amount", "currency_id", "reverses_entry_id", "payment_order_id", "idempotency_key", "created_for_ref"], LED)
cur.execute("UPDATE wallet SET balance = v.b FROM (VALUES " + ",".join(f"({a},{b})" for a, b in bal.items()) + ") v(a,b) WHERE wallet.id = v.a"); conn.commit()
load("invoice", ["payment_order_id", "invoice_number", "tax_amount", "total_amount", "currency_id", "issued_on"], INV)
load("refund", ["payment_order_id", "amount", "currency_id", "gateway_refund_reference", "refunded_at"], REF)
# downloads: organisation = first org of the account
acct_org = {}
for i in range(1, N_ORG + 1): acct_org.setdefault(org_account[i], i)
load("profile_download_event", ["candidate_profile_id", "downloader_app_user_id", "organisation_id", "wallet_ledger_entry_id", "credits_deducted", "downloaded_at"],
     ((c, u, acct_org[a], l, cr, t) for (c, u, a, l, cr, t) in DL))
del PO, LED, INV, REF, DL

# ---------- sourcing + outreach ----------
open_jobs = [j + 1 for j in range(N_JOB) if job_open_cons[j]]
N_SRC = n(20_000, 5)
src_rows = []
def sreq():
    for i in range(N_SRC):
        j = open_jobs[i % len(open_jobs)] if open_jobs else None
        if j is None: return
        o = int(job_org[j - 1]); src_rows.append((j, o)); yield (j, o, EMP0 + o - 1, None if i % 3 else CON0 + i % N_CONS, True, E("sourcing_status", ["open", "accepted", "declined", "closed"][i % 4]))
load("sourcing_request", ["job_requirement_id", "organisation_id", "requested_by_app_user_id", "consultant_app_user_id", "open_to_consultants", "status_enum_value_id"], sreq())
load("sourcing_decision", ["sourcing_request_id", "decided_by_app_user_id", "decision_enum_value_id", "reason"], ((i + 1, EMP0 + src_rows[i][1] - 1, E("sourcing_decision", "accepted" if i % 4 == 1 else "declined"), None) for i in range(len(src_rows)) if i % 4 in (1, 2)))
N_OB = n(20_000, 5); ob_rows = []
def ob():
    for i in range(N_OB):
        u = REC0 + i % N_RECR; ob_rows.append((u, rec_org[i % N_RECR])); yield (u, None if i % 4 == 0 else 1 + i % N_JOB, E("outreach_channel", ["email", "sms", "whatsapp", "in_app"][i % 4]), None, NOW - dt.timedelta(days=i % 90))
load("outreach_batch", ["sender_app_user_id", "job_requirement_id", "channel_enum_value_id", "credit_ledger_entry_id", "sent_at"], ob())
def orc():
    seen = set()
    for b, (u, o) in enumerate(ob_rows, 1):
        for k in range(int(rng.integers(5, 40)) if S >= 0.5 else 3):
            c = int(rng.integers(1, N_CAND + 1))
            if (c, o) in blocks_org or (c, u - REC0 + 1) in blocks_user or (b, c) in seen: continue   # blocked candidates are never recipients
            seen.add((b, c)); yield (b, c, E("outreach_delivery", "sent"))
load("outreach_recipient", ["outreach_batch_id", "candidate_profile_id", "delivery_status_enum_value_id"], orc())
cur.execute("""INSERT INTO sourcing_shortlist_entry (sourcing_request_id, candidate_profile_id) SELECT s.id, 1 + (s.id * 37) % {N_CAND} FROM sourcing_request s""".replace("{N_CAND}", str(N_CAND))); conn.commit()

# ---------- notifications, community ----------
today = dt.date.today()
N_NOT = n(1_000_000, 300)
load("notification_preference", ["app_user_id", "channel_enum_value_id", "topic_enum_value_id", "is_enabled"], ((uid_cand(i), E("notification_channel", "email"), E("notification_topic", "job_alert"), i % 5 != 0) for i in range(1, N_CAND + 1) if i % 3 == 0))
load("job_alert", ["candidate_profile_id", "criteria", "frequency_enum_value_id"], ((i, '{"skill":"Java","city":"Tirupati"}', E("alert_frequency", "daily")) for i in range(1, N_CAND + 1) if i % 10 == 0))
load("privacy_setting", ["app_user_id", "setting_enum_value_id", "value_enum_value_id"], ((uid_cand(i), E("privacy_setting_key", "allow_outreach"), E("privacy_value", "on" if i % 4 else "off")) for i in range(1, N_CAND + 1) if i % 3 == 0))
tk = cur.execute("SELECT id FROM ui_label_key WHERE label_key = 'notif.job_alert'").fetchone()[0]
load("notification", ["app_user_id", "template_key_id", "payload", "created_for_event_ref"], ((uid_cand(1 + i % N_CAND), tk, None if i % 4 else '{"jobs":3}', f"seed:{i}") for i in range(N_NOT)))
ds = [E("delivery_status", c) for c in ("sent", "delivered", "failed", "queued")]; ch = [E("notification_channel", c) for c in ("email", "sms", "push", "in_app")]
load("notification_delivery", ["notification_id", "channel_enum_value_id", "provider_message_id", "status_enum_value_id", "status_at"],
     ((1 + i % N_NOT, ch[i % 4], None if i % 5 == 0 else f"pm-{i}", ds[i % 4], dt.datetime.combine(today - dt.timedelta(days=int(rng.integers(0, 8))), dt.time(8, 0), tzinfo=dt.timezone.utc) + dt.timedelta(seconds=int(rng.integers(0, 40000)))) for i in range(int(N_NOT * 1.3))))
N_POST = n(50_000, 20)
load("community_post", ["author_app_user_id", "body", "content_language_id"], ((uid_cand(1 + i % N_CAND), f"Community post {i}", None if i % 5 == 0 else SPOKEN[0]) for i in range(N_POST)))
load("post_reaction", ["community_post_id", "app_user_id", "reaction_enum_value_id"], ((1 + i % N_POST, uid_cand(1 + (i * 13) % N_CAND), E("reaction", ["like", "helpful", "insightful"][i % 3])) for i in range(N_POST * 3)))
load("support_ticket", ["raised_by_app_user_id", "subject", "description", "status_enum_value_id", "assigned_to_app_user_id"], ((uid_cand(1 + i % N_CAND), f"Ticket {i}", "Please help", E("ticket_status", "open"), None if i % 3 else ADMIN0) for i in range(n(30_000, 10))))
k1, k2 = [cur.execute("SELECT id FROM ui_label_key WHERE label_key = %s", (k,)).fetchone()[0] for k in ("faq.q.reset_password", "faq.a.reset_password")]
load("faq_entry", ["question_key_id", "answer_key_id"], [(k1, k2)])
load("referral_event", ["referrer_app_user_id", "referred_app_user_id", "referral_code", "occurred_at"], ((uid_cand(1 + i % N_CAND), None if i % 3 else uid_cand(1 + (i * 3) % N_CAND), f"REF{i % 5000}", ts(300)) for i in range(n(50_000, 10))))
load("social_share_event", ["app_user_id", "job_requirement_id", "network_enum_value_id", "shared_at"], ((None if i % 5 == 0 else uid_cand(1 + i % N_CAND), 1 + i % N_JOB, E("share_network", "whatsapp"), ts(200)) for i in range(n(200_000, 50))))
load("profile_view_event", ["candidate_profile_id", "viewer_app_user_id", "viewer_organisation_id", "source_enum_value_id", "viewed_at"], ((1 + (i * 17) % N_CAND, REC0 + i % N_RECR, rec_org[i % N_RECR], E("view_source", "search"), ts(300, 1)) for i in range(n(1_000_000, 400))))
load("candidate_activity_log", ["candidate_profile_id", "activity_type_enum_value_id", "device_id", "occurred_at", "details"], ((1 + i % N_CAND, E("activity_type", "login"), None, ts(300, 1), None) for i in range(n(500_000, 300))))
load("shortlist_bookmark", ["owner_app_user_id", "candidate_profile_id", "kind_enum_value_id", "job_requirement_id", "removed_at"], ((REC0 + i % N_RECR, 1 + (i * 11) % N_CAND, E("bookmark_kind", "bookmark"), None, None) for i in range(n(100_000, 20))))
load("system_error_log", ["error_code", "message", "context", "occurred_at"], ((f"E{i % 40:03d}", "Seeded application error", None, ts(100)) for i in range(n(20_000, 10))))

# ---------- enum coverage top-up: every enum code appears at least once (rule: coverage of every enum value) ----------
import csv
TOP_SKIP = {"salary_disclosure"}
emap = {}
for row in csv.DictReader(open(os.path.join(os.path.dirname(__file__), "..", "tests", "enum_column_map.csv"))):
    emap.setdefault(row["enum_type"], []).append((row["schema"], row["table"], row["column"]))
topped = 0
COLCNT = {}
for et, cols in emap.items():
    if et in TOP_SKIP: continue
    for ci, code in enumerate([c for (t, c) in ENUM if t == et]):
        used = sum(cur.execute(f"SELECT count(*) FROM {sc}.{tb} WHERE {co} = %s", (E(et, code),)).fetchone()[0] for sc, tb, co in cols)
        if used: continue
        for sc, tb, co in cols:
            try:
                cur.execute(f"UPDATE {sc}.{tb} SET {co} = %s WHERE id IN (SELECT id FROM {sc}.{tb} ORDER BY id OFFSET {(COLCNT.get((tb, co), 0) * 3 + 1) % max(cur.execute(f'SELECT count(*) FROM {sc}.{tb}').fetchone()[0] - 2, 1)} LIMIT 3)", (E(et, code),)); conn.commit()
                if cur.rowcount: topped += 1; COLCNT[(tb, co)] = COLCNT.get((tb, co), 0) + 1; break
            except psycopg.Error:
                conn.rollback(); cur.execute("SET session_replication_role = replica")
log(f"enum coverage top-up: {topped} codes assigned to a few rows each")

# ---------- indexes back, ANALYZE ----------
cur.execute("SET session_replication_role = origin")
if not A.no_index_drop:
    t = time.time(); cur.execute(open(os.path.join(os.path.dirname(__file__), "post_load.sql")).read()); conn.commit(); log(f"indexes recreated ({time.time()-t:.0f}s)")
conn.autocommit = True
cur.execute("ANALYZE"); log("ANALYZE done")

# ---------- attempts (triggers ON): these MUST be rejected ----------
att = {"gig_overlap_attempts": 0, "gig_overlap_rejected": 0, "subscription_overlap_attempts": 0, "subscription_overlap_rejected": 0,
       "device_limit_attempts": 0, "device_limit_rejected": 0, "blocked_outreach_attempts": 0, "blocked_outreach_rejected": 0}
def attempt(sql, params, k):
    att[k + "_attempts"] += 1
    try:
        cur.execute("BEGIN"); cur.execute(sql, params); cur.execute("COMMIT")
    except psycopg.errors.ExclusionViolation:
        cur.execute("ROLLBACK"); att[k + "_rejected"] += 1
    except Exception as ex:
        cur.execute("ROLLBACK"); att[k + "_other_error"] = att.get(k + "_other_error", 0) + 1
GA_SQL = """WITH ga AS (INSERT INTO gig_application (gig_request_id, gig_worker_profile_id, status_enum_value_id)
  SELECT r.id, %s, %s FROM gig_request r WHERE NOT EXISTS (SELECT 1 FROM gig_application x WHERE x.gig_request_id = r.id AND x.gig_worker_profile_id = %s) ORDER BY r.id DESC LIMIT 1 RETURNING id)
  INSERT INTO gig_assignment (gig_application_id, gig_worker_profile_id, assigned_during, status_enum_value_id) SELECT id, %s, tstzrange(%s, %s), %s FROM ga"""
for (gi, w, sc, s, e) in [a for a in assign_rows if a[2] in ("handoff_pending", "handed_off", "in_progress")][:n(500, 20)]:
    attempt(GA_SQL, (w, ga_st[1], w, w, s + dt.timedelta(hours=1), e - dt.timedelta(hours=1), E("gig_assignment_status", "in_progress")), "gig_overlap")
for a in range(1, min(N_ACC, n(500, 20)) + 1):
    attempt("INSERT INTO subscription (account_id, plan_id, licence_scope_id, starts_on, ends_on, status_enum_value_id) VALUES (%s,1,%s,'2024-09-01','2025-01-31',%s)", (a, a, E("subscription_status", "active")), "subscription_overlap")
for (d, a, u, k) in dev_rows:       # users with more devices than their licence allows try to log in everywhere: the surplus devices must be refused
    if k >= lic_dev[a - 1] and LIC_ST(a) == "active" and att["device_limit_attempts"] < n(2000, 30):
        att["device_limit_attempts"] += 1
        r = cur.execute("SELECT sp_start_session(%s,%s,%s,%s)", (u, d, a, hashlib.sha256(f"new{d}".encode()).hexdigest())).fetchone()[0]
        if r == "DEVICE_LIMIT": att["device_limit_rejected"] += 1
org_rec = {}
for i in range(N_RECR): org_rec.setdefault(rec_org[i], REC0 + i)
for (cnd, o) in [x for x in blocks_org if x[1] in org_rec][:n(300, 10)]:
    att["blocked_outreach_attempts"] += 1
    try:
        cur.execute("BEGIN"); cur.execute("INSERT INTO outreach_batch (sender_app_user_id, channel_enum_value_id) VALUES (%s,%s) RETURNING id", (org_rec[o], E("outreach_channel", "email"))); bid = cur.fetchone()[0]
        cur.execute("INSERT INTO outreach_recipient (outreach_batch_id, candidate_profile_id, delivery_status_enum_value_id) VALUES (%s,%s,%s)", (bid, cnd, E("outreach_delivery", "queued"))); cur.execute("COMMIT")
    except Exception:
        cur.execute("ROLLBACK"); att["blocked_outreach_rejected"] += 1
json.dump(att, open(os.path.join(os.path.dirname(__file__), "seed_attempts.json"), "w"), indent=2); log(f"attempts: {att}")
cur.execute("SELECT sp_run_analytics_etl()"); log("analytics ETL done")
cur.execute("ANALYZE"); log(f"SEED COMPLETE at scale {S}: {N_CAND:,} candidates, {N_JOB:,} jobs, ~{int(sum(cnt)):,} applications")
