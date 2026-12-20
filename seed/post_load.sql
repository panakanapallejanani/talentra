-- seed/post_load.sql | recreate the indexes dropped by pre_load.sql (unique ones also validate the loaded data)
DO $$ DECLARE r record; BEGIN
  FOR r IN SELECT indexname, def FROM seed_index_defs ORDER BY indexname LOOP EXECUTE r.def; END LOOP;
END $$;
DROP TABLE seed_index_defs;
