# Talentra - Jobs and Applications ER Diagram

Owner: Member C - Swathi Polavaram

Milestones: M2-M3

Status: Logical design draft

```mermaid
erDiagram

    organisation ||--o{ job_requirement : owns
    app_user ||--o{ job_requirement : posts

    job_requirement ||--o{ job_position : contains
    job_requirement ||--o{ job_requirement_skill : requires
    job_requirement ||--o{ job_requirement_location : located_at
    job_requirement ||--o{ job_requirement_status_history : tracks

    skill ||--o{ job_requirement_skill : referenced_by
    city ||--o{ job_requirement_location : referenced_by

    job_requirement ||--o{ questionnaire : contains
    questionnaire ||--o{ questionnaire_question : includes
    questionnaire_question ||--o{ questionnaire_option : provides

    job_requirement ||--o{ application : receives
    candidate_profile ||--o{ application : submits
    resume_version o|--o{ application : attached_to

    application ||--o{ application_answer : contains
    questionnaire_question ||--o{ application_answer : answered_by
    questionnaire_option o|--o{ application_answer : selected_in

    application ||--o{ application_status_history : tracks
    application ||--o{ interview : schedules
    application ||--o{ offer : receives

    job_requirement ||--o{ job_shortlist : contains
    candidate_profile ||--o{ job_shortlist : shortlisted
    app_user ||--o{ job_shortlist : creates

    candidate_profile ||--o{ candidate_job_search_history : searches
    candidate_profile ||--o{ saved_job : saves
    job_requirement ||--o{ saved_job : bookmarked

    job_requirement ||--o| gig_request : extends
    job_requirement ||--o{ sourcing_request : sourcing

    job_requirement {
        bigint id PK
        bigint organisation_id FK
        bigint posted_by_app_user_id FK
        bigint category_enum_value_id FK
        varchar title
        boolean is_open_to_consultants
        numeric salary_min
        numeric salary_max
    }

    application {
        bigint id PK
        bigint job_requirement_id PK,FK
        bigint candidate_profile_id FK
        bigint current_status_enum_value_id FK
        bigint resume_version_id FK
        timestamptz applied_at
    }

    application_answer {
        bigint id PK
        bigint application_id FK
        bigint job_requirement_id FK
        bigint questionnaire_question_id FK
        bigint questionnaire_option_id FK
        varchar answer_text
    }

    application_status_history {
        bigint id PK
        bigint application_id FK
        bigint job_requirement_id FK
        bigint from_status_enum_value_id FK
        bigint to_status_enum_value_id FK
        timestamptz changed_at
    }

    interview {
        bigint id PK
        bigint application_id FK
        bigint job_requirement_id FK
        timestamptz scheduled_start
        timestamptz scheduled_end
    }

    offer {
        bigint id PK
        bigint application_id FK
        bigint job_requirement_id FK
        numeric offered_salary
        date offered_on
        date joining_on
    }

```

## Design Notes

- The diagram includes all 16 Jobs module entities.
- External module entities are shown for integration.
- Application uses a composite primary key.
- Application child tables use composite foreign keys.
- Application is hash partitioned into 64 partitions.
- Gig requests extend the shared job requirement.
- Reference and audit foreign keys are omitted from
  this logical diagram for readability.
- Complete column definitions will be documented
  during physical schema design.
