# Member B: Profile, Organisation, Sourcing (integration lead)
Backlog: B4-B23 (with team), B25, B28, B31, B34, B37, B40, B43, B46, B60, B63, B68, B72, B76, B49 support, reserved-word check, integration table.
Owns: profile (20 tables), organisation and account (7), sourcing (5) = 32 tables; integration boundary table, competitor comparison, reserved-word check.

| Step | When | Do this | Command / file | Output |
|---|---|---|---|---|
| B1 | Day 1, 0-1.5 h | Shared start-up; take the competitor template, list Naukri / Monster / LinkedIn elements | `docs/competitor_comparison.md` (draft is there: verify it live) | competitor draft |
| B2 | Day 1, 1.5-3 h | While A finishes master data: Profile entities and relationships on paper; share for validation (B4-B9) | `docs/er_diagrams.md` | Profile ER |
| B3 | Day 1, 3-5.5 h | `04_profile.sql` once `app_user` and master are pushed: salary NULL = not disclosed + `salary_disclosure`; phone E.164 + country (ciphertext + HMAC); `CHECK ended_on >= started_on`; one primary resume/phone (partial unique); `dedupe_key` | spec module `profile` | `04_profile.sql` |
| B4 | Day 1, 5.5-6.5 h | Organisation: `account`, `organisation` hierarchy, locations, `organisation_identifier` (ciphertext + HMAC unique), `organisation_recruiter_map` effective dated with EXCLUDE. Tell A the exact column names (RLS) | spec module `org` | `05_org.sql` |
| B5 | Day 1, 6.5-8 h | Sourcing: `sourcing_request` composite FK to `job_requirement(id, is_open_to_consultants)` + CHECK true (needs C's column), `sourcing_decision` append-only, shortlist entries, outreach batch/recipients with blocked-candidate trigger | spec module `sourcing` | `09_sourcing.sql` |
| B6 | Day 1 evening | Cross-review Member A's Administration and Licences against the ten rule groups; rebuild; tag `schema-v1` | | review notes |
| B7 | Day 2, 0-1 h | Reserved-word check over the whole schema (pattern 4.8); start the integration table (9 rows x 5 columns) | `psql -d talentra -f tests/30_reserved_words.sql` (expect 0 rows) | check output |
| B8 | Day 2, 1-3 h | Seed rules for Profile (1M, 3% duplicates, multilingual names, NULL optionals, Zipf skills), Organisation, Sourcing; module validation queries | `docs/seed_rules.md`, `tests/50_seed_validation.sql` | seed rules, validation SQL |
| B9 | Day 2, 3-5 h | Q1 candidate search is the most important query: work with C and D on its index; one index for your module with before/after | `queries/q01_candidate_search.sql`, `python3 ops/perf.py index-ab` (rows Organisation, Sourcing, Q1) | index justification |
| B10 | Day 2, 5-6.5 h | Finish integration table and competitor comparison (3 platforms, verified live); PII notes for Profile, Organisation, Sourcing | `docs/integration_boundaries.md`, `docs/competitor_comparison.md`, `docs/security_design_note.md` s2 | tables + PII notes |
| B11 | Day 2, 6.5-8 h | Close: compliance table input; rehearse consultant rule, recruiter mapping, phone/tax-ID protection | `docs/compliance_table.md` | signed checklist |

## Definition of done
- [ ] Profile, Organisation, Sourcing scripts rebuild without error: `./ops/rebuild.sh`.
- [ ] A consultant insert for a non-open job fails at the database: `tests/10_rules_test.sql` ("consultant sourcing_request for NON-open job fails", SQLSTATE 23503).
- [ ] Recruiter mapping cannot overlap for the same recruiter and organisation: test "recruiter mapping overlap rejected" (23P01).
- [ ] Reserved-word check passes: `tests/30_reserved_words.sql` returns 0 rows.
- [ ] Integration table has all nine boundaries: `docs/integration_boundaries.md`.
- [ ] Competitor table lists Naukri, Monster, LinkedIn with match / exceeds / falls short (verify live).

## Defend at the panel
Consultant rule via composite FK (and why `ON UPDATE RESTRICT` blocks un-opening a job that has requests); effective-dated recruiter mapping drives RLS; phone / tax id: ciphertext + HMAC blind index, national ID never stored; integration table; competitor gaps (endorsements, social graph, Tier 3).
