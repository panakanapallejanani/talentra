# Gig decision G1: shared posting model, separate worker side (owner Member C)
**Decision.** A gig request is a `job_requirement` with `category = gig`, extended 1:1 by `gig_request` (window, price model, price). Gig *workers* (`gig_worker_profile`, `gig_service_offering`, `gig_availability`), their one-way `gig_application`, the `gig_assignment` and earnings references are separate tables.

| Aspect | Shared posting (chosen) | Fully separate subsystem | Fully shared incl. applications |
|---|---|---|---|
| **Reporting** | One place for postings: search, status, publish, notifications, analytics reuse the same tables. Cross-category pipeline reports need `UNION` of `application` and `gig_application`; solved by the `an_fact_*` marts. | Every report is a union; duplicated analytics plumbing. | Simplest queries, but gig-specific facts (rate, window, handoff) pollute the 100M-row application table. |
| **Integrity** | Trigger `fn_chk_gig_category` forces `gig_request` only on `category = gig`; `UQ(job_requirement_id)` keeps it 1:1. Overlap rule (`ex_gig_assignment_worker_window`) and availability rule (`ex_gig_availability_worker`) live on worker tables. | Strong isolation but two sets of org/tenant/RLS rules that can drift. | Hard to express "bids flow one way" and per-worker window exclusion on the common table. |
| **Future change** | A new category needs only an `enum_value` row. A new gig attribute changes only `gig_request`. | New category = new subsystem. | Any gig change touches the hottest table. |
| **Risk** | Two applicant tables. Mitigation: marts; `candidate_project.gig_assignment_id` links gig history into profiles. | | Application table bloat; partition/index strategy compromised. |

Why the applicant side is separate: a gig worker has availability, service offerings and charge rates; applications flow one way (worker applies, requester decides); fulfilment and earnings happen in an external system (integration boundary: `handoff_reference` unique, `external_event_id` unique, `last_reconciled_at`).
