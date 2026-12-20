#!/usr/bin/env bash
# Device limit under 50 concurrent logins (Member A, B45): expect <= max_devices_per_user active sessions and device_limit rows in login_attempt + audit_event.
set -euo pipefail; export PGUSER="${PGUSER:-postgres}"; DB="${DB:-talentra}"
VARS=$(psql -Atq -d "$DB" -F' ' -c "select (select max(id) from licence), (select id from app_user where email='conc.user@t.test'), (select min(id) from device where device_fingerprint='conc-fp-1')")
IFS=' ' read -r LIC USR DEV <<<"$(echo "$VARS" | tr '|' ' ')"
echo "licence=$LIC user=$USR first_device=$DEV"
pgbench -n -c 50 -j 8 -T 10 -D licence_id=$LIC -D user_id=$USR -D first_device=$DEV -f tests/pgbench_device_limit.sql "$DB" | grep -E "number of transactions|tps|failed"
psql -d "$DB" -c "select count(*) as active_sessions, max(m.max_devices_per_user) as device_limit from user_session s join licence m on m.id = s.licence_id where s.app_user_id = $USR and s.ended_at is null" \
              -c "select e.code as outcome, count(*) from login_attempt l join enum_value e on e.id = l.outcome_enum_value_id where l.app_user_id = $USR group by 1 order by 2 desc" \
              -c "select count(*) as device_limit_audit_rows from audit_event where action_enum_value_id = fn_enum_id('audit_action','device_limit_exceeded') and actor_app_user_id = $USR"
