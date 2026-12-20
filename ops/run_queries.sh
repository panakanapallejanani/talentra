#!/usr/bin/env bash
# Run q01..q12 with EXPLAIN (ANALYZE, BUFFERS) and save the plans to queries/plans/ (C7). Run from repo root on the seeded DB.
set -uo pipefail; export PGUSER="${PGUSER:-postgres}"; DB="${DB:-talentra}"
for f in queries/q*.sql; do
  b=$(basename "$f" .sql); out="queries/plans/$b.txt"
  # wrap the SELECT/transaction in EXPLAIN: transactional files already contain BEGIN..ROLLBACK, so EXPLAIN is injected before the main statement
  python3 - "$f" > /tmp/$b.explain.sql <<'PY'
import sys,re
t='\n'.join(l for l in open(sys.argv[1]).read().splitlines() if not l.startswith('--')); out=[]; done=False
for stmt in re.split(r'(?<=;)\s*\n', t):
    s=stmt.strip()
    if not s: continue
    u=s.upper()
    if not done and (u.startswith('SELECT') or u.startswith('WITH')) and 'SET_CONFIG' not in u and 'SET LOCAL' not in u:
        out.append('EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) '+s); done=True
    else: out.append(s)
print('\n'.join(l for l in out if not l.startswith('--')))
PY
  psql -q -d "$DB" -f /tmp/$b.explain.sql > "$out" 2>&1; echo "$b -> $(grep -m1 'Execution Time' "$out" || echo 'see file')"
done
