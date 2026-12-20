# Member D: Data, Scale, Resilience (Notifications and community, Analytics, seed generator, performance, backup)
Backlog: B48, B49, B51, B52, B54, B55, B57, B58, B60-B64, B66, B69, B70, B73, B74, B77, B80.
Owns: notifications / community (11 tables), analytics (8 tables, schema `analytics`) = 19 tables; seed generator, partitions, performance baseline, extrapolation, backup / restore.

| Step | When | Do this | Command / file | Output |
|---|---|---|---|---|
| D1 | Day 1, 0-1.5 h | Shared start-up; repo skeleton for `/seed`; generator stack Python 3 + numpy + psycopg (COPY) | `pip install numpy "psycopg[binary]"` | seed skeleton |
| D2 | Day 1, 1.5-4 h | `11_notify.sql`: preferences, alerts, notification (unique idempotency ref), `notification_delivery` RANGE by day with PK incl. `status_at`, community, tickets, FAQs (text via `ui_label_key`), referral and share events | spec module `notify` | `11_notify.sql` |
| D3 | Day 1, 4-6.5 h | `12_analytics.sql` in schema `analytics`: SCD2 dimensions, facts, aggregate and refresh rule; KPI map | spec module `analytics`; `docs/kpi_map.md` | `12_analytics.sql`, KPI map |
| D4 | Day 1, 6.5-8 h | Collect generator rules from A, B, C; write the data model contract; start with master data and users | `docs/seed_rules.md` | generator config |
| D5 | Day 1 evening | Cross-review C and B modules; rebuild; tag `schema-v1`; create partitions: monthly event tables, daily deliveries, 64 hash partitions (created by DDL; `sp_maintain_partitions()` adds future ones) | `SELECT sp_maintain_partitions();` | partition scripts |
| D6 | Day 2, 0-3 h | Run the generator at 1M / 100K / 5M: COPY without secondary indexes, then indexes + ANALYZE; duplicates, multilingual names, NULL optionals, overlap and device-limit attempts | `./ops/rebuild.sh && python3 seed/generate.py --scale 1.0` (superuser; ~ expect tens of minutes; test first with `--scale 0.01`) | seeded database |
| D7 | Day 2, 3-3.5 h | Seed validation report: sentinels, currency, orphans, duplicate rate, enum coverage, domain lengths | `psql -d talentra -f tests/50_seed_validation.sql > docs/perf/seed_validation_report.txt` | validation report |
| D8 | Day 2, 3.5-5 h | Baseline: record hardware, PG 17 settings, dataset size, query text; 30 runs after 3 warm-ups; p50/p95/p99 for the top ten | `python3 ops/perf.py baseline --label sb1x` | baseline report |
| D9 | Day 2, 5-6 h | Extrapolation: set `shared_buffers` to 0.1x, restart, rerun baseline with label `sb01x`, restore setting; project to 10M / 100M; name the query that degrades first and why | `python3 ops/perf.py baseline --label sb01x; python3 ops/perf.py extrapolate --base sb1x --small sb01x --ssd-ms <yours>` | extrapolation report |
| D10 | Day 2, 6-7 h | Backup and restore: `pg_basebackup` and `pg_dump -Fd -j8`; restore into a fresh database; time it; compare with RTO (docket s10); counts + Q3 | `RTO_MIN=<docket value> ./ops/backup_restore.sh` | backup/restore log |
| D11 | Day 2, 7-8 h | Close: one index per your modules before/after (notification delivery status, BRIN on facts); PII notes for notifications and community; rehearse | `python3 ops/perf.py index-ab` | signed checklist |

## Definition of done
- [ ] Seed load at 1M / 100K / 5M with the stated distributions and quality problems: `tests/50_seed_validation.sql` sections 4-7.
- [ ] Every projection is based on a measured laptop number: `docs/perf/baseline_*.json`.
- [ ] Restore completed and timed; row counts match: `docs/perf/backup_restore_log.md`.
- [ ] `notification_delivery` and event tables partitioned, naming pattern stated: `<table>_pYYYYMMDD` / `_pYYYYMM` / `_pNN`.
- [ ] Analytics dimensions carry SCD2 keys (`valid_from`, `valid_to`, `is_current`, exclusion on validity) and the aggregate refresh rule is written (`docs/decisions.md` D12).

## Defend at the panel
Seed realism (distributions, duplicate rate, scripts, attempts counted); measurement method (30 runs after 3 warm-ups, percentiles, settings recorded); extrapolation model (index growth, cache-miss fraction measured at 0.1x shared_buffers, plan flips re-check) and the first query to degrade (hypothesis: Q1 bitmap heap scans, then Q4 partition fan-out: confirm with your numbers); backup/restore result vs RTO.
