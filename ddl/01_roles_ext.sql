-- 01_roles_ext.sql | Member A | extensions, analytics schema, database roles, shared helper functions
-- PostgreSQL 17

CREATE EXTENSION IF NOT EXISTS btree_gist;   -- exclusion constraints on (key =, range &&)
CREATE EXTENSION IF NOT EXISTS pg_trgm;      -- trigram text search
CREATE EXTENSION IF NOT EXISTS pgcrypto;     -- encryption helpers (laptop fallback to KMS)
CREATE SCHEMA IF NOT EXISTS analytics;       -- analytics layer (an_ tables)

-- Roles are cluster-wide, so create only when missing. NOLOGIN: used for GRANTs; the pool does SET ROLE.
DO $$
DECLARE r text;
BEGIN
  FOREACH r IN ARRAY ARRAY['app_candidate','app_employer','app_recruiter','app_consultant','app_admin','retention_job']
  LOOP
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
      EXECUTE format('CREATE ROLE %I NOLOGIN', r);
    END IF;
  END LOOP;
END $$;

-- ---------- shared helper functions ----------

-- Acting user for audit columns / RLS. The access layer does: SET LOCAL app.user_id = '42';
-- Id 1 is the seeded service user (system jobs, seed loads).
CREATE FUNCTION fn_current_user_id() RETURNS bigint LANGUAGE sql STABLE AS
$$ SELECT COALESCE(NULLIF(current_setting('app.user_id', true), '')::bigint, 1) $$;

-- Keeps updated_at / updated_by honest on every soft-delete and reference table.
CREATE FUNCTION fn_touch_updated() RETURNS trigger LANGUAGE plpgsql AS
$$ BEGIN NEW.updated_at := now(); NEW.updated_by := fn_current_user_id(); RETURN NEW; END $$;

-- Append-only guard (pattern 4.3). Used on UPDATE, DELETE and TRUNCATE of ledgers, audit and event tables.
-- Corrections are new rows. Retention is done by DETACH / DROP PARTITION, never by DELETE.
CREATE FUNCTION fn_block_change() RETURNS trigger LANGUAGE plpgsql AS
$$ BEGIN RAISE EXCEPTION 'table % is append-only (% blocked)', TG_TABLE_NAME, TG_OP USING ERRCODE = 'integrity_constraint_violation'; END $$;

-- Range partitions named <table>_p<yyyymm> (month) or <table>_p<yyyymmdd> (day), plus a DEFAULT partition.
CREATE FUNCTION fn_create_partitions(p_table regclass, p_step text, p_start date, p_count int)
RETURNS int LANGUAGE plpgsql AS $$
DECLARE i int; d0 date; d1 date; pname text; made int := 0;
        base text := (SELECT relname FROM pg_class WHERE oid = p_table);
        sch  text := (SELECT nspname FROM pg_namespace n JOIN pg_class c ON c.relnamespace = n.oid WHERE c.oid = p_table);
BEGIN
  FOR i IN 0 .. p_count - 1 LOOP
    IF p_step = 'month' THEN
      d0 := (date_trunc('month', p_start) + make_interval(months => i))::date;
      d1 := (d0 + interval '1 month')::date;
      pname := base || '_p' || to_char(d0, 'YYYYMM');
    ELSE
      d0 := p_start + i; d1 := d0 + 1;
      pname := base || '_p' || to_char(d0, 'YYYYMMDD');
    END IF;
    IF to_regclass(format('%I.%I', sch, pname)) IS NULL THEN
      EXECUTE format('CREATE TABLE %I.%I PARTITION OF %s FOR VALUES FROM (%L) TO (%L)', sch, pname, p_table, d0, d1);
      made := made + 1;
    END IF;
  END LOOP;
  IF to_regclass(format('%I.%I', sch, base || '_p_default')) IS NULL THEN
    EXECUTE format('CREATE TABLE %I.%I PARTITION OF %s DEFAULT', sch, base || '_p_default', p_table);
  END IF;
  RETURN made;
END $$;

-- Nightly maintenance (pg_cron or OS cron): keep future partitions ready.
CREATE FUNCTION sp_maintain_partitions() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
  PERFORM fn_create_partitions('audit_event', 'month', current_date, 6);
  PERFORM fn_create_partitions('login_attempt', 'month', current_date, 6);
  PERFORM fn_create_partitions('profile_view_event', 'month', current_date, 6);
  PERFORM fn_create_partitions('candidate_activity_log', 'month', current_date, 6);
  PERFORM fn_create_partitions('notification_delivery', 'day', current_date, 21);
END $$;

-- Column encryption + blind index (pattern: Sensitive columns). KMS data key in production;
-- on laptops the key comes from session settings:  SET app.enc_key = '...'; SET app.hmac_key = '...';
CREATE FUNCTION fn_encrypt_text(p_plain text) RETURNS bytea LANGUAGE plpgsql VOLATILE AS $$
DECLARE iv bytea := gen_random_bytes(16);
BEGIN
  RETURN iv || encrypt_iv(convert_to(p_plain, 'utf8'), digest(current_setting('app.enc_key'), 'sha256'), iv, 'aes-cbc/pad:pkcs');
END $$;

CREATE FUNCTION fn_decrypt_text(p_cipher bytea) RETURNS text LANGUAGE sql VOLATILE AS $$
  SELECT convert_from(decrypt_iv(substring(p_cipher FROM 17), digest(current_setting('app.enc_key'), 'sha256'),
                                 substring(p_cipher FROM 1 FOR 16), 'aes-cbc/pad:pkcs'), 'utf8')
$$;

CREATE FUNCTION fn_blind_index(p_plain text) RETURNS bytea LANGUAGE sql STABLE AS $$
  SELECT hmac(convert_to(p_plain, 'utf8'), convert_to(current_setting('app.hmac_key'), 'utf8'), 'sha256')
$$;
