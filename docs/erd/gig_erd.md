# Talentra - Gig Marketplace ER Diagram

Owner: Member C - Swathi Polavaram

Phase: 2 | Milestone: M8 | Backlog: B29

## Entity Relationship Diagram

```mermaid
erDiagram

    app_user ||--o| gig_worker_profile : owns
    candidate_profile o|--o{ gig_worker_profile : links
    app_user ||--o{ gig_worker_list : maintains

    gig_worker_profile ||--o{ gig_service_offering : offers
    gig_worker_profile ||--o{ gig_availability : declares
    gig_worker_profile ||--o{ gig_application : submits
    gig_worker_profile ||--o{ gig_assignment : performs
    gig_worker_profile ||--o{ gig_worker_list : appears_in

    job_requirement ||--o| gig_request : extends
    gig_request ||--o{ gig_application : receives
    gig_application ||--o| gig_assignment : becomes

    gig_assignment ||--o{ gig_earning_reference : generates
    gig_assignment ||--o| gig_rating : receives

    skill ||--o{ gig_service_offering : classifies

    gig_worker_profile {
        bigint id PK
        bigint app_user_id FK
        bigint candidate_profile_id FK
        varchar headline
        bigint base_city_id FK
        numeric default_charge_rate
        numeric avg_rating
    }

    gig_service_offering {
        bigint id PK
        bigint gig_worker_profile_id FK
        bigint skill_id FK
        numeric charge_rate
        bigint rate_currency_id FK
    }

    gig_availability {
        bigint id PK
        bigint gig_worker_profile_id FK
        tstzrange available_during
        timestamptz start_ts
        timestamptz end_ts
    }

    gig_request {
        bigint id PK
        bigint job_requirement_id FK
        timestamptz window_start
        timestamptz window_end
        bigint price_model_enum_value_id FK
        numeric price_amount
        bigint price_currency_id FK
    }

    gig_application {
        bigint id PK
        bigint gig_request_id FK
        bigint gig_worker_profile_id FK
        numeric proposed_amount
        bigint status_enum_value_id FK
        bigint decided_by_app_user_id FK
    }

    gig_assignment {
        bigint id PK
        bigint gig_application_id FK
        bigint gig_worker_profile_id FK
        tstzrange assigned_during
        varchar handoff_reference
        bigint status_enum_value_id FK
        timestamptz last_reconciled_at
    }

    gig_earning_reference {
        bigint id PK
        bigint gig_assignment_id FK
        bigint earning_kind_enum_value_id FK
        numeric amount
        bigint currency_id FK
        varchar external_event_id
        timestamptz source_asof
    }

    gig_worker_list {
        bigint id PK
        bigint requester_app_user_id FK
        bigint gig_worker_profile_id FK
        bigint list_kind_enum_value_id FK
    }

    gig_rating {
        bigint id PK
        bigint gig_assignment_id FK
        smallint rating_value
        varchar comment_text
    }
```

## Design Notes

- Shared job_requirement stores common posting information.
- Gig requests extend job requirements.
- Gig workers apply through a separate application pipeline.
- Each accepted application may become one assignment.
- Availability and assignment overlaps are prevented
  through PostgreSQL exclusion constraints.
- Earnings are append-only external references.
- Audit columns and some master-data relationships
  are omitted from the diagram for readability.
- Optional candidate profile cardinality requires review.
