-- tests/40_enum_domains.sql | checks that every *_enum_value_id column only holds codes of its intended enum_type (from tests/enum_column_map.csv)
CREATE TEMP TABLE enum_map (tbl text, col text, enum_type text, sch text);
\copy enum_map FROM 'tests/enum_column_map.csv' CSV HEADER
DO $$
DECLARE r record; bad bigint; total bigint := 0;
BEGIN
  FOR r IN SELECT * FROM enum_map LOOP
    EXECUTE format('SELECT count(*) FROM %I.%I t WHERE t.%I IS NOT NULL AND NOT EXISTS (SELECT 1 FROM enum_value ev JOIN enum_type et ON et.id = ev.enum_type_id WHERE ev.id = t.%I AND et.code = %L)', r.sch, r.tbl, r.col, r.col, r.enum_type) INTO bad;
    IF bad > 0 THEN RAISE WARNING 'ENUM DOMAIN VIOLATION: %.% has % rows outside enum_type %', r.tbl, r.col, bad, r.enum_type; END IF;
    total := total + bad;
  END LOOP;
  RAISE NOTICE 'enum domain check: % columns checked, % violating rows', (SELECT count(*) FROM enum_map), total;
END $$;
