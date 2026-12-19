# G1 - Gig Marketplace Design Justification

Author: Swathi Polavaram
Responsibility: Member C
Milestone: M1
Execution Step: C1
Status: Initial Design Draft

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

Disadvantages:
- Duplicated posting infrastructure.
- More complex unified search and reporting.
- Additional maintenance effort.

### Option B: Fully Shared Jobs and Applications

Advantages:
- Common application infrastructure.
- Simpler cross-category reporting.

Disadvantages:
- Unnecessary nullable columns.
- Complex conditional constraints.
- Different application lifecycles become mixed.

### Option C: Hybrid Model

Advantages:
- Shared job posting infrastructure.
- Separate gig-specific business rules.
- Reduced duplication.
- Easier future extension.

Disadvantage:
- Combined application reporting requires
  additional queries or analytical transformations.

## 3. Selected Approach

Option C: Hybrid Model.

All eight job categories share job_requirement.

The gig_request table extends job_requirement
through a one-to-one relationship.

Gig workers and gig applications are maintained
separately from traditional candidate applications.

## 4. Gig Marketplace Entities

1. gig_worker_profile
2. gig_service_offering
3. gig_availability
4. gig_request
5. gig_application
6. gig_assignment
7. gig_earning_reference
8. gig_worker_list
9. gig_rating

## 5. Business Rules

- Gig requests have a defined time window.
- Pricing may be fixed or rate-based.
- Workers apply to requests.
- Requesters accept or reject applications.
- Two-way bidding is not supported.
- Worker availability windows must not overlap.
- Conflicting worker assignments must be rejected.
- Requesters can favourite or blacklist workers.
- Fulfilment is handled by an external system.
- Requesters can rate completed gigs.

## 6. Data Integrity

The database will enforce:

- Primary and foreign key constraints.
- Unique gig_request per job_requirement.
- Gig category validation.
- Valid start and end timestamps.
- Valid pricing values.
- Non-overlapping worker availability.
- Non-overlapping worker assignments.
- Unique external handoff references.
- Unique external earnings event references.
- Ratings between 1 and 5.

## 7. Reporting Trade-offs

Shared posting data simplifies reporting across
all job categories.

Traditional applications and gig applications
require separate operational queries.

Combined reporting will use UNION-based queries
and analytical facts in the analytics schema.

## 8. External Integration Boundary

Talentra stores:

- External fulfilment references
- Reconciled assignment status
- Estimated earnings
- Actual earnings
- Projected earnings

The external fulfilment system remains the
source of truth for fulfilment and earnings.

Duplicate external events must be rejected
using unique event references.

Earnings reference records are append-only.

## 9. Future Extensibility

New job categories can be introduced through
the category enumeration when existing fields
and workflows are sufficient.

New gig-specific features can be introduced
without restructuring traditional applications.

## 10. Conclusion

The hybrid model balances normalization,
data integrity, scalability and maintainability.

It provides shared posting infrastructure while
preserving the distinct lifecycle of gig work.

## 11. Validation Status

Design justification: Drafted
DDL implementation: Pending C4
Constraint testing: Pending
Performance validation: Pending
Team review: Pending
