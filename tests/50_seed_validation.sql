-- tests/50_seed_validation.sql | Member D | seed validation report (B66): FK orphans, sentinels, money/currency, duplicates, enum coverage, domain lengths
SET app.enc_key = 'seed-enc-key'; SET app.hmac_key = 'seed-hmac-key';
\pset footer off
\echo '== 1. Orphan check: every FK constraint, anti-join (COPY ran with FK triggers off) =='
CREATE TEMP TABLE orphan_report (fk text, tbl text, orphans bigint);
DO $$ DECLARE r record; cols_c text; cols_p text; cond text; n bigint;
BEGIN
  FOR r IN SELECT c.oid, c.conname, c.conrelid::regclass AS tbl, c.confrelid::regclass AS ref, c.conkey, c.confkey, c.conrelid, c.confrelid AS refid
             FROM pg_constraint c WHERE c.contype = 'f' AND c.conparentid = 0 AND c.connamespace IN ('public'::regnamespace, 'analytics'::regnamespace)
  LOOP
    SELECT string_agg(format('c.%I = p.%I', a1.attname, a2.attname), ' AND ' ORDER BY k.i),
           string_agg(format('c.%I IS NOT NULL', a1.attname), ' AND ' ORDER BY k.i)
      INTO cond, cols_c
      FROM unnest(r.conkey, r.confkey) WITH ORDINALITY k(ck, fk, i)
      JOIN pg_attribute a1 ON a1.attrelid = r.conrelid AND a1.attnum = k.ck JOIN pg_attribute a2 ON a2.attrelid = r.refid AND a2.attnum = k.fk;
    EXECUTE format('SELECT count(*) FROM %s c WHERE %s AND NOT EXISTS (SELECT 1 FROM %s p WHERE %s)', r.tbl, cols_c, r.ref, cond) INTO n;
    INSERT INTO orphan_report VALUES (r.conname, r.tbl::text, n);
  END LOOP;
END $$;
SELECT count(*) AS fks_checked, count(*) FILTER (WHERE orphans > 0) AS fks_with_orphans, coalesce(sum(orphans), 0) AS orphan_rows FROM orphan_report;
SELECT * FROM orphan_report WHERE orphans > 0;

\echo '== 2. Sentinel check: NULL means missing, never 0 / empty string / NA =='
SELECT 'job_requirement.salary_min = 0' AS check, count(*) FROM job_requirement WHERE salary_min = 0
UNION ALL SELECT 'candidate_profile.expected_salary_min = 0', count(*) FROM candidate_profile WHERE expected_salary_min = 0
UNION ALL SELECT 'candidate_profile text fields empty/NA', count(*) FROM candidate_profile WHERE preferred_name IN ('', 'NA') OR summary IN ('', 'NA') OR headline IN ('', 'NA')
UNION ALL SELECT 'candidate_profile.total_experience_months = -1', count(*) FROM candidate_profile WHERE total_experience_months < 0
UNION ALL SELECT 'candidate_postal_code empty/NA', count(*) FROM candidate_address WHERE postal_code IN ('', 'NA', '000000')
UNION ALL SELECT 'salary disclosed but NULL salary', count(*) FROM candidate_profile cp JOIN enum_value e ON e.id = cp.salary_disclosure_enum_value_id WHERE e.code = 'disclosed' AND cp.expected_salary_min IS NULL
UNION ALL SELECT 'salary present but not disclosed', count(*) FROM candidate_profile cp JOIN enum_value e ON e.id = cp.salary_disclosure_enum_value_id WHERE e.code <> 'disclosed' AND cp.expected_salary_min IS NOT NULL;

\echo '== 3. Money has currency (companion currency column present and consistent) =='
SELECT 'job_requirement salary without currency' AS check, count(*) FROM job_requirement WHERE salary_min IS NOT NULL AND salary_currency_id IS NULL
UNION ALL SELECT 'wallet_ledger_entry currency <> wallet currency', count(*) FROM wallet_ledger_entry l JOIN wallet w ON w.id = l.wallet_id WHERE w.currency_id <> l.currency_id
UNION ALL SELECT 'wallet balance <> sum(ledger)', count(*) FROM wallet w WHERE w.balance <> coalesce((SELECT sum(amount) FROM wallet_ledger_entry l WHERE l.wallet_id = w.id), 0)
UNION ALL SELECT 'negative wallet balance', count(*) FROM wallet WHERE balance < 0
UNION ALL SELECT 'gig_earning_reference without currency', count(*) FROM gig_earning_reference WHERE currency_id IS NULL
UNION ALL SELECT 'corrections not exactly reversing original', count(*) FROM wallet_ledger_entry c JOIN wallet_ledger_entry o ON o.id = c.reverses_entry_id WHERE c.amount <> -o.amount OR c.wallet_id <> o.wallet_id;

\echo '== 4. Duplicate rate (target about 3 percent: rows sharing a dedupe_key) =='
SELECT count(*) AS profiles, sum(c) FILTER (WHERE c > 1) AS rows_in_duplicate_groups, round(100.0 * (sum(c) FILTER (WHERE c > 1) - count(*) FILTER (WHERE c > 1)) / sum(c), 2) AS duplicate_pct
  FROM (SELECT count(*) c FROM candidate_profile GROUP BY dedupe_key) t;

\echo '== 5. Enum coverage: enum codes never used by any seeded column =='
CREATE TEMP TABLE enum_map (tbl text, col text, enum_type text, sch text);
\copy enum_map FROM 'tests/enum_column_map.csv' CSV HEADER
CREATE TEMP TABLE enum_use (enum_type text, code text, uses bigint);
DO $$ DECLARE r record; BEGIN
  FOR r IN SELECT enum_type, array_agg(format('SELECT %I AS v FROM %I.%I', col, sch, tbl)) AS qs FROM enum_map GROUP BY enum_type LOOP
    EXECUTE format('INSERT INTO enum_use SELECT %L, ev.code, (SELECT count(*) FROM (%s) u WHERE u.v = ev.id) FROM enum_value ev JOIN enum_type et ON et.id = ev.enum_type_id WHERE et.code = %L', r.enum_type, array_to_string(r.qs, ' UNION ALL '), r.enum_type);
  END LOOP;
END $$;
SELECT count(*) AS enum_codes, count(*) FILTER (WHERE uses = 0) AS never_used FROM enum_use;
SELECT enum_type, string_agg(code, ', ') AS unused_codes FROM enum_use WHERE uses = 0 GROUP BY 1 ORDER BY 1;

\echo '== 6. Domain lengths (rule group 3): longest values vs declared limits =='
SELECT 'person name max chars' AS check, max(char_length(full_name)) AS observed, 150 AS limit FROM candidate_profile
UNION ALL SELECT 'email max chars', max(char_length(email)), 254 FROM app_user
UNION ALL SELECT 'email not lowercase', count(*), 0 FROM app_user WHERE email <> lower(email)
UNION ALL SELECT 'multilingual names (non-ASCII)', count(*), NULL FROM candidate_profile WHERE full_name ~ '[^\x01-\x7f]'
UNION ALL SELECT 'phone ciphertext decrypts to E.164 (sample 200)', count(*) FILTER (WHERE fn_decrypt_text(e164_number) ~ '^\+[1-9][0-9]{6,14}$'), 200 FROM (SELECT e164_number FROM candidate_phone LIMIT 200) s;

\echo '== 7. Distributions =='
SELECT 'applications' AS what, count(*) AS n FROM application UNION ALL SELECT 'candidates', count(*) FROM candidate_profile UNION ALL SELECT 'jobs', count(*) FROM job_requirement
UNION ALL SELECT 'skills per candidate (avg)', round(avg(c), 2) FROM (SELECT count(*) c FROM candidate_skill GROUP BY candidate_profile_id) s
UNION ALL SELECT 'applications per job (median)', percentile_disc(0.5) WITHIN GROUP (ORDER BY c) FROM (SELECT count(*) c FROM application GROUP BY job_requirement_id) s
UNION ALL SELECT 'applications per job (max)', max(c) FROM (SELECT count(*) c FROM application GROUP BY job_requirement_id) s
UNION ALL SELECT 'salary disclosed %', round(100.0 * count(*) FILTER (WHERE expected_salary_min IS NOT NULL) / count(*), 1) FROM candidate_profile
UNION ALL SELECT 'NULL optional (preferred_name) %', round(100.0 * count(*) FILTER (WHERE preferred_name IS NULL) / count(*), 1) FROM candidate_profile;
SELECT e.code AS application_status, count(*) AS n, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct FROM application a JOIN enum_value e ON e.id = a.current_status_enum_value_id GROUP BY 1 ORDER BY 2 DESC;
\echo '== 8. Attempts that MUST be rejected (from seed/seed_attempts.json) =='
