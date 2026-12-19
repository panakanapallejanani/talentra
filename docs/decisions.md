# Talentra - Database Design Decisions

## 1. Project Overview

- Project: Talentra Database Design Hackathon
- Database: PostgreSQL 17
- Team size: 4 members
- Modules: 11
- Planned tables: 116
- Status: Initial design, pending team review

## 2. Database Selection

PostgreSQL 17 is selected because it supports:

- Row-level security
- Exclusion constraints
- Declarative partitioning
- Partial and unique indexes
- Transactional locking
- JSONB data types
- Multilingual UTF-8 data

## 3. Naming Conventions

- Table names: singular snake_case
- Column names: snake_case
- Primary key: id
- Foreign key: referenced_table_id
- Index: idx_table_column
- Unique constraint: uq_table_column
- Views: v_
- Materialized views: mv_
- Analytics tables: an_

## 4. Primary and Foreign Keys

- Use BIGINT GENERATED ALWAYS AS IDENTITY.
- Enforce natural key uniqueness.
- Define foreign key constraints explicitly.
- Partitioned table keys must include the partition key.
- Cross-module dependencies are resolved in 14_late_fks.sql where necessary.

## 5. Standard Data Types

- Monetary values: NUMERIC(14,2)
- Currency: currency_id
- Date: DATE
- Timestamp: TIMESTAMPTZ
- Timezone: UTC
- Boolean: BOOLEAN
- Unknown values: NULL
- Enumerations: enum_type and enum_value
- Translated master labels: master_label

## 6. Audit Columns

Standard business tables:

- created_at
- created_by
- updated_at
- updated_by

Soft-deleted tables additionally contain:

- deleted_at

Append-only tables contain creation audit fields only.

## 7. Deletion Strategy

- Soft delete: users and business entities
- Hard delete: reference data, subject to constraints
- Append-only: audit logs and financial ledgers
- Financial corrections must create new entries.

## 8. Security

- Role-based access control
- PostgreSQL row-level security
- Password hashing
- Sensitive data encryption and masking
- Audit logging
- Least-privilege database access

## 9. Gig Marketplace Decision

Use job_requirement as the shared posting entity.

Gig-specific requirements, worker profiles,
applications and assignments use separate tables.

## 10. Scalability

Target production scale:

- 10 million candidate profiles
- 1 million job requirements
- 100 million applications

Hackathon testing scale:

- 1 million candidate profiles
- 100,000 job requirements
- 5 million applications

Application partitioning:

- HASH partitioning by job_requirement_id
- 64 partitions

Event tables use range partitioning.

## 11. Analytics

- Separate schema: analytics
- Star schema architecture
- Dimension and fact tables
- Aggregated reporting tables

## 12. Git Workflow

- main is the shared integration branch.
- Each member owns their assigned module files.
- Use one development branch per member per module.
- Review changes before merging.
- Validate database rebuilds before implementation merges.
- Never commit passwords or generated datasets.

## 13. Team Ownership

Member A: Foundations and Security
Member B: Profile, Organisation and Sourcing
Member C: Jobs, Gig and Money
Member D: Data, Scale and Resilience

## 14. Decision Review

All members must review the shared conventions.
Changes must be documented with reasons and owners.
