# G1 - Gig Marketplace Design Justification

Author: Swathi Polavaram
Responsibility: Member C
Milestone: M1
Execution Step: C1
Current Review: C6
Status: Implementation completed, integration validation pending

## 1. Problem Statement

Talentra supports traditional employment and
short-duration gig or project-based work.

Gig work has distinct requirements involving worker
availability, service offerings, pricing, assignments,
external fulfilment and earnings reconciliation.

The database must support these differences without
unnecessary duplication.

## 2. Alternatives Considered

### Option A: Fully Separate Gig Subsystem

Advantages:
- Independent gig lifecycle.
- Flexible gig-specific constraints.
- Strong isolation of gig operations.

Disadvantages:
- Duplicated posting infrastructure.
- Complex unified search and reporting.
- Duplicate organisation and security policies.
- Additional maintenance effort.

### Option B: Fully Shared Jobs and Applications

Advantages:
- Common application infrastructure.
- Simpler cross-category reporting.

Disadvantages:
- Unnecessary nullable columns.
- Complex conditional constraints.
- Different application lifecycles become mixed.
- Increased application table size.
- Compromised partitioning and indexing strategy.

### Option C: Hybrid Model

Advantages:
- Shared job posting infrastructure.
- Separate gig-specific business rules.
- Reduced duplication.
- Easier future extension.
- Reusable search and notification infrastructure.

Disadvantages:
- Two application tables must be maintained.
- Combined reporting requires UNION-based queries
  or analytical transformations.

## 3. Selected Approach

Decision G1: Option C - Hybrid Model.

All eight job categories share job_requirement.

A gig request is a job_requirement with category gig,
extended through a one-to-one relationship with gig_request.

Gig worker profiles, service offerings, availability,
applications, assignments and earnings references
are maintained separately.

Traditional application records remain independent
of gig application records.

## 4. Architectural Comparison

| Aspect | Hybrid Model | Fully Separate | Fully Shared |
|---|---|---|---|
| Reporting | Shared postings and analytical marts | Duplicated reporting | Simple but bloated |
| Integrity | Dedicated gig constraints | Duplicate security rules | Complex conditional rules |
| Scalability | Independent application workloads | Additional infrastructure | Larger application tables |
| Extensibility | Isolated gig-specific changes | New subsystem changes | Changes affect common tables |
| Maintenance | Balanced | High duplication | High coupling |

## 5. Gig Marketplace Entities

1. gig_worker_profile
2. gig_service_offering
3. gig_availability
4. gig_request
5. gig_application
6. gig_assignment
7. gig_earning_reference
8. gig_worker_list
9. gig_rating

Total: 9 tables.

## 6. Business Rules

- Gig requests have a defined time window.
- Pricing may be fixed or rate-based.
- Workers apply to requests.
- Requesters accept or reject applications.
- Two-way bidding is not supported.
- Worker availability windows must not overlap.
- Conflicting active worker assignments must be rejected.
- Requesters can favourite or blacklist workers.
- Fulfilment is handled by an external system.
- Requesters can rate completed gigs.

## 7. Data Integrity

The database design includes:

- Primary and foreign key constraints.
- Unique gig_request per job_requirement.
- Gig category validation.
- Valid start and end timestamps.
- Valid pricing values.
- Non-overlapping worker availability.
- Non-overlapping active worker assignments.
- Unique external handoff references.
- Unique external earnings event references.
- Ratings between 1 and 5.

The integrated team schema identifies the following
integrity mechanisms:

- fn_chk_gig_category
- ex_gig_assignment_worker_window
- ex_gig_availability_worker

Their behaviour must be verified during integration testing.

## 8. Cross-Module Dependencies

The Gig module depends on:

- Master Data
- Administration
- Candidate Profile
- Jobs and Applications
- Organisation
- Analytics

The candidate_project.gig_assignment_id foreign key
connects gig assignment history with candidate profiles.

Cross-module foreign keys are resolved through
ddl/14_late_fks.sql where necessary.

## 9. Reporting Trade-offs

Shared posting data simplifies reporting across
all job categories.

Traditional applications and gig applications
require separate operational queries.

Combined reporting uses UNION-based queries
and analytical fact tables in the analytics schema.

This avoids adding gig-specific attributes to the
traditional application table, which is designed
for a production target of 100 million records.

## 10. External Integration Boundary

Talentra stores:

- External fulfilment references
- Reconciled assignment status
- Estimated earnings
- Actual earnings
- Projected earnings

The external fulfilment system remains the
source of truth for fulfilment and earnings.

Integration mechanisms include:

- Unique handoff_reference
- Unique external_event_id
- last_reconciled_at

Duplicate external events must be rejected.

Earnings reference records are append-only.

## 11. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Separate application tables | Unified analytical reporting |
| Overlapping assignments | PostgreSQL exclusion constraints |
| Duplicate external events | Unique external event references |
| External reconciliation delays | Reconciliation timestamps |
| Invalid gig categories | Category validation trigger |
| Cross-module inconsistencies | Foreign keys and integration tests |
| Generated schema changes | Update source specifications |

## 12. Future Extensibility

New job categories can be introduced through
the category enumeration when existing fields
and workflows are sufficient.

New gig-specific features can be introduced
without restructuring traditional applications.

## 13. Conclusion

The hybrid model balances normalization,
data integrity, scalability and maintainability.

It provides shared posting infrastructure while
preserving the distinct lifecycle of gig work.

## 14. Validation Status

| Task | Status |
|---|---|
| Design justification | Completed |
| Entity identification | Completed |
| ER diagram | Completed |
| Member C DDL implementation | Completed |
| Integrity function implementation | Completed |
| Cross-module integration | In progress |
| Integrated constraint testing | Pending |
| Performance validation | Pending |
| PostgreSQL 17 validation | Pending |
| Final team approval | Pending |