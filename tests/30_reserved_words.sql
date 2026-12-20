-- tests/30_reserved_words.sql | Member B | reserved-word check (pattern 4.8). Expect zero rows from both queries.
SELECT table_schema, table_name, column_name AS reserved_column FROM information_schema.columns
 WHERE table_schema IN ('public','analytics') AND column_name IN (SELECT word FROM pg_get_keywords() WHERE catcode IN ('R','T'));
SELECT n.nspname, c.relname AS reserved_relation FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname IN ('public','analytics') AND c.relkind IN ('r','p','v') AND c.relname IN (SELECT word FROM pg_get_keywords() WHERE catcode IN ('R','T'));
-- Non-reserved but sensitive words that were deliberately kept (justified): role, plan, offer, period, value.
SELECT 'justified non-reserved' AS note, word, catdesc FROM pg_get_keywords() WHERE word IN ('role','plan','offer','period','value','permission','validity') ORDER BY word;
