-- Q2 (functional): job search by category, city, status = open, text. 
SELECT j.id, j.title, j.published_on
  FROM job_requirement j
  JOIN job_requirement_location l ON l.job_requirement_id = j.id AND l.city_id = 1
 WHERE j.deleted_at IS NULL AND j.status_enum_value_id = fn_enum_id('job_status', 'open')
   AND j.category_enum_value_id = fn_enum_id('job_category', 'permanent') AND j.title ILIKE '%engineer%'
 ORDER BY j.published_on DESC LIMIT 20;
