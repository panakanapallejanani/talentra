# Member A: Foundations and Security (Master data, Administration, Licences/sessions, security lead)
Backlog: B3, B24, B27, B30, B33, B36, B39, B42, B45, B50, B53, B56, B59, B62 (admin part), B67, B71, B75, B78, B79, B81.
Owns: master data (15), administration (10), licences and sessions (6) = 31 tables; roles, grants, RLS, audit triggers, PII notes, threat model, access tests.
Why you go first: every module references your master data and `app_user`. Push those scripts in the first 3 hours.

| Step | When | Do this | Command / file | Output |
|---|---|---|---|---|
| A1 | Day 1, 0-1.5 h | Shared start-up (Part 1): `psql --version` = 17.x, create DB, clone repo. Review `ddl/01_roles_ext.sql` (extensions, `analytics` schema, 6 roles, helper functions) | `./ops/rebuild.sh` | `01_roles_ext.sql` |
| A2 | Day 1, 1.5-3 h | Master data: enum_type/value/master_label, ui_label_*, geography, skills, qualifications, industries, roles, languages; publish the enum code list | spec module `master`; `docs/enum_codes.md` | `02_master.sql` + enum list |
| A3 | Day 1, 3-3.5 h | Push `app_user, credential, role, permission` first (unblocks B, C, D) and message the team | `git push` branch `member-a/master` | admin core pushed |
| A4 | Day 1, 3.5-5.5 h | Finish Administration: `user_role` (EXCLUDE overlap), `consent_record`, `block_entry` (partial unique on active blocks), `audit_event` (monthly partitions, append-only), `system_error_log` | spec module `admin` | `03_admin.sql` |
| A5 | Day 1, 5.5-8 h | Licences: limits NOT NULL + CHECK > 0, seats, devices, sessions, `login_attempt`, `session_revocation`; `sp_start_session` (pattern 4.5) + partial unique backstop | spec module `licence` | `08_licence.sql` |
| A6 | Day 1 evening | Cross-review Member C's Jobs and your Admin constraints against the ten rule groups; rebuild; tag `schema-v1` with all | `docs/compliance_table.md` | review notes, tag |
| A7 | Day 2, 0-2 h | Security build: RLS (recruiter own-company jobs, consultant open jobs, `v_candidate_visible`), REVOKE base SELECT, no recruiter INSERT on candidate_profile, audit triggers | `ddl/13_security.sql` | `13_security.sql` |
| A8 | Day 2, 2-4 h | Give D the seed rules for Administration and Licences (limit attempts and revocations); module queries and validation | `docs/seed_rules.md`, `tests/10_rules_test.sql` | seed rules, module queries |
| A9 | Day 2, 4-6 h | Performance: audit entity index before/after, 30 runs, p50/p95/p99 | `python3 ops/perf.py index-ab` (rows Administration, Licences, Gig) | index justification |
| A10 | Day 2, 6-7 h | Access tests (pattern 4.7): cross-company read returns 0 rows; blocked employer cannot find candidate; UPDATE/DELETE on audit fails; 3rd device rejected and audited; concurrency test; threat model and security note | `tests/20_access_test.sql`, `ops/test_concurrency.sh`, `docs/security_design_note.md` | `tests/results/`, security note |
| A11 | Day 2, 7-8 h | Close: Gate 2 items for Administration and Licences; rehearse the defence | `docs/gate2_checklist.md` | signed checklist |

## Definition of done (with how it is proven)
- [ ] Master data and every enum code seeded and documented: `docs/enum_codes.md`, `tests/40_enum_domains.sql`.
- [ ] Rebuild from empty runs with no errors: `./ops/rebuild.sh`.
- [ ] Device limit holds under 50 concurrent logins: `ops/test_concurrency.sh` -> active sessions <= limit (sandbox run: 2 of 2 with 5,400 refusals logged and audited).
- [ ] Every sensitive action writes `audit_event`; audit and ledgers reject UPDATE/DELETE/TRUNCATE: access test (g), (e).
- [ ] Each role only reads what the rules allow: `tests/20_access_test.sql` (24 tests).
- [ ] Every column has class, nullability, justification: `docs/data_dictionary.csv`.

## Defend at the panel
1. **Device limit under concurrency:** row lock on `licence` serialises logins; count = distinct devices with `ended_at IS NULL AND last_activity_at > now() - idle`; breach is *returned* not raised so audit rows commit; partial unique index `(app_user_id, device_id) WHERE ended_at IS NULL` is the backstop; release = logout / idle expiry / revocation.
2. **Append-only audit:** REVOKE + BEFORE UPDATE/DELETE/TRUNCATE trigger + hash chain; retention by partition detach.
3. **RLS:** `app.user_id` set per transaction (`SET LOCAL`); the owner/superuser bypass is why the pool must never connect as owner.
4. **What was not tested:** see `docs/security_design_note.md` s5.
