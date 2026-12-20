# Backup and restore runbook (Member D, B80)
1. Logical: `ops/backup_restore.sh` (pg_dump -Fd -j8 -> pg_restore -j8 into `talentra_restore`; compares row counts and runs Q3). Set `RTO_MIN` to the RTO in docket section 10.
2. Physical + PITR: `postgresql.conf`: `wal_level = replica`, `archive_mode = on`, `archive_command = 'cp %p /backup/wal/%f'`; base backup: `pg_basebackup -D /backup/base -Fp -X stream -P`; restore: copy base to a new data directory, set `restore_command` and `recovery_target_time`, create `recovery.signal`, start. Time it and compare with the RTO.
3. After restore: row counts per table, Q3, `tests/50_seed_validation.sql` section 1 (orphans), roles and grants exist (roles are cluster-wide: `pg_dumpall --roles-only` if restoring to another cluster).
Record: backup size, backup time, restore time, RTO verdict in `docs/perf/backup_restore_log.md` (generated).
