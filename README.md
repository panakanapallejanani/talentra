# Talentra Database System

A scalable relational database system for recruitment, gig marketplace,
workforce management, financial transactions and analytics using PostgreSQL.

Developed for the Northbridge Database Design Hackathon.

## Project Overview

- Database: PostgreSQL 17
- Tables: 116
- Modules: 11
- Team members: 4
- Architecture: Relational and analytical database
- Target scale: 10M candidates, 1M jobs, 100M applications
- Laptop testing scale: 1M candidates, 100K jobs, 5M applications

## Modules and Responsibilities

| Member | Responsibility | Tables |
|---|---|---|
| A | Master Data, Administration, Licences and Security | 31 |
| B | Profile, Organisation and Sourcing | 32 |
| C | Jobs, Applications, Gig Marketplace and Money | 34 |
| D | Notifications, Community, Analytics and Performance | 19 |
| Total | 11 modules | 116 |

## Technology Stack

- PostgreSQL 17
- Python 3
- NumPy
- Psycopg
- pgBench
- Git and GitHub

### PostgreSQL Extensions

- btree_gist
- pg_trgm
- pgcrypto

## Repository Structure

```text
talentra/
├── ddl/
├── docs/
├── queries/
├── seed/
├── tests/
├── tools/
├── ops/
├── .gitignore
└── README.md
```

| Directory | Purpose |
|---|---|
| ddl | Database schema and integrity constraints |
| docs | Design decisions and project documentation |
| queries | Twelve fixed SQL queries |
| seed | Synthetic data generation |
| tests | Business rules, security and validation tests |
| tools | Schema specifications and DDL generator |
| ops | Rebuild, performance, concurrency and backup scripts |

## Getting Started

Verify PostgreSQL installation:

```bash
psql --version
```

Create a fresh local database:

```bash
createdb -U postgres -h localhost -E UTF8 -T template0 talentra
```

Build the database:

```bash
psql -U postgres -h localhost -d talentra -v ON_ERROR_STOP=1 -f ddl/00_build_all.sql
```

The master build script uses relative include commands
to execute module files in dependency order.

## Database Build Order

1. Roles and Extensions
2. Master Data
3. Administration
4. Candidate Profile
5. Organisation
6. Jobs and Applications
7. Gig Marketplace
8. Licences and Sessions
9. Sourcing
10. Subscriptions and Money
11. Notifications and Community
12. Analytics
13. Security
14. Late Foreign Keys

## Schema Generation

The schema specifications are maintained in:

- tools/spec*.py
- tools/gen_ddl.py

These files generate the DDL, data dictionary, enum codes
and enum validation map.

Changes to generated SQL must be synchronized with the
corresponding source specifications.

```bash
python tools/gen_ddl.py
```

## Testing and Validation

The project includes:

- Business rule validation
- Foreign key validation
- Row-level security tests
- Reserved-word checks
- Enum-domain validation
- Seed data validation
- Concurrent device-limit testing
- Backup and restore testing

## Automation

The following commands require a compatible Bash environment.
Review the scripts before running them because rebuild and seed
operations may recreate the target database.

```bash
./ops/run_all.sh tests
./ops/run_all.sh seed 0.01
./ops/run_all.sh seed 1.0
./ops/run_all.sh perf
```

Seed generation requires a freshly built database.
Administrative privileges are required for the existing
test and seed workflows.

## Documentation

- docs/decisions.md
- docs/data_dictionary.md
- docs/data_dictionary.csv
- docs/enum_codes.md
- docs/compliance_table.md
- docs/integration_boundaries.md
- docs/competitor_comparison.md
- docs/gig_justification.md
- docs/security_design_note.md
- docs/kpi_map.md
- docs/seed_rules.md
- docs/runbook_backup.md
- docs/er_diagrams.md
- docs/milestones_B1_B82.md
- docs/gate2_checklist.md
- docs/members/

## Previous Sandbox Validation

The initial team implementation reported the following results
on PostgreSQL 16 at smoke scale 0.002:

| Test | Reported Result |
|---|---|
| Database rebuild | 116 tables |
| Business rule tests | 50/50 passed |
| Access tests | 24/24 passed |
| Reserved-word violations | 0 |
| Foreign key orphans | 0 across 492 foreign keys |
| Concurrent device-limit test | Passed |
| Backup and restore | Matching counts |
| Fixed SQL queries | All 12 executed |

These results relate to the previous sandbox implementation
and must be revalidated after integration.

## Pending Validation

- PostgreSQL 17 compatibility
- Integrated schema rebuild
- Full-scale seed generation
- Performance benchmarking
- Index optimization
- Scalability extrapolation
- Backup and restore timing
- Final integration and team sign-off

Missing KPI and RTO requirements from the supplied docket
are documented as assumptions in docs/decisions.md.

## Git Workflow

- Work on individual member branches.
- Preserve other members' contributions.
- Review cross-module dependencies.
- Resolve conflicts before merging.
- Validate the complete database before tagging a release.

## Project Status

Schema implementation and cross-module integration in progress.