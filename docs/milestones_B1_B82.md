# Milestones and backlogs B1-B82: owner, deliverable, where it is, status

| ID | Owner | Deliverable | Where | Status |
|---|---|---|---|---|
| B1 | Team | DB provider decision (PostgreSQL 17, reason) | docs/decisions.md s1 | Delivered |
| B2 | Team | Agreed module list (11 modules, 116 tables) | docs/data_dictionary.md; README | Delivered |
| B3 | A (team) | Common module assignment: Master=A, Profile=B, Jobs=C | docs/members/* | Delivered |
| B4 | Team | Profile entity list | tools/spec_modules1.py (profile) | Delivered, validate as team |
| B5 | Team | Validated Profile entities | docs/er_diagrams.md | Team review |
| B6 | Team (C) | Jobs and Applications entity list | tools/spec_modules2.py (jobs) | Delivered, validate as team |
| B7 | Team (C) | Validated Jobs entities | docs/er_diagrams.md | Team review |
| B8 | Team | Profile relationships | docs/er_diagrams.md | Delivered |
| B9 | Team | Validated Profile relationships | fk list in ddl/04_profile.sql + 14_late_fks.sql | Team review |
| B10 | Team (C) | Jobs relationships | docs/er_diagrams.md | Delivered |
| B11 | Team (C) | Validated Jobs relationships | ddl/06_jobs.sql | Team review |
| B12 | Team | Profile column list | docs/data_dictionary.csv | Delivered |
| B13 | Team | Validated Profile columns | docs/data_dictionary.md | Team review |
| B14 | Team (C) | Jobs column list | docs/data_dictionary.csv | Delivered |
| B15 | Team (C) | Validated Jobs columns | docs/data_dictionary.md | Team review |
| B16 | Team | Profile design draft | ddl/04_profile.sql | Delivered |
| B17 | Team | Validated Profile design | rebuild + tests green | You run |
| B18 | Team (C) | Jobs design draft | ddl/06_jobs.sql | Delivered |
| B19 | Team (C) | Validated Jobs design | rebuild + tests green | You run |
| B20 | Team (B) | Profile keys and constraints | ddl/04_profile.sql | Delivered |
| B21 | Team | Validated Profile keys/constraints | tests/10_rules_test.sql | Delivered (50 tests) |
| B22 | Team (C) | Jobs keys and constraints | ddl/06_jobs.sql | Delivered |
| B23 | Team | Signed Phase 1 design | tag schema-v1 | You sign |
| B24 | A | Administration entity list | spec: admin | Delivered |
| B25 | B | Organisation entity list | spec: org | Delivered |
| B26 | C | Gig entity list | spec: gig | Delivered |
| B27 | A | Administration relationships | docs/er_diagrams.md | Delivered |
| B28 | B | Organisation relationships (hierarchy, recruiter mapping) | docs/er_diagrams.md | Delivered |
| B29 | C | Gig relationships | docs/er_diagrams.md | Delivered |
| B30 | A | Administration columns (type, domain, null, class) | docs/data_dictionary.csv | Delivered |
| B31 | B | Organisation columns | docs/data_dictionary.csv | Delivered |
| B32 | C | Gig columns | docs/data_dictionary.csv | Delivered |
| B33 | A | Administration keys/constraints, RBAC, append-only audit | ddl/03_admin.sql, 13_security.sql | Delivered |
| B34 | B | Organisation keys/constraints, effective-dated recruiter mapping | ddl/05_org.sql (ex_org_recruiter_validity) | Delivered |
| B35 | C | Gig keys/constraints, no overlapping windows | ddl/07_gig.sql (ex_gig_assignment_worker_window) | Delivered |
| B36 | A | Licences entity list | spec: licence | Delivered |
| B37 | B | Sourcing entity list | spec: sourcing | Delivered |
| B38 | C | Subscriptions entity list | spec: money | Delivered |
| B39 | A | Licences relationships | docs/er_diagrams.md | Delivered |
| B40 | B | Sourcing relationships | docs/er_diagrams.md | Delivered |
| B41 | C | Subscriptions relationships | docs/er_diagrams.md | Delivered |
| B42 | A | Licences columns | docs/data_dictionary.csv | Delivered |
| B43 | B | Sourcing columns | docs/data_dictionary.csv | Delivered |
| B44 | C | Subscriptions columns | docs/data_dictionary.csv | Delivered |
| B45 | A | Device limit mechanism under concurrency | sp_start_session + uq_user_session_device; ops/test_concurrency.sh | Delivered; you re-run (50 clients) |
| B46 | B | Consultant only on open requirement | composite FK in ddl/09_sourcing.sql | Delivered |
| B47 | C | Non-overlapping subscriptions, append-only ledger | ddl/10_money.sql | Delivered |
| B48 | D (team) | Notifications entity list | spec: notify | Delivered |
| B49 | D (team) | Analytics entity list | spec: analytics | Delivered |
| B50 | A (team) | Shared entities (credentials, consent, sessions, audit, blocking) | ddl/03_admin.sql | Delivered |
| B51 | D | Notifications relationships | docs/er_diagrams.md | Delivered |
| B52 | D | Analytics relationships | docs/er_diagrams.md | Delivered |
| B53 | A | Shared relationships | docs/er_diagrams.md | Delivered |
| B54 | D | Notifications columns | docs/data_dictionary.csv | Delivered |
| B55 | D | Analytics columns | docs/data_dictionary.csv | Delivered |
| B56 | A | Shared columns incl. credential sensitive class | docs/data_dictionary.csv | Delivered |
| B57 | D | Notifications keys, high-volume delivery path | notification_delivery daily partitions + UQ event ref | Delivered |
| B58 | D | Analytics keys, SCD2 keys, aggregate refresh rules | ddl/12_analytics.sql; docs/kpi_map.md | Delivered |
| B59 | A | Shared keys: append-only audit, unique credential, block rule | ddl/03_admin.sql, 13_security.sql | Delivered |
| B60 | D | Seed master + Profile (1M, duplicates, multilingual) | seed/generate.py | Script delivered; you run at scale 1.0 |
| B61 | C/D | Seed Jobs + Applications (100K / 5M) | seed/generate.py | Script delivered; you run |
| B62 | A/D | Seed Admin, Org, Gig incl. overlap attempts | seed/generate.py | Script delivered; you run |
| B63 | B/D | Seed Licences, Sourcing, Subscriptions | seed/generate.py | Script delivered; you run |
| B64 | D | Seed Notifications, Analytics, shared items | seed/generate.py | Script delivered; you run |
| B65 | C | 12 fixed queries + plans (top ten reviewed) | queries/q01..q12.sql; ops/run_queries.sh | Queries delivered; you capture plans at scale |
| B66 | D | Seed validation report | tests/50_seed_validation.sql | Delivered; you run at scale |
| B67 | A | Module queries/validation Admin, Org, Gig | tests/10, 20, 50 | Delivered |
| B68 | B | Module queries/validation Licences, Sourcing, Subscriptions | tests/10, 50 | Delivered |
| B69 | C/D | Module queries/validation Notifications, Analytics, shared | tests/50; analytics ETL | Delivered |
| B70 | D (team) | Baseline p50/p95/p99 top ten | ops/perf.py baseline | Tool delivered; you measure |
| B71 | A | One index per module (Admin, Org, Gig) before/after | ops/perf.py index-ab | Tool delivered; you measure |
| B72 | B | One index per module (Licences, Sourcing, Subscriptions) | ops/perf.py index-ab | Tool delivered; you measure |
| B73 | C/D | One index (Notifications, Analytics) + partitioning strategy | ops/perf.py index-ab; docs/decisions.md D8 | Tool delivered; you measure |
| B74 | D (team) | Extrapolation to 10M / 100M, query that degrades first | ops/perf.py extrapolate | Tool delivered; you measure |
| B75 | A | PII notes Admin, Org, Gig | docs/security_design_note.md s2 | Delivered |
| B76 | B | PII notes Licences, Sourcing, Subscriptions | docs/security_design_note.md s2 | Delivered |
| B77 | D | PII notes Notifications, Analytics, shared | docs/security_design_note.md s2 | Delivered |
| B78 | A (team) | Threat model and controls | docs/security_design_note.md s3 | Delivered |
| B79 | A (team) | Access and audit test results | tests/20_access_test.sql; tests/results/ | Delivered (24 tests) |
| B80 | D | Backup/restore log vs RTO | ops/backup_restore.sh | Tool delivered; you run, enter RTO |
| B81 | A (team) | Security design note | docs/security_design_note.md | Delivered |
| B82 | Team | Gate 2 sign-off | docs/gate2_checklist.md | You sign |

**Status legend.** Delivered = exists in this repo and was run in the build sandbox (PostgreSQL 16.x, smoke scale). You run / You measure = must be produced on your own PostgreSQL 17 laptop at 1M / 100K / 5M, because the docket rejects numbers that are not measured by the team.
