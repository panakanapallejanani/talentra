# Member C: Jobs, Gig, Money (query set lead)
Backlog: B6, B7, B10, B11, B14-B23 (with team), B26, B29, B32, B35, B38, B41, B44, B47, B61, B65, B69 support, B73 (application partitioning).
Owns: jobs and applications (16 tables), gig (9), subscriptions / wallet / payments (9) = 34 tables; gig justification, 12 fixed queries, money rules.

| Step | When | Do this | Command / file | Output |
|---|---|---|---|---|
| C1 | Day 1, 0-1.5 h | Shared start-up; start the gig justification (shared posting, separate worker side) | `docs/gig_justification.md` | draft |
| C2 | Day 1, 1.5-3 h | Jobs ER; tell B the column `is_open_to_consultants` and `UQ(id, is_open_to_consultants)` | `docs/er_diagrams.md` | Jobs ER |
| C3 | Day 1, 3-5 h | `06_jobs.sql`: `job_requirement` (8 categories incl. gig), positions, questionnaire, `application` HASH(job_requirement_id) x 64 with PK incl. partition key, children carry `job_requirement_id`, status history, interview, offer; CHECKs salary / currency / vacancy | spec module `jobs` | `06_jobs.sql` |
| C4 | Day 1, 5-6.5 h | Gig: availability (tstzrange + EXCLUDE), `gig_request` 1:1 + category trigger, `gig_assignment` (unique handoff, EXCLUDE per worker), earnings (append-only, unique external event), lists, ratings 1..5 | spec module `gig` | `07_gig.sql` |
| C5 | Day 1, 6.5-8 h | Money: plan, entitlements, subscription EXCLUDE (scope, period), wallet, ledger (append-only, signed, `reverses_entry_id`, UNIQUE idempotency, balance by trigger), payment_order (token only), invoice, refund, download event. Push the ledger first (B needs it) | spec module `money` | `10_money.sql` |
| C6 | Day 1 evening | Cross-review D's modules and B's Sourcing FKs; rebuild; tag `schema-v1` | | review notes |
| C7 | Day 2, 0-2 h | The 12 queries with plans on seeded data once D has loaded it | `./ops/run_queries.sh` -> `queries/plans/` | q01..q12 + plans |
| C8 | Day 2, 2-3 h | Seed rules: applications per job log-normal (median 20), funnel, gig overlap attempts (rejected and counted), subscription overlaps, refunds and corrections | `docs/seed_rules.md` | seed rules |
| C9 | Day 2, 3-5 h | One index per module: ledger by wallet and time, application pipeline index; partitioning note | `python3 ops/perf.py index-ab`; `docs/decisions.md` D8 | index justification, partition note |
| C10 | Day 2, 5-6.5 h | Complete gig justification; PII notes for payment references (token only); module validation | `docs/gig_justification.md`, `tests/50_seed_validation.sql` s3 | gig doc, PII notes |
| C11 | Day 2, 6.5-8 h | Close: rehearse gig decision, partitioning, append-only ledger, non-overlapping subscriptions | | signed checklist |

## Definition of done
- [ ] All eight job categories storable without schema change: `enum_value` rows for `job_category`.
- [ ] Overlapping gig windows and overlapping subscription periods rejected by the database: tests "second overlapping assignment ... rejected", "overlapping subscription periods rejected" (23P01); seeded attempts counted in `seed/seed_attempts.json`.
- [ ] No UPDATE/DELETE on `wallet_ledger_entry`, `refund`, `profile_download_event`: tests (23000) and REVOKE.
- [ ] Duplicate application for same job and candidate rejected (23505).
- [ ] 12 queries saved with plans; top ten reviewed: `queries/plans/`.
- [ ] Gig justification complete: `docs/gig_justification.md`.

## Defend at the panel
Gig shared-vs-separate trade-offs (reporting, integrity, future change); why HASH(job_requirement_id) x 64 (pruning for job-centric queries, even spread) and the cost for candidate-side Q4 (64-partition fan-out, mitigated by covering index `idx_application_candidate_applied`; if measured first to degrade, add `application_by_candidate` projection); ledger rules (signed, idempotent, full-reversal corrections, balance trigger, overdraft CHECK); `ex_subscription_period`.
