-- Q1 (functional, hot): candidate search by skill + city + experience range, ordered by last_active_at, page of 20. Most important query in the project.
SELECT cp.id, cp.full_name, cp.total_experience_months, cp.last_active_at
  FROM candidate_profile cp
 WHERE cp.deleted_at IS NULL AND cp.current_city_id = 1 AND cp.total_experience_months BETWEEN 24 AND 72
   AND EXISTS (SELECT 1 FROM candidate_skill s WHERE s.candidate_profile_id = cp.id AND s.skill_id = 5 AND s.deleted_at IS NULL)
 ORDER BY cp.last_active_at DESC NULLS LAST LIMIT 20;
