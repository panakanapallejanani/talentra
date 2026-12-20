#!/usr/bin/env bash
# Backup + restore drill (Member D, B80). Records size, backup time, restore time, row counts and Q3 after restore.
# Compare the restore time with the RTO in docket section 10 (the RTO value was NOT in the extract we received: enter yours as RTO_MIN).
set -euo pipefail; export PGUSER="${PGUSER:-postgres}"; DB="${DB:-talentra}"; RTO_MIN="${RTO_MIN:-60}"
OUT="${OUT:-/tmp/talentra_backup}"; LOG=docs/perf/backup_restore_log.md; rm -rf "$OUT"; mkdir -p "$OUT" docs/perf
t(){ date +%s.%N; }
cnt(){ psql -Atq -d "$1" -c "select 'candidate_profile='||(select count(*) from candidate_profile)||' application='||(select count(*) from application)||' job_requirement='||(select count(*) from job_requirement)||' wallet_ledger_entry='||(select count(*) from wallet_ledger_entry)||' audit_event='||(select count(*) from audit_event)"; }
SRC=$(cnt "$DB"); echo "source counts: $SRC"
S=$(t); pg_dump -Fd -j8 -f "$OUT/dump" "$DB"; E=$(t); BK=$(echo "$E - $S" | bc)
SIZE=$(du -sh "$OUT/dump" | cut -f1)
dropdb --if-exists talentra_restore; createdb -E UTF8 -T template0 talentra_restore
S=$(t); pg_restore -j8 -d talentra_restore "$OUT/dump"; E=$(t); RS=$(echo "$E - $S" | bc)
DST=$(cnt talentra_restore)
Q3=$(psql -Atq -d talentra_restore -c "select count(*) from app_user u join credential c on c.app_user_id=u.id where u.email='cand1@mail.test'")
OK=$([ "$SRC" = "$DST" ] && echo MATCH || echo MISMATCH)
RS_MIN=$(echo "scale=2; $RS / 60" | bc); WITHIN=$(echo "$RS_MIN <= $RTO_MIN" | bc)
cat > "$LOG" <<MD
# Backup and restore log
- Method (logical): pg_dump -Fd -j8, restore with pg_restore -j8 into a fresh database. Physical: pg_basebackup -D <dir> -Fp -X stream -P (+ WAL archive for PITR), see docs/runbook_backup.md.
- Backup size: $SIZE   Backup time: ${BK} s   Restore time: ${RS} s (${RS_MIN} min)
- RTO (docket section 10, your value): ${RTO_MIN} min -> restore within RTO: $([ "$WITHIN" = 1 ] && echo YES || echo NO)
- Row counts source:  $SRC
- Row counts restored: $DST  -> $OK
- Q3 (login lookup) after restore returns $Q3 row(s)
MD
cat "$LOG"
