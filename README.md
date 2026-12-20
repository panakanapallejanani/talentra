<<<<<<< HEAD
# Talentra database (PostgreSQL 17): 116 tables, 11 modules, 4 members, 2 days
Repository for the Northbridge hackathon docket. Everything is scripted: `ddl/` builds the schema, `tests/` proves the rules, `seed/` loads 1M / 100K / 5M, `queries/` holds the 12 fixed queries, `ops/` measures and restores, `docs/` holds the deliverables.

## Quick start (each member, own laptop)
```bash
psql --version                         # must be 17.x
git clone <repo> && cd talentra
export PGUSER=postgres                 # add PGHOST/PGPASSWORD as needed
./ops/run_all.sh tests                 # rebuild + 50 rule tests + 24 access tests + reserved-word + enum-domain checks
./ops/run_all.sh seed 0.01             # smoke seed (10K candidates); then ./ops/run_all.sh seed 1.0 for the full laptop scale
./ops/run_all.sh perf                  # baseline + one-index before/after on the seeded DB
```
Needs: PostgreSQL 17 with contrib (btree_gist, pg_trgm, pgcrypto), Python 3 with `numpy` and `psycopg[binary]`, `pgbench` for the concurrency test. Seed and tests need a superuser (RLS is tested with `SET LOCAL ROLE`). The seed must run on an empty, freshly built database.

## Layout
| Path | What |
|---|---|
| `ddl/00_build_all.sql` | one `\i` per module file in dependency order; `01_roles_ext` ... `14_late_fks` |
| `tools/spec*.py`, `tools/gen_ddl.py` | **source of truth**: compact table spec -> DDL, `docs/data_dictionary.*`, `docs/enum_codes.md`, `tests/enum_column_map.csv`. Edit the spec, run `python3 tools/gen_ddl.py`, commit both |
| `tests/` | `00_fixture`, `10_rules_test` (DB constraints), `20_access_test` (RLS, blocking, grants), `30_reserved_words`, `40_enum_domains`, `50_seed_validation`, `60_concurrency_setup` + pgbench |
| `seed/` | `generate.py`, `pre_load.sql`, `post_load.sql` |
| `queries/` | `q01..q12`; plans in `queries/plans/` |
| `ops/` | `rebuild.sh`, `run_all.sh`, `run_queries.sh`, `perf.py`, `test_concurrency.sh`, `backup_restore.sh` |
| `docs/members/` | **one runbook per member: step table, commands, outputs, done checklist, defence notes** |
| `docs/` | `decisions.md` (conventions, deviations, corrections to the PDFs), `compliance_table.md`, `integration_boundaries.md`, `competitor_comparison.md`, `gig_justification.md`, `security_design_note.md`, `kpi_map.md`, `seed_rules.md`, `runbook_backup.md`, `er_diagrams.md`, `milestones_B1_B82.md`, `gate2_checklist.md` |

## Modules and owners (execution plan)
| Member | Modules | Tables |
|---|---|---|
| A Foundations + Security | Master data (15), Administration (10), Licences/sessions (6) | 31 |
| B Profile + Organisation + Sourcing | Profile (20), Organisation/account (7), Sourcing (5) | 32 |
| C Jobs + Gig + Money | Jobs and Applications (16), Gig (9), Subscriptions/wallet/payments (9) | 34 |
| D Data, Scale, Resilience | Notifications/community (11), Analytics (8) + seed, performance, backup | 19 |

## Read this first: what is proven and what you must still produce
Proven in the build sandbox (PostgreSQL 16.x, smoke scale 0.002): clean rebuild of 116 tables, 50/50 rule tests, 24/24 access tests, 0 reserved-word hits, 0 FK orphans across 492 FKs after seeding, all seeded overlap / device-limit / blocked-outreach attempts rejected, 50-client device-limit test (2 active sessions at limit 2), backup/restore with matching counts, all 12 queries run.
**Not claimed:** any timing, p95, extrapolation or restore time at 1M/100K/5M, nor a run on PostgreSQL 17. The docket rejects numbers you did not measure: run `ops/run_all.sh seed 1.0` and `perf` yourselves. Items missing from the PDFs we received (docket sections 8 and 10: KPIs, RTO) are marked as assumptions in `docs/decisions.md`.
=======
# talentra-database
A scalable relational database system for recruitment, gig marketplace, workforce management, financial transactions and analytics using PostgreSQL.
>>>>>>> c08bd340b515d8f5dce8d8280a50d4b6ede000f7
