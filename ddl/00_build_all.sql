<<<<<<< HEAD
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
=======
\set ON_ERROR_STOP on

\echo 'Starting Talentra database build...'

\ir 01_roles_ext.sql
\ir 02_master.sql
\ir 03_admin.sql
\ir 04_profile.sql
\ir 05_org.sql
\ir 06_jobs.sql
\ir 07_gig.sql
\ir 08_licence.sql
\ir 09_sourcing.sql
\ir 10_money.sql
\ir 11_notify.sql
\ir 12_analytics.sql
\ir 13_security.sql
\ir 14_late_fks.sql

\echo 'Talentra database build completed.'
>>>>>>> c08bd340b515d8f5dce8d8280a50d4b6ede000f7
