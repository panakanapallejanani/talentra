# Talentra - Gig Marketplace Design

## 1. Module Information

- Module: 06 - Gig Marketplace
- Owner: Member C - Swathi Polavaram
- Phase: 2
- Milestones: M7-M10
- Backlog: B26, B29, B32, B35
- Database target: PostgreSQL 17
- Implementation: ddl/07_gig.sql
- Status: Initial design

## 2. Objective

The Gig Marketplace module supports short-term,
project-based employment opportunities.

It enables requesters to publish gig requirements,
workers to apply, requesters to accept or reject
applications, and accepted assignments to be
transferred to an external fulfilment system.

## 3. Architecture Decision

Decision G1: Hybrid model.

Reuse the job_requirement table for common posting
information while maintaining separate entities
for gig-specific operations.

Common information:
- Organisation
- Job title and description
- Job category
- Publishing status
- Location
- Required skills

Gig-specific information:
- Worker profiles
- Service offerings
- Availability
- Pricing
- Applications
- Assignments
- Earnings
- Favourites and blacklists
- Ratings

## 4. Entity Identification

| No | Entity | Purpose | Deletion |
|---|---|---|---|
| 1 | gig_worker_profile | Worker identity and professional information | Soft |
| 2 | gig_service_offering | Services and charge rates | Soft |
| 3 | gig_availability | Worker availability windows | Soft |
| 4 | gig_request | Gig-specific job information | Soft |
| 5 | gig_application | Worker applications | Soft |
| 6 | gig_assignment | Accepted applications and fulfilment handoff | Soft |
| 7 | gig_earning_reference | External earnings records | Append-only |
| 8 | gig_worker_list | Requester favourites and blacklists | Soft |
| 9 | gig_rating | Ratings for completed assignments | Soft |

## 5. Entity Relationships

| Parent | Child | Cardinality |
|---|---|---|
| app_user | gig_worker_profile | 1:0..1 |
| candidate_profile | gig_worker_profile | 1:0..N, pending uniqueness review |
| gig_worker_profile | gig_service_offering | 1:N |
| gig_worker_profile | gig_availability | 1:N |
| job_requirement | gig_request | 1:0..1 |
| gig_request | gig_application | 1:N |
| gig_worker_profile | gig_application | 1:N |
| gig_application | gig_assignment | 1:0..1 |
| gig_worker_profile | gig_assignment | 1:N |
| gig_assignment | gig_earning_reference | 1:N |
| gig_assignment | gig_rating | 1:0..1 |
| app_user | gig_worker_list | 1:N |
| gig_worker_profile | gig_worker_list | 1:N |

## 6. Business Workflow

1. A requester creates a job requirement with gig category.
2. A gig_request stores the price and work window.
3. A worker creates a gig_worker_profile.
4. The worker defines services and availability.
5. The worker applies to a gig request.
6. The requester accepts or rejects the application.
7. An accepted application becomes a gig assignment.
8. The assignment is handed to the external fulfilment system.
9. Earnings are reconciled using external event references.
10. The requester may rate the completed assignment.

Applications are initiated by workers.
A two-way bidding workflow is not supported.

## 7. Business Rules

### BR-G01: Worker Identity

Each app_user can have at most one gig worker profile.

A worker may optionally link to a candidate profile.

### BR-G02: Availability

Availability end time must be greater than start time.

Active availability windows for the same worker
must not overlap.

Use PostgreSQL tstzrange and GiST exclusion constraints.

### BR-G03: Gig Category

Each gig request references exactly one job requirement.

Only job requirements with the gig category
may have a gig_request record.

### BR-G04: Pricing

Gig price must be greater than zero.

Every gig price must have a valid currency.

Supported price models are fixed and rate.

### BR-G05: Application Uniqueness

A worker may apply only once to a particular gig request.

UNIQUE(gig_request_id, gig_worker_profile_id)

### BR-G06: Assignment Integrity

Only accepted gig applications may become assignments.

Each application may have at most one assignment.

The assignment worker must match the application worker.

### BR-G07: Assignment Overlap

Active assignments for the same worker must not overlap.

Use a GiST exclusion constraint.

The active assignment status set must be agreed
with the master data owner.

### BR-G08: External Handoff

handoff_reference must be unique when present.

NULL indicates that external acknowledgement
has not yet been received.

### BR-G09: Earnings

Earning references are append-only.

Each external_event_id must be unique to prevent
duplicate processing of external events.

Earnings are reconciled from the external system.

### BR-G10: Worker Lists

A requester may maintain favourite or blacklist
relationships with workers.

UNIQUE(requester_app_user_id, gig_worker_profile_id)

### BR-G11: Ratings

Rating values must be between 1 and 5.

Each completed assignment may receive at most one rating.

## 8. Database Constraints

- BIGINT identity primary keys
- Explicit foreign keys
- UNIQUE constraints
- CHECK constraints
- GiST exclusion constraints
- Append-only protection triggers
- Cross-table validation triggers
- Standard audit columns
- Soft deletion support

## 9. External Dependencies

| Table or extension | Source |
|---|---|
| app_user | Administration |
| candidate_profile | Profile |
| job_requirement | Jobs and Applications |
| enum_type | Master Data |
| enum_value | Master Data |
| skill | Master Data |
| city | Master Data |
| currency | Master Data |
| btree_gist | PostgreSQL extension |

## 10. External Fulfilment Boundary

Talentra manages:

- Gig requests
- Worker applications
- Requester decisions
- Assignment references
- Reconciled earnings references
- Ratings

The external fulfilment system manages actual
gig fulfilment and is the source of reconciled
earnings information.

Talentra stores handoff references, reconciliation
timestamps and unique external event identifiers.

## 11. Pending Integration Decisions

- Exact enum type and value codes
- Active assignment status definitions
- Candidate and worker identity consistency
- Assignment acceptance validation
- Requester authorization and RLS
- Availability and assignment range boundaries
- External reconciliation failure handling
- Candidate project integration
- Retention and controlled deletion

## 12. Validation Checklist

- [ ] All nine entities implemented
- [ ] Primary and foreign keys verified
- [ ] Duplicate applications rejected
- [ ] Overlapping availability rejected
- [ ] Overlapping active assignments rejected
- [ ] Invalid gig categories rejected
- [ ] Invalid prices rejected
- [ ] Duplicate handoff references rejected
- [ ] Duplicate earning events rejected
- [ ] Earnings updates and deletes rejected
- [ ] Invalid ratings rejected
- [ ] Cross-module integration tested
- [ ] Security policies validated
