# Talentra - Jobs and Applications Design

## 1. Module Information

- Owner: Member C - Swathi Polavaram
- Module: Jobs and Applications
- Phase: 1
- Milestones: M2-M3
- Execution Step: C2
- Database: PostgreSQL 17
- Total Tables: 16
- Implementation File: ddl/06_jobs.sql
- Status: Design Draft

## 2. Objective

Design a normalized, scalable and secure database
module for job posting, candidate applications,
screening, interviews, offers and candidate engagement.

## 3. Supported Job Categories

1. Gig / Project
2. General Staffing
3. Professional Staffing
4. Permanent Employment
5. Apprenticeship
6. Campus / Fresher
7. Consultant Marketplace
8. Managed Remote Workforce

All categories share the job_requirement table.
Gig-specific functionality is implemented separately.

## 4. Entity Classification

| Entity | Purpose | Deletion Type |
|---|---|---|
| job_requirement | Main job posting | Soft |
| job_position | Positions and vacancies | Soft |
| job_requirement_skill | Required skills | Hard |
| job_requirement_location | Job locations | Hard |
| job_requirement_status_history | Job status history | Append-only |
| questionnaire | Screening questionnaire | Soft |
| questionnaire_question | Screening questions | Soft |
| questionnaire_option | Answer choices | Soft |
| application | Candidate applications | Soft |
| application_answer | Screening answers | Soft |
| application_status_history | Pipeline history | Append-only |
| interview | Interview scheduling | Soft |
| offer | Offers and joining | Soft |
| job_shortlist | Shortlisted candidates | Soft |
| candidate_job_search_history | Search activity | Append-only |
| saved_job | Saved job postings | Soft |

## 5. Entity Relationships

| Parent | Child | Cardinality |
|---|---|---|
| organisation | job_requirement | 1:N |
| app_user | job_requirement | 1:N |
| job_requirement | job_position | 1:N |
| job_requirement | job_requirement_skill | 1:N |
| skill | job_requirement_skill | 1:N |
| job_requirement | job_requirement_location | 1:N |
| city | job_requirement_location | 1:N |
| job_requirement | job_requirement_status_history | 1:N |
| job_requirement | questionnaire | 1:N |
| questionnaire | questionnaire_question | 1:N |
| questionnaire_question | questionnaire_option | 1:N |
| job_requirement | application | 1:N |
| candidate_profile | application | 1:N |
| resume_version | application | Optional parent |
| application | application_answer | 1:N |
| questionnaire_question | application_answer | 1:N |
| questionnaire_option | application_answer | Optional parent |
| application | application_status_history | 1:N |
| application | interview | 1:N |
| application | offer | 1:N |
| job_requirement | job_shortlist | 1:N |
| candidate_profile | job_shortlist | 1:N |
| candidate_profile | candidate_job_search_history | 1:N |
| candidate_profile | saved_job | 1:N |
| job_requirement | saved_job | 1:N |

## 6. Primary Key Strategy

All entities use BIGINT identity identifiers.

The application table uses a composite primary key:

PRIMARY KEY (id, job_requirement_id)

This is required because application is partitioned
using job_requirement_id.

## 7. Application Child Foreign Keys

The following tables carry application_id and
job_requirement_id:

- application_answer
- application_status_history
- interview
- offer

They reference:

application(id, job_requirement_id)

This preserves referential integrity across partitions.

## 8. Unique Constraints

job_requirement:
- UNIQUE (id, organisation_id)
- UNIQUE (id, is_open_to_consultants)

job_requirement_skill:
- UNIQUE (job_requirement_id, skill_id)

job_requirement_location:
- UNIQUE (job_requirement_id, city_id)

application:
- UNIQUE (job_requirement_id, candidate_profile_id)

job_shortlist:
- UNIQUE (job_requirement_id, candidate_profile_id)

saved_job:
- Prevent duplicate candidate-job bookmarks.

## 9. Business Rules

- Salary maximum must not be below salary minimum.
- Salary currency is required when salary is present.
- Vacancy count must be greater than zero.
- Filled count must be between zero and vacancy count.
- Experience requirements cannot be negative.
- Job expiry cannot precede publication.
- Interview end must be after interview start.
- Application answers require an option or text.
- Status values reference controlled enumerations.
- Status history records are append-only.
- Duplicate candidate applications are prohibited.

## 10. Application Lifecycle

Applied
Shortlisted
Interviewed
Offered
Joined
Rejected

The current status is stored in application.
Status transitions are recorded separately in
application_status_history.

## 11. Consultant Access

job_requirement contains:

is_open_to_consultants BOOLEAN NOT NULL DEFAULT FALSE

The sourcing module uses a composite foreign key
to enforce consultant openness.

Organisation consistency is enforced using
the unique pair (id, organisation_id).

## 12. Cross-Module Dependencies

Member A:
- app_user
- enum_value
- skill
- city
- currency
- job_role
- industry
- spoken_language

Member B:
- organisation
- candidate_profile
- resume_version

Member C:
- gig_request
- Jobs and Applications entities

Member D:
- Application analytics
- Job analytics
- Synthetic data generation

## 13. Scalability

Hackathon testing target:
- 100,000 job requirements
- 5 million applications

Production target:
- 1 million job requirements
- 100 million applications

Application partitioning:
- Method: HASH
- Partition key: job_requirement_id
- Number of partitions: 64

## 14. Security

- Organisation-based recruiter access.
- Consultant openness enforcement.
- Candidate blocking enforcement.
- Sensitive action auditing.
- Row-level security.
- Personal data protection.

## 15. Validation Status

- Entity identification: Complete
- Relationship design: Drafted
- ER diagram: Drafted
- Cross-module approval: Pending
- SQL implementation: Pending
- Constraint testing: Pending
- Performance measurement: Pending
