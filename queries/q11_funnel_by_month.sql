-- Q11 (analytics): funnel by month per organisation from the mart (no OLTP join).
SELECT d.year_no, d.month_no, f.an_dim_organisation_id, f.status_code, sum(f.application_count) AS applications
  FROM analytics.an_agg_daily_funnel f JOIN analytics.an_dim_date d ON d.id = f.an_dim_date_id
 WHERE f.an_dim_organisation_id = 1 GROUP BY 1, 2, 3, 4 ORDER BY 1, 2, 4;
