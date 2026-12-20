-- Q12 (data quality): duplicate candidates by dedupe_key.
SELECT dedupe_key, count(*) AS profiles, array_agg(id ORDER BY id) AS ids FROM candidate_profile
 WHERE dedupe_key IS NOT NULL AND deleted_at IS NULL GROUP BY dedupe_key HAVING count(*) > 1 ORDER BY 2 DESC, 1 LIMIT 50;
