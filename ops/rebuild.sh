#!/usr/bin/env bash
# Rebuild the talentra database from scratch (run from repo root). Env: PGUSER (default postgres), PGHOST (default localhost)
set -euo pipefail
export PGUSER="${PGUSER:-postgres}"
DB="${DB:-talentra}"
dropdb --if-exists "$DB" && createdb -E UTF8 -T template0 "$DB"
psql -q -d "$DB" -v ON_ERROR_STOP=1 -f ddl/00_build_all.sql >/dev/null
echo "rebuild OK: $(psql -Atq -d "$DB" -c "select count(*) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname in ('public','analytics') and c.relkind in ('r','p') and not c.relispartition") tables"
