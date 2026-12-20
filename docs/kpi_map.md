# KPI map (Member D) - ASSUMED KPIs: replace with the list from docket section 8 (not in the extract we received)
| KPI | Definition | Source |
|---|---|---|
| Applications per day / month | sum(`application_count`) by date | `an_agg_daily_funnel` (Q11) |
| Funnel conversion | count at each status / applied, per organisation and month | `an_agg_daily_funnel` |
| Time to decision / hire | `days_to_status` for `joined` / `rejected` | `an_fact_application` |
| Open jobs by category | current rows of `an_dim_job` by `category_code` | `an_dim_job` (SCD2) |
| Revenue (recharges), credit consumption | sum(`amount`) by `entry_kind_code`, date, organisation | `an_fact_wallet_txn` |
| Gig fulfilment value and completion rate | `earned_amount` by date; assignments completed / assigned | `an_fact_gig_fulfilment` |
| Candidate pool by experience band / city | current rows of `an_dim_candidate` | `an_dim_candidate` |
Refresh rule: dimensions are SCD2 (close changed current row, insert new current row; exclusion constraint forbids overlapping validity); facts upsert by business key; aggregate recomputes the trailing 7 days nightly (`sp_run_analytics_etl`).
