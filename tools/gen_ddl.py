#!/usr/bin/env python3
"""Talentra DDL generator (PostgreSQL 17).

Reads tools/spec.py (one compact spec per table) and writes:
  ddl/02_master.sql ... ddl/12_analytics.sql  (tables, indexes, triggers, module code)
  ddl/14_late_fks.sql                         (cross-module + audit-column FKs)
  docs/data_dictionary.csv / .md              (type, nullability, class, justification)
  docs/enum_codes.md                          (every enum code seeded)
  tests/enum_column_map.csv                   (which enum_type each *_enum_value_id column must use)
Run:  python3 tools/gen_ddl.py
"""
import csv, hashlib, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import spec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENSITIVE = {"secret_hash", "e164_number", "e164_hmac", "identifier_value", "identifier_hmac",
             "session_token_hash", "gateway_reference", "gateway_refund_reference", "verification_token"}
PERSONAL_SUB = ("full_name", "preferred_name", "date_of_birth", "email", "address_line", "postal_code",
                "source_ip", "device_fingerprint", "device_label", "query_text", "comment_text",
                "answer_text", "description_text", "body_text", "latitude_home")
PERSONAL_EXACT = {"display_name_user", "details", "payload", "summary", "headline", "experience_text"}
HARD = {"audit_event", "system_error_log"}


def nm(prefix, table, col=""):
    n = f"{prefix}_{table}" + (f"_{col}" if col else "")
    if len(n) > 63:
        n = n[:54] + "_" + hashlib.md5(n.encode()).hexdigest()[:8]
    return n


def parse_col(line):
    just = None
    if " -- " in line:
        line, just = line.split(" -- ", 1)
    tok = line.split()
    c = dict(name=tok[0], null=False, default=None, fk=None, enum=None, ondel="RESTRICT", uq=False,
             idx=True, just=just, raw=False)
    t = tok[1]
    if t.startswith("ev:"):
        c.update(type="bigint", fk="enum_value", enum=t[3:], idx=False)
    elif t.startswith("fk:"):
        c.update(type="bigint", fk=t[3:])
    elif t == "m":
        c["type"] = "numeric(14,2)"
    elif t == "pct":
        c["type"] = "numeric(5,2)"
    elif t == "ts":
        c["type"] = "timestamptz"
    elif t == "bool":
        c["type"] = "boolean"
    elif re.fullmatch(r"v\d+", t):
        c["type"] = f"varchar({t[1:]})"
    elif re.fullmatch(r"c\d+", t):
        c["type"] = f"char({t[1:]})"
    else:
        c["type"] = t
    for f in tok[2:]:
        if f == "null": c["null"] = True
        elif f.startswith("d="): c["default"] = f[2:]
        elif f == "cas": c["ondel"] = "CASCADE"
        elif f == "snull": c["ondel"] = "SET NULL"
        elif f == "uq": c["uq"] = True
        elif f == "noidx": c["idx"] = False
        else: raise SystemExit(f"bad flag {f} in {line}")
    return c


def auto_just(c):
    n = c["name"]
    if c["just"]: return c["just"]
    if n.endswith("_at"): return "NULL until the event happens"
    if n in ("valid_to", "ended_on", "expires_on"): return "NULL = open-ended / ongoing / does not expire"
    if c["fk"] and c["fk"] != "enum_value": return "Optional relationship; NULL = not applicable or not yet known"
    if c["fk"]: return "Optional classification; NULL = not stated"
    if c["type"].startswith(("varchar", "text")): return "Optional free text; NULL = not provided (empty string forbidden by CHECK)"
    return "Optional value; NULL = unknown (never 0 / sentinel)"


def classify(c, tname, module):
    n = c["name"]
    if n in SENSITIVE: return "Sensitive"
    if module == "master" or tname.startswith("an_"): return "Public" if module == "master" else "Internal"
    if n in PERSONAL_EXACT or any(s in n for s in PERSONAL_SUB): return "Personal"
    if n.endswith("app_user_id") or n == "candidate_profile_id": return "Personal"
    if tname in ("job_requirement", "job_position", "plan", "plan_entitlement") and n in (
            "title", "description", "work_type_enum_value_id", "employment_type_enum_value_id",
            "salary_min", "salary_max", "salary_currency_id", "position_title", "vacancy_count", "price",
            "code", "display_name", "currency_id", "billing_period_enum_value_id", "limit_value",
            "plan_id", "entitlement_enum_value_id"):
        return "Public"
    if tname in ("community_post", "post_reaction", "faq_entry", "gig_rating") and n in ("body", "rating_value", "is_active", "question_key_id", "answer_key_id", "reaction_enum_value_id", "community_post_id"):
        return "Public"
    return "Internal"


def build():
    seeds = ["-- ---- seed: enumerations (enum_type / enum_value / master_label in default language) ----"]
    for et, codes in spec.ENUMS.items():
        seeds.append(f"INSERT INTO enum_type (code, description) VALUES ('{et}', 'Fixed set: {et}');")
        vals = ", ".join(f"('{c}', {i})" for i, c in enumerate(codes, 1))
        seeds.append(f"INSERT INTO enum_value (enum_type_id, code, sort_order) SELECT t.id, v.c, v.s FROM enum_type t, (VALUES {vals}) AS v(c, s) WHERE t.code = '{et}';")
    ENUM_SEED = "\n".join(seeds)
    created = set()          # tables already created (schema-less names)
    late = []                # late FK statements
    dict_rows, enum_map, used_enums = [], [], set()
    audit_fk = []
    out_files = {}
    for mod in spec.MODULES:
        buf = [f"-- {mod['file']}  |  module: {mod['title']}  |  GENERATED by tools/gen_ddl.py: edit tools/spec.py, not this file\n"
               "-- PostgreSQL 17. Rebuild: psql -v ON_ERROR_STOP=1 -f ddl/00_build_all.sql\n"]
        if mod.get("pre"): buf.append(mod["pre"].strip() + "\n")
        for t in mod["tables"]:
            name, cls, schema = t["name"], t["cls"], t.get("schema", "public")
            q = f"{schema}.{name}" if schema != "public" else name
            cols = [parse_col(l.strip()) for l in t["cols"].strip().splitlines() if l.strip() and not l.strip().startswith("#")]
            body, idxs, post = [], [], []
            body.append("id bigint GENERATED ALWAYS AS IDENTITY" + ("" if t.get("pk") or t.get("part") else " PRIMARY KEY"))
            for c in cols:
                d = f"{c['name']} {c['type']}" + ("" if c["null"] else " NOT NULL")
                if c["default"] is not None: d += f" DEFAULT {c['default']}"
                body.append(d)
                if c["type"].startswith(("varchar", "text")) and c["null"]:
                    body.append(f"CONSTRAINT {nm('ck', name, c['name'] + '_nonempty')} CHECK ({c['name']} <> '')")
                if c["uq"]:
                    body.append(f"CONSTRAINT {nm('uq', name, c['name'])} UNIQUE ({c['name']})")
                if c["fk"]:
                    tgt = c["fk"]
                    tq = f"{schema}.{tgt}" if schema != "public" else tgt
                    if tgt in created or tgt == name:
                        body.append(f"CONSTRAINT {nm('fk', name, c['name'])} FOREIGN KEY ({c['name']}) REFERENCES {tq} (id) ON DELETE {c['ondel']} ON UPDATE RESTRICT")
                    else:
                        late.append(f"ALTER TABLE {q} ADD CONSTRAINT {nm('fk', name, c['name'])} FOREIGN KEY ({c['name']}) REFERENCES {tq} (id) ON DELETE {c['ondel']} ON UPDATE RESTRICT;")
                    if c["idx"] and not c["uq"] and c["name"] not in t.get("noidx", ()):
                        idxs.append(f"CREATE INDEX {nm('idx', name, c['name'])} ON {q} ({c['name']});")
                if c["enum"]:
                    used_enums.add(c["enum"])
                    enum_map.append((name, c["name"], c["enum"], schema))
                dict_rows.append([q, c["name"], c["type"] + (f" DEFAULT {c['default']}" if c["default"] else ""),
                                  "YES" if c["null"] else "NO", classify(c, name, mod["name"]),
                                  (auto_just(c) if c["null"] else (c["just"] or "")),
                                  (f"FK -> {c['fk']}.id ON DELETE {c['ondel']} ON UPDATE RESTRICT" if c["fk"] else "")])
            body.extend(t.get("extras", ()))
            # standard audit columns (rule group 4)
            aud = [("created_at", "timestamptz NOT NULL DEFAULT now()", "NO", "Audit: row creation time"),
                   ("created_by", "bigint NOT NULL DEFAULT fn_current_user_id()", "NO", "Audit: creating user (FK app_user, added in 14_late_fks)")]
            if cls in ("S", "R"):
                aud += [("updated_at", "timestamptz NOT NULL DEFAULT now()", "NO", "Audit: last change time (trigger)"),
                        ("updated_by", "bigint NOT NULL DEFAULT fn_current_user_id()", "NO", "Audit: last changing user (trigger)")]
            if cls == "S":
                aud += [("deleted_at", "timestamptz", "YES", "NULL = live row (soft delete)")]
            audit_sql = [f"{an} {at}" for an, at, _, _ in aud]
            # order: id, business columns (+their inline constraints), audit columns, then extras
            core = body[:len(body) - len(t.get("extras", ()))]
            extras = body[len(body) - len(t.get("extras", ())):]
            allb = core + audit_sql + extras
            if t.get("pk"):
                allb.append(f"PRIMARY KEY ({', '.join(t['pk'])})")
            elif t.get("part"):
                allb.append(f"PRIMARY KEY (id, {t['part'][1]})")
            for an, at, nl, aj in aud:
                dict_rows.append([q, an, at.replace(" NOT NULL", "").replace("DEFAULT", "DEFAULT"), nl, "Internal", aj if nl == "YES" else "", ""])
            sql = f"CREATE TABLE {q} (\n  " + ",\n  ".join(allb) + "\n)"
            if t.get("part"):
                p = t["part"]
                sql += f" PARTITION BY {'HASH' if p[0]=='hash' else 'RANGE'} ({p[1]})"
            sql += ";"
            buf.append(f"-- {name}: {t.get('purpose','')} [{ {'S':'soft-delete','R':'hard/reference','A':'append-only'}[cls] }]")
            buf.append(sql)
            if t.get("part"):
                p = t["part"]
                if p[0] == "hash":
                    buf.append(f"DO $$ BEGIN FOR i IN 0..{p[2]-1} LOOP EXECUTE format('CREATE TABLE {q}_p%s PARTITION OF {q} FOR VALUES WITH (MODULUS {p[2]}, REMAINDER %s)', lpad(i::text,2,'0'), i); END LOOP; END $$;")
                else:
                    step, start, count = p[2], p[3], p[4]
                    buf.append(f"SELECT fn_create_partitions('{q}', '{step}', {start}, {count});")
            buf.extend(idxs)
            if cls in ("S", "R"):
                buf.append(f"CREATE TRIGGER {nm('trg', name, 'touch')} BEFORE UPDATE ON {q} FOR EACH ROW EXECUTE FUNCTION fn_touch_updated();")
            if cls == "A":
                buf.append(f"CREATE TRIGGER {nm('trg', name, 'block')} BEFORE UPDATE OR DELETE ON {q} FOR EACH ROW EXECUTE FUNCTION fn_block_change();")
                buf.append(f"CREATE TRIGGER {nm('trg', name, 'block_trunc')} BEFORE TRUNCATE ON {q} FOR EACH STATEMENT EXECUTE FUNCTION fn_block_change();")
                buf.append(f"REVOKE UPDATE, DELETE, TRUNCATE ON {q} FROM PUBLIC;")
            if t.get("post"): buf.append(t["post"].strip())
            buf.append("")
            created.add(name)
            # audit FKs, late, deferrable so the seeded service user (id 1) can reference itself
            audit_fk.append(f"ALTER TABLE {q} ADD CONSTRAINT {nm('fk', name, 'created_by')} FOREIGN KEY (created_by) REFERENCES app_user (id) ON DELETE RESTRICT ON UPDATE RESTRICT DEFERRABLE INITIALLY DEFERRED;")
            if cls in ("S", "R"):
                audit_fk.append(f"ALTER TABLE {q} ADD CONSTRAINT {nm('fk', name, 'updated_by')} FOREIGN KEY (updated_by) REFERENCES app_user (id) ON DELETE RESTRICT ON UPDATE RESTRICT DEFERRABLE INITIALLY DEFERRED;")
        if mod["name"] == "master":
            buf.append(ENUM_SEED + "\n")
        if mod.get("post"): buf.append(mod["post"].strip() + "\n")
        if mod["name"] == "master":
            buf.append("INSERT INTO master_label (master_table_code, master_id, ui_language_id, label) SELECT 'enum_value', ev.id, (SELECT id FROM ui_language WHERE is_default), initcap(replace(ev.code, '_', ' ')) FROM enum_value ev;\n")
        out_files[mod["file"]] = "\n".join(buf)

    missing = used_enums - set(spec.ENUMS)
    if missing: raise SystemExit(f"enum types used but not defined: {missing}")
    unused = set(spec.ENUMS) - used_enums
    out_files["14_late_fks.sql"] = ("-- 14_late_fks.sql | GENERATED | cross-module FKs (target created in a later file) + audit-column FKs\n"
                                    "-- Audit-column FKs are DEFERRABLE INITIALLY DEFERRED so service user id 1 can be seeded first.\n"
                                    + "\n".join(late) + "\n\n" + "\n".join(audit_fk) + "\n")
    for fn, txt in out_files.items():
        open(os.path.join(ROOT, "ddl", fn), "w").write(txt)
    with open(os.path.join(ROOT, "docs", "data_dictionary.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["table", "column", "type", "nullable", "class", "nullability_justification", "foreign_key"]); w.writerows(dict_rows)
    with open(os.path.join(ROOT, "docs", "data_dictionary.md"), "w") as f:
        cur = None
        f.write("# Talentra data dictionary (generated)\n\nClass = Public / Internal / Personal / Sensitive (rule group 6). Every nullable column carries a justification (rule group 5).\n")
        for r in dict_rows:
            if r[0] != cur:
                cur = r[0]; f.write(f"\n## {cur}\n\n| column | type | null | class | justification if nullable | FK |\n|---|---|---|---|---|---|\n")
            f.write("| " + " | ".join(x.replace("|", "/") for x in (r[1], r[2], r[3], r[4], r[5], r[6])) + " |\n")
    with open(os.path.join(ROOT, "docs", "enum_codes.md"), "w") as f:
        f.write("# Enum codes seeded in 02_master.sql (Member A to publish to team)\n\n")
        for et, codes in spec.ENUMS.items(): f.write(f"- **{et}**: {', '.join(codes)}\n")
    with open(os.path.join(ROOT, "tests", "enum_column_map.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["table", "column", "enum_type", "schema"]); w.writerows(enum_map)
    n_tables = len(dict_rows and {r[0] for r in dict_rows})
    print(f"tables: {n_tables}, columns documented: {len(dict_rows)}, enum types: {len(spec.ENUMS)} (unused: {sorted(unused)})")


if __name__ == "__main__":
    build()
