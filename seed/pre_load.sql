-- seed/pre_load.sql | drop non-constraint secondary indexes before the bulk COPY (definitions saved, recreated by post_load.sql)
CREATE TABLE IF NOT EXISTS seed_index_defs (indexname text PRIMARY KEY, schemaname text NOT NULL, def text NOT NULL);
INSERT INTO seed_index_defs (indexname, schemaname, def)
SELECT i.relname, n.nspname, replace(pg_get_indexdef(i.oid), ' ON ONLY ', ' ON ')
  FROM pg_index x JOIN pg_class i ON i.oid = x.indexrelid JOIN pg_class t ON t.oid = x.indrelid JOIN pg_namespace n ON n.oid = t.relnamespace
 WHERE n.nspname IN ('public', 'analytics') AND NOT i.relispartition AND t.relname <> 'seed_index_defs' AND NOT x.indisprimary
   AND NOT EXISTS (SELECT 1 FROM pg_constraint c WHERE c.conindid = i.oid)
ON CONFLICT DO NOTHING;
DO $$ DECLARE r record; BEGIN
  FOR r IN SELECT schemaname, indexname FROM seed_index_defs LOOP EXECUTE format('DROP INDEX IF EXISTS %I.%I', r.schemaname, r.indexname); END LOOP;
END $$;
