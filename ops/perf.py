#!/usr/bin/env python3
"""Talentra performance tooling (Members A-D; B70-B74, B71-B73).

  python3 ops/perf.py baseline  --label sb1x            # 30 runs after 3 warm-ups for the 12 fixed queries -> docs/perf/baseline_<label>.json + .md
  python3 ops/perf.py index-ab                          # one index per module, before/after (drop -> measure -> create -> measure) -> docs/perf/index_before_after.md
  python3 ops/perf.py extrapolate --base sb1x --small sb01x [--ssd-ms 0.1]   # projection to 10M profiles / 100M applications

Measurement method (docket section 10): hardware + PostgreSQL settings + dataset size recorded; exact query text from queries/*.sql;
30 timed runs after 3 warm-ups; p50/p95/p99 from client timing (psycopg, local socket); EXPLAIN (ANALYZE, BUFFERS) once for buffer counts.
"""
import argparse, glob, json, os, platform, re, statistics, subprocess, sys, time
import psycopg

DSN = os.environ.get("TALENTRA_DSN", "dbname=talentra")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "perf"); os.makedirs(OUT, exist_ok=True)


def pct(xs, p):
    xs = sorted(xs); k = (len(xs) - 1) * p / 100; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def statements(sql):
    sql = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in sql.split(";") if s.strip()]


def run_once(cur, stmts):
    t = time.perf_counter()
    for s in stmts:
        cur.execute(s)
        if cur.description: cur.fetchall()
    return (time.perf_counter() - t) * 1000


def measure(conn, sql, runs=30, warm=3):
    cur = conn.cursor(); st = statements(sql)
    for _ in range(warm): run_once(cur, st)
    xs = [run_once(cur, st) for _ in range(runs)]
    return dict(p50=pct(xs, 50), p95=pct(xs, 95), p99=pct(xs, 99), mean=statistics.mean(xs), runs=runs)


def buffers(conn, sql):
    """shared hit/read blocks of the main statement via EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)."""
    cur = conn.cursor(); st = statements(sql); hit = read = 0
    for s in st:
        if re.match(r"(?is)^(select|with)\b", s) and "set_config" not in s.lower() and "set local" not in s.lower():
            cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + s)
            plan = cur.fetchone()[0][0]["Plan"]
            hit, read = plan.get("Shared Hit Blocks", 0), plan.get("Shared Read Blocks", 0); break
        else: cur.execute(s)
    cur.execute("ROLLBACK")
    return hit, read


def env(conn):
    cur = conn.cursor()
    g = lambda k: cur.execute(f"SHOW {k}").fetchone()[0]
    sizes = {t: cur.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("candidate_profile", "job_requirement", "application")}
    cpu = subprocess.run("lscpu | grep 'Model name' | head -1", shell=True, capture_output=True, text=True).stdout.strip()
    mem = subprocess.run("free -g | awk '/Mem/{print $2}'", shell=True, capture_output=True, text=True).stdout.strip()
    return dict(server=cur.execute("SELECT version()").fetchone()[0], shared_buffers=g("shared_buffers"), work_mem=g("work_mem"), effective_cache_size=g("effective_cache_size"),
                cpu=cpu, ram_gb=mem, os=platform.platform(), dataset=sizes)


def baseline(a):
    conn = psycopg.connect(DSN, autocommit=True); res = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "queries", "q*.sql"))):
        name = os.path.basename(f)[:-4]; sql = open(f).read()
        m = measure(conn, sql); m["hit"], m["read"] = buffers(conn, sql); res[name] = m
        print(f"{name:34s} p50 {m['p50']:8.2f}  p95 {m['p95']:8.2f}  p99 {m['p99']:8.2f} ms   buffers hit {m['hit']} read {m['read']}")
    out = dict(label=a.label, env=env(conn), queries=res)
    json.dump(out, open(os.path.join(OUT, f"baseline_{a.label}.json"), "w"), indent=1)
    with open(os.path.join(OUT, f"baseline_{a.label}.md"), "w") as w:
        e = out["env"]
        w.write(f"# Baseline {a.label}\n\n- Server: {e['server']}\n- CPU/RAM: {e['cpu']} / {e['ram_gb']} GB; OS {e['os']}\n- shared_buffers={e['shared_buffers']} work_mem={e['work_mem']} effective_cache_size={e['effective_cache_size']}\n"
                f"- Dataset: {e['dataset']}\n- Method: 30 runs after 3 warm-ups, client timing, local socket\n\n| query | p50 ms | p95 ms | p99 ms | shared hit | shared read |\n|---|---|---|---|---|---|\n")
        for k, m in res.items(): w.write(f"| {k} | {m['p50']:.2f} | {m['p95']:.2f} | {m['p99']:.2f} | {m['hit']} | {m['read']} |\n")
    print("saved", OUT)


# one index per module: (module, query, index name, create DDL). The index already exists in the schema; "before" = dropped.
EXPERIMENTS = [
    ("Administration", "audit lookup per entity", "idx_audit_event_entity",
     "SELECT id, occurred_at FROM audit_event WHERE entity_table_code = 'app_user' AND entity_id = 100 ORDER BY occurred_at DESC LIMIT 20",
     "CREATE INDEX idx_audit_event_entity ON audit_event (entity_table_code, entity_id, occurred_at DESC)"),
    ("Organisation", "recruiter RLS subquery", "idx_organisation_recruiter_map_recruiter_app_user_id_valid",
     "SELECT organisation_id FROM organisation_recruiter_map WHERE recruiter_app_user_id = (SELECT recruiter_app_user_id FROM organisation_recruiter_map ORDER BY id DESC LIMIT 1) AND (valid_to IS NULL OR valid_to >= current_date)",
     "CREATE INDEX idx_organisation_recruiter_map_recruiter_app_user_id_valid ON organisation_recruiter_map (recruiter_app_user_id, valid_to) INCLUDE (organisation_id, valid_from)"),
    ("Gig", "applications of a worker", "idx_gig_application_gig_worker_profile_id",
     "SELECT id, status_enum_value_id FROM gig_application WHERE gig_worker_profile_id = 5",
     "CREATE INDEX idx_gig_application_gig_worker_profile_id ON gig_application (gig_worker_profile_id)"),
    ("Licences", "active sessions of a user", "idx_user_session_active",
     "SELECT count(DISTINCT device_id) FROM user_session WHERE app_user_id = (SELECT app_user_id FROM user_session ORDER BY id DESC LIMIT 1) AND ended_at IS NULL AND last_activity_at > now() - interval '30 minutes'",
     "CREATE INDEX idx_user_session_active ON user_session (app_user_id, last_activity_at) WHERE ended_at IS NULL"),
    ("Sourcing", "consultant inbox for a job", "idx_sourcing_request_job_requirement_id",
     "SELECT id, status_enum_value_id FROM sourcing_request WHERE job_requirement_id = (SELECT job_requirement_id FROM sourcing_request ORDER BY id DESC LIMIT 1)",
     "CREATE INDEX idx_sourcing_request_job_requirement_id ON sourcing_request (job_requirement_id)"),
    ("Subscriptions / wallet", "wallet statement", "idx_wallet_ledger_entry_wallet_id_created_at",
     "SELECT id, amount, created_at FROM wallet_ledger_entry WHERE wallet_id = 1 ORDER BY created_at DESC LIMIT 20",
     "CREATE INDEX idx_wallet_ledger_entry_wallet_id_created_at ON wallet_ledger_entry (wallet_id, created_at DESC)"),
    ("Notifications", "retry worker: failed deliveries today", "idx_notification_delivery_status",
     "SELECT count(*) FROM notification_delivery WHERE status_enum_value_id = fn_enum_id('delivery_status','failed') AND status_at >= current_date - 1",
     "CREATE INDEX idx_notification_delivery_status ON notification_delivery (status_enum_value_id, status_at)"),
    ("Analytics", "facts in a date range", "idx_an_fact_application_date_brin",
     "SELECT count(*) FROM analytics.an_fact_application WHERE an_dim_date_id BETWEEN (SELECT min(id) FROM analytics.an_dim_date WHERE calendar_date >= current_date - 60) AND (SELECT max(id) FROM analytics.an_dim_date WHERE calendar_date <= current_date - 30)",
     "CREATE INDEX idx_an_fact_application_date_brin ON analytics.an_fact_application USING brin (an_dim_date_id)"),
    ("Jobs / Profile (Q1)", "candidate search skill + city + experience", "idx_candidate_skill_skill",
     open(os.path.join(ROOT, "queries", "q01_candidate_search.sql")).read().replace(";", ""),
     "CREATE INDEX idx_candidate_skill_skill ON candidate_skill (skill_id, candidate_profile_id) WHERE deleted_at IS NULL"),
    ("Jobs (Q2)", "job search by status + text", "idx_job_requirement_title_trgm",
     "SELECT id, title FROM job_requirement WHERE title ILIKE '%engineer%' AND deleted_at IS NULL ORDER BY published_on DESC LIMIT 20",
     "CREATE INDEX idx_job_requirement_title_trgm ON job_requirement USING gin (title gin_trgm_ops)"),
]


def index_ab(a):
    conn = psycopg.connect(DSN, autocommit=True); cur = conn.cursor(); rows = []
    for mod, what, idx, q, ddl in EXPERIMENTS:
        schema = "analytics" if "an_fact" in idx else "public"
        cur.execute(f"DROP INDEX IF EXISTS {schema}.{idx}"); cur.execute("ANALYZE")
        before = measure(conn, q); cur.execute(f"EXPLAIN (ANALYZE, BUFFERS) {q}"); plan_b = [r[0] for r in cur.fetchall()]
        cur.execute(ddl); cur.execute("ANALYZE")
        after = measure(conn, q); cur.execute(f"EXPLAIN (ANALYZE, BUFFERS) {q}"); plan_a = [r[0] for r in cur.fetchall()]
        rows.append((mod, what, idx, before, after, plan_b[0] if plan_b else "", plan_a[0] if plan_a else ""))
        print(f"{mod:26s} {idx:58s} p50 {before['p50']:8.3f} -> {after['p50']:8.3f} ms")
    with open(os.path.join(OUT, "index_before_after.md"), "w") as w:
        w.write("# One index per module: before / after (30 runs after 3 warm-ups; p50 / p95 / p99 in ms)\n\n| module | query | index | before p50/p95/p99 | after p50/p95/p99 | plan top node before -> after |\n|---|---|---|---|---|---|\n")
        for mod, what, idx, b, af, pb, pa in rows:
            w.write(f"| {mod} | {what} | `{idx}` | {b['p50']:.3f} / {b['p95']:.3f} / {b['p99']:.3f} | {af['p50']:.3f} / {af['p95']:.3f} / {af['p99']:.3f} | {pb.split('(')[0].strip()} -> {pa.split('(')[0].strip()} |\n")
        w.write("\nJustification text per index: see docs/perf/index_justification.md (write it from these numbers; state the plan change and why the index helps).\n")


# growth of blocks touched per query class when data grows (profiles x10, applications x20)
GROWTH = {"q01": 10, "q02": 10, "q03": 1.3, "q04": 20, "q05": 1.5, "q06": 1.3, "q07": 1.0, "q08": 1.0, "q09": 1.0, "q10": 10, "q11": 4.0, "q12": 10}


def extrapolate(a):
    base = json.load(open(os.path.join(OUT, f"baseline_{a.base}.json"))); small = json.load(open(os.path.join(OUT, f"baseline_{a.small}.json")))
    ssd = a.ssd_ms; rows = []
    for q, m in base["queries"].items():
        key = q[:3]; g = GROWTH.get(key, 5); s = small["queries"][q]
        blocks = max(m["hit"] + m["read"], 1)
        # miss fraction measured with the reduced cache (0.1x shared_buffers simulates 10x data); fall back to 1.0 for scan-like queries
        miss = min(1.0, (s["read"] / max(s["hit"] + s["read"], 1)))
        miss_full = max(miss, 0.0 if g <= 1.3 else miss)
        new_blocks = blocks * g
        cpu_ms = max(m["p50"] - m["read"] * ssd, 0.01)
        proj = cpu_ms * (1 + 0.15 * math.log10(g) if g > 1 else 1) + new_blocks * miss_full * ssd
        rows.append((q, m["p50"], blocks, g, miss_full, proj, proj / max(m["p50"], 0.001)))
    rows.sort(key=lambda r: -r[6])
    with open(os.path.join(OUT, "extrapolation.md"), "w") as w:
        w.write(f"# Extrapolation to 10M profiles / 1M jobs / 100M applications\n\nModel: latency = cpu_part x (1 + 0.15 log10 growth) + blocks_touched x growth x cache_miss_fraction x SSD read latency ({ssd} ms; measure yours with fio or pg_test_timing).\n"
                f"Cache miss fraction is MEASURED by re-running the baseline with shared_buffers at 0.1x (label {a.small}); growth factors are in ops/perf.py GROWTH and are justified by query class (index lookup ~ +1 B-tree level; skill-match bitmap scans ~ linear in matches; 64-partition fan-out for candidate-side application queries).\n\n"
                "| rank | query | measured p50 ms | blocks | growth x | miss fraction | projected p50 ms | degradation x |\n|---|---|---|---|---|---|---|---|\n")
        for i, (q, p50, b, g, miss, proj, ratio) in enumerate(rows, 1): w.write(f"| {i} | {q} | {p50:.2f} | {b} | {g} | {miss:.2f} | {proj:.2f} | {ratio:.1f} |\n")
        w.write(f"\n**Query expected to degrade first: {rows[0][0]}** (largest projected ratio). Confirm the reason from its EXPLAIN plan (random I/O on bitmap heap scans, or partition fan-out) and state it at the panel.\n")
    print(open(os.path.join(OUT, "extrapolation.md")).read())


import math
ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
b = sp.add_parser("baseline"); b.add_argument("--label", default="sb1x"); b.set_defaults(f=baseline)
sp.add_parser("index-ab").set_defaults(f=index_ab)
e = sp.add_parser("extrapolate"); e.add_argument("--base", default="sb1x"); e.add_argument("--small", default="sb01x"); e.add_argument("--ssd-ms", dest="ssd_ms", type=float, default=0.1); e.set_defaults(f=extrapolate)
a = ap.parse_args(); a.f(a)
