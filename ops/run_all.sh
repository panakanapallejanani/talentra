#!/usr/bin/env bash
# Usage (repo root):  ./ops/run_all.sh tests     rebuild + fixture + rule/access/reserved/enum tests, results in tests/results/
#                     ./ops/run_all.sh seed [scale]   rebuild + seed + validation report + queries with plans  (default scale 1.0; try 0.01 first)
#                     ./ops/run_all.sh perf      baseline + one-index before/after on the seeded database
# Env: PGUSER (default postgres), PGHOST, DB (default talentra), TALENTRA_DSN for python ("dbname=talentra user=postgres host=localhost")
set -euo pipefail; export PGUSER="${PGUSER:-postgres}"; DB="${DB:-talentra}"; export TALENTRA_DSN="${TALENTRA_DSN:-dbname=$DB user=$PGUSER}"
mkdir -p tests/results docs/perf
case "${1:-tests}" in
  tests)
    ./ops/rebuild.sh
    psql -q -d "$DB" -v ON_ERROR_STOP=1 -f tests/00_fixture.sql > /dev/null
    psql -q -d "$DB" -f tests/10_rules_test.sql        | tee tests/results/10_rules_test.txt
    psql -q -d "$DB" -f tests/20_access_test.sql       | tee tests/results/20_access_test.txt
    psql -q -d "$DB" -f tests/30_reserved_words.sql    | tee tests/results/30_reserved_words.txt
    psql -q -d "$DB" -f tests/40_enum_domains.sql 2>&1 | tee tests/results/40_enum_domains.txt
    grep -E "failed|FAIL" tests/results/10_rules_test.txt tests/results/20_access_test.txt | grep -v "failed *$" || true ;;
  seed)
    ./ops/rebuild.sh
    python3 -u seed/generate.py --scale "${2:-1.0}" | tee docs/perf/seed_log.txt
    psql -q -d "$DB" -f tests/50_seed_validation.sql > docs/perf/seed_validation_report.txt 2>&1; echo "validation report: docs/perf/seed_validation_report.txt"
    ./ops/run_queries.sh ;;
  perf)
    python3 ops/perf.py baseline --label sb1x
    python3 ops/perf.py index-ab ;;
  *) echo "usage: $0 tests | seed [scale] | perf"; exit 1 ;;
esac
