# Gate 2 checklist (B82) - tick when the evidence file exists and was produced on YOUR PostgreSQL 17 laptop
| Item | Owner | Evidence | Done |
|---|---|---|---|
| Full rebuild from empty database succeeds | All | `./ops/rebuild.sh` prints "rebuild OK: 116 tables" | [ ] |
| Data dictionary complete: type, nullability, class, justification | All | `docs/data_dictionary.csv` (1,060 rows, generated) | [ ] |
| Compliance table for 10 rule groups + reserved-word check | B (collect) | `docs/compliance_table.md`, `tests/results/30_reserved_words.txt` | [ ] |
| Integration boundary table complete | B | `docs/integration_boundaries.md` | [ ] |
| Competitor comparison (Naukri, Monster, LinkedIn), verified live | B | `docs/competitor_comparison.md` | [ ] |
| Gig justification document | C | `docs/gig_justification.md` | [ ] |
| Seeded database at 1M / 100K / 5M + validation report | D | `docs/perf/seed_log.txt`, `docs/perf/seed_validation_report.txt` | [ ] |
| 12 queries with plans; top ten baseline p50/p95/p99 | C, D | `queries/plans/`, `docs/perf/baseline_sb1x.md` | [ ] |
| One index per module with before/after | All | `docs/perf/index_before_after.md` + justification text | [ ] |
| Extrapolation, with the query that degrades first | D | `docs/perf/extrapolation.md` | [ ] |
| Access and audit test results | A | `tests/results/20_access_test.txt`, concurrency run | [ ] |
| PII notes per module + threat model + security design note | A (collect) | `docs/security_design_note.md` | [ ] |
| Backup and restore log against the RTO | D | `docs/perf/backup_restore_log.md` | [ ] |
| Deviation register and "what we did not finish" stated | All | `docs/decisions.md`; `docs/security_design_note.md` s5 | [ ] |
