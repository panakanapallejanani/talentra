-- 00_build_all.sql | one \i line per module file, in dependency order. Run from the repo root:
--   psql -U postgres -d talentra -v ON_ERROR_STOP=1 -f ddl/00_build_all.sql
\set ON_ERROR_STOP on
\i ddl/01_roles_ext.sql
\i ddl/02_master.sql
\i ddl/03_admin.sql
\i ddl/04_profile.sql
\i ddl/05_org.sql
\i ddl/06_jobs.sql
\i ddl/07_gig.sql
\i ddl/08_licence.sql
\i ddl/09_sourcing.sql
\i ddl/10_money.sql
\i ddl/11_notify.sql
\i ddl/12_analytics.sql
\i ddl/13_security.sql
\i ddl/14_late_fks.sql
