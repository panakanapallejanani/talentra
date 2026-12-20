# Entity relationship overview (Mermaid; render in GitHub / VS Code). Cardinalities: `||--o{` one-to-many, `||--o|` one-to-zero-or-one.
## Identity, organisation, security
```mermaid
erDiagram
  account ||--o{ organisation : owns
  organisation ||--o{ organisation : parent_of
  account ||--o{ app_user : has
  app_user ||--o{ credential : has
  app_user ||--o{ user_role : granted
  role ||--o{ user_role : assigned
  role ||--o{ role_permission : has
  permission ||--o{ role_permission : in
  organisation ||--o{ organisation_recruiter_map : staffed_by
  app_user ||--o{ organisation_recruiter_map : recruiter
  app_user ||--o{ block_entry : blocker
  organisation ||--o{ block_entry : blocked_org
  app_user ||--o{ consent_record : gives
  app_user ||--o{ audit_event : actor
  account ||--o{ licence : buys
  licence ||--o{ licence_seat : allocates
  app_user ||--o{ device : registers
  device ||--o{ user_session : used_by
  licence ||--o{ user_session : limits
  user_session ||--o{ session_revocation : revoked_by
```
## Profile and jobs
```mermaid
erDiagram
  app_user ||--o| candidate_profile : is
  candidate_profile ||--o{ candidate_phone : has
  candidate_profile ||--o{ candidate_education : has
  candidate_profile ||--o{ candidate_work_experience : has
  candidate_profile ||--o{ candidate_skill : claims
  skill ||--o{ candidate_skill : of
  candidate_profile ||--o{ resume_version : has
  candidate_profile ||--o{ application : submits
  organisation ||--o{ job_requirement : posts
  job_requirement ||--o{ job_position : has
  job_requirement ||--o{ job_requirement_skill : needs
  job_requirement ||--o{ application : receives
  job_requirement ||--o| gig_request : "extended by (category = gig)"
  job_requirement ||--o{ questionnaire : screens
  application ||--o{ application_answer : answers
  application ||--o{ application_status_history : tracked_by
  application ||--o{ interview : has
  application ||--o{ offer : leads_to
  job_requirement ||--o{ sourcing_request : "composite FK: open to consultants"
  sourcing_request ||--o{ sourcing_decision : decided_by
  outreach_batch ||--o{ outreach_recipient : sends_to
```
## Gig, money, notifications, analytics
```mermaid
erDiagram
  app_user ||--o| gig_worker_profile : is
  gig_worker_profile ||--o{ gig_availability : "no overlap"
  gig_request ||--o{ gig_application : receives
  gig_worker_profile ||--o{ gig_application : submits
  gig_application ||--o| gig_assignment : accepted_as
  gig_assignment ||--o{ gig_earning_reference : earns
  gig_assignment ||--o| gig_rating : rated
  plan ||--o{ plan_entitlement : grants
  plan ||--o{ subscription : "periods do not overlap"
  account ||--o{ wallet : has
  wallet ||--o{ wallet_ledger_entry : "append-only"
  wallet_ledger_entry ||--o| wallet_ledger_entry : reverses
  payment_order ||--o{ invoice : billed_by
  payment_order ||--o{ refund : refunded_by
  wallet_ledger_entry ||--o{ profile_download_event : pays_for
  notification ||--o{ notification_delivery : "daily partitions"
  an_dim_date ||--o{ an_fact_application : by
  an_dim_job ||--o{ an_fact_application : of
  an_dim_candidate ||--o{ an_fact_application : by
  an_dim_organisation ||--o{ an_agg_daily_funnel : for
```
