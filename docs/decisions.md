<<<<<<< HEAD
# docs/decisions.md - conventions, decisions, deviations (what, why, who)

## 1. Conventions (agreed in the shared start-up, Part 1 of the execution plan)
| Topic | Decision | Reason |
|---|---|---|
| Engine | **PostgreSQL 17** (all four members on 17.x) | exclusion constraints (btree_gist), row-level security, declarative partitioning, partial/expression indexes, JSONB, `SELECT ... FOR UPDATE`. MySQL cannot express exclusion constraints or RLS in the database. |
| Naming | snake_case, singular tables, PK `id`, FK `<referenced_table>_id`, `idx_<table>_<column>`, `uq_<table>_<column>`, `ck_`, `ex_` (exclusion), `fk_`, `trg_`, `fn_` (functions), `sp_` (procedures), `v_` views, `an_` analytics, partitions `<table>_p<yyyymm>` / `<table>_p<yyyymmdd>` / `<table>_pNN` (hash) | rule groups 1 and 8 |
| Keys | `id bigint GENERATED ALWAYS AS IDENTITY` on every table; natural keys (email, gateway reference, idempotency key, legacy ref, tax-id HMAC) are UNIQUE | UUID rejected: 16-byte keys hurt the 100M-row application indexes; opaque public ids can be added later |
| Audit columns | `created_at, created_by` everywhere; `updated_at, updated_by` on soft and reference tables (kept by `fn_touch_updated`); `deleted_at` on soft-delete tables | rule group 4; `created_by/updated_by` default to `fn_current_user_id()` (session `app.user_id`, else service user 1) |
| Enumerations | `enum_type` + `enum_value` + `master_label`; every enum column is `<name>_enum_value_id bigint FK`; `tests/40_enum_domains.sql` verifies each column only holds codes of its own enum type | rule group 3 (no free-text enumerations) |
| Money | `numeric(14,2)` + `currency_id` in the same table (wallet ledger uses the wallet currency, enforced by trigger) | rule group 3 |
| Time | `timestamptz` (stored as UTC), dates as `date` | |
| Unknown values | NULL, never 0 / '' / 'NA'. Optional text columns carry `CHECK (col <> '')`; salaries carry `CHECK (> 0)`; every nullable column has a justification in `docs/data_dictionary.*` | rule group 5 |
| Delete rule | soft delete for people and business objects; hard delete for reference data; append-only (trigger + REVOKE) for logs and ledgers; right-to-erasure by anonymisation job | |
| Gig | gigs share `job_requirement` (posting side); gig worker profile, gig application, assignment are separate (decision G1, `docs/gig_justification.md`) | |
| File order | 01_roles_ext, 02_master, 03_admin, 04_profile, 05_org, 06_jobs, 07_gig, 08_licence, 09_sourcing, 10_money, 11_notify, 12_analytics, 13_security, 14_late_fks | cross-module FKs and all `created_by/updated_by` FKs are emitted last by the generator into 14_late_fks.sql |
| Branching | one branch per member per module; merge to main only if the full rebuild AND `ops/run_all.sh tests` pass | |
| Generator | DDL is generated from `tools/spec.py` by `tools/gen_ddl.py`. **Edit the spec, regenerate, commit both.** Never hand-edit `ddl/02..12` or `14` | one source of truth for DDL, data dictionary, enum list and enum-column map |

## 2. Corrections to the planning PDFs (found while building; all recorded here)
1. **PostgreSQL version.** `Talentra_Database_Design_Approach.pdf` says PostgreSQL 16 (sections 1, 14) while the execution plan and the request say 17. Everything here targets 17. (The sandbox that validated these scripts only had 16.x; no 17-only feature is used, so the scripts are valid on 17. Re-run `ops/run_all.sh` on your 17.x.)
2. **Column typed `boolean (explicit)` in the dictionary** for `master_label.master_id`, `audit_event.entity_id`, `subscription.licence_scope_id`, `an_dim_job.job_requirement_id`, `an_dim_candidate.candidate_profile_id`, `an_dim_organisation.organisation_id` is a typo for a numeric id. Built as `bigint`.
3. **Phone / tax id.** The dictionary lists `e164_number varchar(16)` as "encrypted" with a regex CHECK on the plaintext; ciphertext cannot satisfy that. Built as `bytea` ciphertext + `e164_hmac` blind index, regex enforced on plaintext in `sp_add_phone` (deviation D10). Same for `organisation_identifier` (`sp_add_org_identifier`).
4. **Module owners.** The approach PDF assigns Notifications to Member C; the execution plan assigns it (and Analytics) to **Member D**. The execution plan wins.
5. **Docket sections 8 (KPIs) and 10 (RTO) were not in the extract.** Assumed KPIs are in `docs/kpi_map.md`; the RTO is a parameter (`RTO_MIN`, default 60) in `ops/backup_restore.sh`. Replace both with the real values from your copy of the docket.
6. **Candidate/employer interplay.** `app_user.account_id` is NULL for candidates (no commercial account). The `candidate` role is implied by `user_type`; no `user_role` row is written per candidate (avoids 1M rows in an exclusion-indexed table).

## 3. Deviation register (rule: record deviation, reason, risk)
| ID | Deviation | Reason | Risk | Mitigation |
|---|---|---|---|---|
| D2 | Role-prefixed FK names (`posted_by_app_user_id`, `blocker_app_user_id`) | several FKs to one parent | tooling that infers joins from names | enforced FKs + dictionary |
| D3 | Polymorphic refs: `master_label(master_table_code, master_id)`, `audit_event(entity_table_code, entity_id)` | one label / audit table instead of dozens | orphans | `fn_check_master_labels()`, nightly orphan check |
| D4 | `an_*` tables hold business keys without FK to OLTP | decoupled loads | dangling keys | ETL reconciliation counts; `sp_run_analytics_etl` |
| D5 | No `updated_*` on append-only tables | an update would break immutability | none | documented |
| D8 | Composite PK `(partition key, id)` on partitioned tables (`application`, `audit_event`, `login_attempt`, `profile_view_event`, `candidate_activity_log`, `notification_delivery`); children of `application` carry `job_requirement_id` + composite FK | PostgreSQL requires the partition key in every PK/unique | redundant column | `fn_copy_job_requirement_id()` trigger |
| D9 | `v_candidate_visible` / `v_support_candidate` run with owner rights (not SECURITY INVOKER) | base-table SELECT is revoked from employer/recruiter/consultant; the view filters by `app.user_id` and blocks | view must never be granted to roles that should not search | `security_barrier`, only 4 grants, tested in `tests/20_access_test.sql` |
| D10 | Sensitive columns stored as ciphertext (pgcrypto AES-256-CBC with random IV) + HMAC-SHA256 blind index | encryption + equality lookup + uniqueness | key handling | production: KMS data key in the app (AES-256-GCM); laptop: `app.enc_key`, `app.hmac_key` session settings |
| D11 | Subscription exclusion applies to non-deleted rows (`WHERE deleted_at IS NULL`) and includes cancelled periods | a cancelled period must be shortened (`ends_on`) to free the dates | none | documented |
| D12 | Analytics aggregate refreshed by nightly **upsert of the trailing N days** (`sp_refresh_an_agg_daily_funnel`), not table swap | swap would drop the audit-column FKs and needs exclusive locks | recompute window must cover late-arriving facts | N = 7 default, NULL = full rebuild |
| D13 | Hash-chain on `audit_event` is written by trigger for live inserts; bulk seed loads bypass triggers | 5M-row loads must be fast | seeded rows have no chain | chain verified only for post-seed rows |
| T3 | Tier 3 (salary benchmarks, company ratings, trending, dashboards, feature flags) not modelled | two-day scope | lower coverage score | extension path: separate `tier3` module, no core change |
| SUB | Sub-roles inside an employer (out of scope in the docket) | docket | | extension: `organisation_team`, `organisation_member_role(team_id, app_user_id, role_id)`; RLS on `job_requirement.organisation_team_id`; `user_role.scope_organisation_id` already scopes roles; roles and permissions are data, so no existing column changes |
=======
# Talentra - Database Design Decisions

## 1. Project Overview

- Project: Talentra Database Design Hackathon
- Database: PostgreSQL 17
- Team size: 4 members
- Modules: 11
- Planned tables: 116
- Status: Initial design, pending team review

## 2. Database Selection

PostgreSQL 17 is selected because it supports:

- Row-level security
- Exclusion constraints
- Declarative partitioning
- Partial and unique indexes
- Transactional locking
- JSONB data types
- Multilingual UTF-8 data

## 3. Naming Conventions

- Table names: singular snake_case
- Column names: snake_case
- Primary key: id
- Foreign key: referenced_table_id
- Index: idx_table_column
- Unique constraint: uq_table_column
- Views: v_
- Materialized views: mv_
- Analytics tables: an_

## 4. Primary and Foreign Keys

- Use BIGINT GENERATED ALWAYS AS IDENTITY.
- Enforce natural key uniqueness.
- Define foreign key constraints explicitly.
- Partitioned table keys must include the partition key.
- Cross-module dependencies are resolved in 14_late_fks.sql where necessary.

## 5. Standard Data Types

- Monetary values: NUMERIC(14,2)
- Currency: currency_id
- Date: DATE
- Timestamp: TIMESTAMPTZ
- Timezone: UTC
- Boolean: BOOLEAN
- Unknown values: NULL
- Enumerations: enum_type and enum_value
- Translated master labels: master_label

## 6. Audit Columns

Standard business tables:

- created_at
- created_by
- updated_at
- updated_by

Soft-deleted tables additionally contain:

- deleted_at

Append-only tables contain creation audit fields only.

## 7. Deletion Strategy

- Soft delete: users and business entities
- Hard delete: reference data, subject to constraints
- Append-only: audit logs and financial ledgers
- Financial corrections must create new entries.

## 8. Security

- Role-based access control
- PostgreSQL row-level security
- Password hashing
- Sensitive data encryption and masking
- Audit logging
- Least-privilege database access

## 9. Gig Marketplace Decision

Use job_requirement as the shared posting entity.

Gig-specific requirements, worker profiles,
applications and assignments use separate tables.

## 10. Scalability

Target production scale:

- 10 million candidate profiles
- 1 million job requirements
- 100 million applications

Hackathon testing scale:

- 1 million candidate profiles
- 100,000 job requirements
- 5 million applications

Application partitioning:

- HASH partitioning by job_requirement_id
- 64 partitions

Event tables use range partitioning.

## 11. Analytics

- Separate schema: analytics
- Star schema architecture
- Dimension and fact tables
- Aggregated reporting tables

## 12. Git Workflow

- main is the shared integration branch.
- Each member owns their assigned module files.
- Use one development branch per member per module.
- Review changes before merging.
- Validate database rebuilds before implementation merges.
- Never commit passwords or generated datasets.

## 13. Team Ownership

Member A: Foundations and Security
Member B: Profile, Organisation and Sourcing
Member C: Jobs, Gig and Money
Member D: Data, Scale and Resilience

## 14. Decision Review

All members must review the shared conventions.
Changes must be documented with reasons and owners.
>>>>>>> c08bd340b515d8f5dce8d8280a50d4b6ede000f7
