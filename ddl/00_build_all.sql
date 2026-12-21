-- ============================================================
-- TALENTRA DATABASE MASTER BUILD SCRIPT
-- ============================================================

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
