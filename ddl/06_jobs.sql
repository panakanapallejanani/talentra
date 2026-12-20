-- ============================================================
-- TALENTRA DATABASE
-- Module 03: Jobs and Applications
-- Owner: Member C - Swathi Polavaram
-- Database: PostgreSQL 17
-- Phase 1 | C3 | Milestones M4-M6
-- ============================================================


-- ============================================================
-- TABLE 01: JOB REQUIREMENT
-- Shared posting model for all eight job categories
-- Deletion type: Soft
-- ============================================================

CREATE TABLE job_requirement (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    organisation_id BIGINT NOT NULL
        REFERENCES organisation(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    posted_by_app_user_id BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    category_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    title VARCHAR(200) NOT NULL,

    description TEXT NOT NULL,

    description_language_id BIGINT
        REFERENCES spoken_language(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    job_role_id BIGINT
        REFERENCES job_role(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    industry_id BIGINT
        REFERENCES industry(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    employment_type_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    work_type_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    publish_state_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    is_open_to_consultants BOOLEAN NOT NULL DEFAULT FALSE,

    salary_min NUMERIC(14,2),

    salary_max NUMERIC(14,2),

    salary_currency_id BIGINT
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    min_experience_months SMALLINT,

    published_on DATE,

    expires_on DATE,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Unique constraints for cross-module integration

    CONSTRAINT uq_job_requirement_organisation
        UNIQUE (id, organisation_id),

    CONSTRAINT uq_job_requirement_consultant
        UNIQUE (id, is_open_to_consultants),

    -- Business constraints

    CONSTRAINT chk_job_requirement_title
        CHECK (BTRIM(title) <> ''),

    CONSTRAINT chk_job_requirement_description
        CHECK (BTRIM(description) <> ''),

    CONSTRAINT chk_job_requirement_salary_min
        CHECK (salary_min >= 0),

    CONSTRAINT chk_job_requirement_salary_max
        CHECK (salary_max >= 0),

    CONSTRAINT chk_job_requirement_salary_range
        CHECK (
            salary_min IS NULL
            OR salary_max IS NULL
            OR salary_max >= salary_min
        ),

    CONSTRAINT chk_job_requirement_salary_currency
        CHECK (
            (salary_min IS NULL AND salary_max IS NULL
             AND salary_currency_id IS NULL)
            OR
            ((salary_min IS NOT NULL OR salary_max IS NOT NULL)
             AND salary_currency_id IS NOT NULL)
        ),

    CONSTRAINT chk_job_requirement_experience
        CHECK (min_experience_months >= 0),

    CONSTRAINT chk_job_requirement_expiry
        CHECK (
            expires_on IS NULL
            OR published_on IS NULL
            OR expires_on >= published_on
        )

);


-- ============================================================
-- TABLE 02: JOB POSITION
-- Positions and vacancies under a job requirement
-- Deletion type: Soft
-- ============================================================

CREATE TABLE job_position (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    position_title VARCHAR(200) NOT NULL,

    vacancy_count SMALLINT NOT NULL,

    filled_count SMALLINT NOT NULL DEFAULT 0,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Business constraints

    CONSTRAINT chk_job_position_title
        CHECK (BTRIM(position_title) <> ''),

    CONSTRAINT chk_job_position_vacancy
        CHECK (vacancy_count > 0),

    CONSTRAINT chk_job_position_filled
        CHECK (
            filled_count >= 0
            AND filled_count <= vacancy_count
        )

);


-- ============================================================
-- TABLE 03: JOB REQUIREMENT SKILL
-- Maps required skills to job requirements
-- Deletion type: Hard
-- ============================================================

CREATE TABLE job_requirement_skill (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    skill_id BIGINT NOT NULL
        REFERENCES skill(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    importance_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    min_years NUMERIC(4,1),

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent duplicate skill requirements

    CONSTRAINT uq_job_requirement_skill
        UNIQUE (job_requirement_id, skill_id),

    CONSTRAINT chk_job_requirement_skill_years
        CHECK (min_years >= 0)

);


-- ============================================================
-- TABLE 04: JOB REQUIREMENT LOCATION
-- Maps job requirements to supported cities
-- Deletion type: Hard
-- ============================================================

CREATE TABLE job_requirement_location (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    city_id BIGINT NOT NULL
        REFERENCES city(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent duplicate locations

    CONSTRAINT uq_job_requirement_location
        UNIQUE (job_requirement_id, city_id)

);


-- ============================================================
-- TABLE 05: JOB REQUIREMENT STATUS HISTORY
-- Records job lifecycle transitions
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE job_requirement_status_history (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    from_status_enum_value_id BIGINT
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    to_status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT

);


-- ============================================================
-- PART 1 COMPLETE
-- Next: Questionnaire Management
-- ============================================================
-- ============================================================
-- PART 2: QUESTIONNAIRE MANAGEMENT
-- ============================================================


-- ============================================================
-- TABLE 06: QUESTIONNAIRE
-- Screening questionnaire associated with a job requirement
-- Deletion type: Soft
-- ============================================================

CREATE TABLE questionnaire (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    title VARCHAR(200) NOT NULL,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Business constraints

    CONSTRAINT chk_questionnaire_title
        CHECK (BTRIM(title) <> '')

);


-- ============================================================
-- TABLE 07: QUESTIONNAIRE QUESTION
-- Individual questions belonging to a questionnaire
-- Deletion type: Soft
-- ============================================================

CREATE TABLE questionnaire_question (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    questionnaire_id BIGINT NOT NULL
        REFERENCES questionnaire(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    question_text VARCHAR(500) NOT NULL,

    answer_type_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    is_required BOOLEAN NOT NULL DEFAULT TRUE,

    sort_order INTEGER NOT NULL DEFAULT 0,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Business constraints

    CONSTRAINT chk_questionnaire_question_text
        CHECK (BTRIM(question_text) <> ''),

    CONSTRAINT chk_questionnaire_question_sort
        CHECK (sort_order >= 0)

);


-- ============================================================
-- TABLE 08: QUESTIONNAIRE OPTION
-- Available answer choices for screening questions
-- Deletion type: Soft
-- ============================================================

CREATE TABLE questionnaire_option (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    questionnaire_question_id BIGINT NOT NULL
        REFERENCES questionnaire_question(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    option_text VARCHAR(300) NOT NULL,

    is_knockout BOOLEAN NOT NULL DEFAULT FALSE,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Business constraints

    CONSTRAINT chk_questionnaire_option_text
        CHECK (BTRIM(option_text) <> ''),

    -- Supports validation of selected answer options

    CONSTRAINT uq_questionnaire_option_question
        UNIQUE (id, questionnaire_question_id)

);


-- ============================================================
-- PART 2 COMPLETE
-- Next: Application Management
-- ============================================================
-- ============================================================
-- PART 3: APPLICATION MANAGEMENT
-- ============================================================


-- ============================================================
-- TABLE 09: APPLICATION
-- Candidate applications to job requirements
-- Partitioning: HASH(job_requirement_id)
-- Total partitions: 64
-- Deletion type: Soft
-- ============================================================

CREATE TABLE application (

    id BIGINT GENERATED ALWAYS AS IDENTITY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    candidate_profile_id BIGINT NOT NULL
        REFERENCES candidate_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    current_status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    resume_version_id BIGINT
        REFERENCES resume_version(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    source_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Composite primary key includes partition key

    CONSTRAINT pk_application
        PRIMARY KEY (id, job_requirement_id),

    -- Prevent duplicate applications

    CONSTRAINT uq_application_job_candidate
        UNIQUE (job_requirement_id, candidate_profile_id)

) PARTITION BY HASH (job_requirement_id);


-- ============================================================
-- CREATE 64 HASH PARTITIONS
-- application_p00 through application_p63
-- ============================================================

DO $$
DECLARE
    partition_number INTEGER;
    partition_name TEXT;
BEGIN

    FOR partition_number IN 0..63 LOOP

        partition_name :=
            'application_p' ||
            LPAD(partition_number::TEXT, 2, '0');

        EXECUTE FORMAT(
            'CREATE TABLE %I PARTITION OF application
             FOR VALUES WITH (MODULUS 64, REMAINDER %s)',
            partition_name,
            partition_number
        );

    END LOOP;

END;
$$;


-- ============================================================
-- TABLE 10: APPLICATION ANSWER
-- Candidate responses to screening questions
-- Deletion type: Soft
-- ============================================================

CREATE TABLE application_answer (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    application_id BIGINT NOT NULL,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    questionnaire_question_id BIGINT NOT NULL
        REFERENCES questionnaire_question(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    questionnaire_option_id BIGINT,

    answer_text VARCHAR(2000),

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Composite FK to partitioned application

    CONSTRAINT fk_application_answer_application
        FOREIGN KEY (application_id, job_requirement_id)
        REFERENCES application(id, job_requirement_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    -- Selected option must belong to the given question

    CONSTRAINT fk_application_answer_option
        FOREIGN KEY (
            questionnaire_option_id,
            questionnaire_question_id
        )
        REFERENCES questionnaire_option(
            id,
            questionnaire_question_id
        )
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- At least one answer must be provided

    CONSTRAINT chk_application_answer_present
        CHECK (
            questionnaire_option_id IS NOT NULL
            OR answer_text IS NOT NULL
        ),

    CONSTRAINT chk_application_answer_text
        CHECK (
            answer_text IS NULL
            OR BTRIM(answer_text) <> ''
        )

);


-- ============================================================
-- TABLE 11: APPLICATION STATUS HISTORY
-- Records candidate application lifecycle transitions
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE application_status_history (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    application_id BIGINT NOT NULL,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    from_status_enum_value_id BIGINT
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    to_status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    reason VARCHAR(500),

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Composite FK to partitioned application

    CONSTRAINT fk_application_status_application
        FOREIGN KEY (application_id, job_requirement_id)
        REFERENCES application(id, job_requirement_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    CONSTRAINT chk_application_status_reason
        CHECK (
            reason IS NULL
            OR BTRIM(reason) <> ''
        )

);


-- ============================================================
-- TABLE 12: INTERVIEW
-- Interview scheduling and outcomes
-- Deletion type: Soft
-- ============================================================

CREATE TABLE interview (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    application_id BIGINT NOT NULL,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    mode_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    scheduled_start TIMESTAMPTZ NOT NULL,

    scheduled_end TIMESTAMPTZ NOT NULL,

    outcome_enum_value_id BIGINT
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Composite FK to partitioned application

    CONSTRAINT fk_interview_application
        FOREIGN KEY (application_id, job_requirement_id)
        REFERENCES application(id, job_requirement_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    -- Interview end must be after start

    CONSTRAINT chk_interview_schedule
        CHECK (scheduled_end > scheduled_start)

);


-- ============================================================
-- TABLE 13: OFFER
-- Job offers, salary and joining information
-- Deletion type: Soft
-- ============================================================

CREATE TABLE offer (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    application_id BIGINT NOT NULL,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    offered_salary NUMERIC(14,2),

    offered_currency_id BIGINT
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    offered_on DATE NOT NULL,

    response_enum_value_id BIGINT
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    joining_on DATE,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Composite FK to partitioned application

    CONSTRAINT fk_offer_application
        FOREIGN KEY (application_id, job_requirement_id)
        REFERENCES application(id, job_requirement_id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    -- Business constraints

    CONSTRAINT chk_offer_salary
        CHECK (offered_salary >= 0),

    CONSTRAINT chk_offer_currency
        CHECK (
            (offered_salary IS NULL
             AND offered_currency_id IS NULL)
            OR
            (offered_salary IS NOT NULL
             AND offered_currency_id IS NOT NULL)
        ),

    CONSTRAINT chk_offer_joining_date
        CHECK (
            joining_on IS NULL
            OR joining_on >= offered_on
        )

);


-- ============================================================
-- PART 3 COMPLETE
-- Next: Candidate Engagement
-- ============================================================
-- ============================================================
-- PART 4: CANDIDATE ENGAGEMENT
-- ============================================================


-- ============================================================
-- TABLE 14: JOB SHORTLIST
-- Employer, recruiter and consultant candidate shortlisting
-- Deletion type: Soft
-- ============================================================

CREATE TABLE job_shortlist (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    candidate_profile_id BIGINT NOT NULL
        REFERENCES candidate_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    shortlisted_by_app_user_id BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    origin_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Prevent duplicate candidate shortlisting

    CONSTRAINT uq_job_shortlist_job_candidate
        UNIQUE (job_requirement_id, candidate_profile_id)

);


-- ============================================================
-- TABLE 15: CANDIDATE JOB SEARCH HISTORY
-- Stores candidate search activity for analytics
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE candidate_job_search_history (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    candidate_profile_id BIGINT NOT NULL
        REFERENCES candidate_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    query_text VARCHAR(300),

    filters JSONB,

    result_count INTEGER NOT NULL,

    searched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Business constraints

    CONSTRAINT chk_candidate_job_search_result_count
        CHECK (result_count >= 0),

    CONSTRAINT chk_candidate_job_search_query_text
        CHECK (
            query_text IS NULL
            OR BTRIM(query_text) <> ''
        )

);


-- ============================================================
-- TABLE 16: SAVED JOB
-- Candidate bookmarks for future applications
-- Deletion type: Soft
-- ============================================================

CREATE TABLE saved_job (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    candidate_profile_id BIGINT NOT NULL
        REFERENCES candidate_profile(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    deleted_at TIMESTAMPTZ,

    -- Prevent duplicate saved jobs

    CONSTRAINT uq_saved_job_candidate_job
        UNIQUE (candidate_profile_id, job_requirement_id)

);


-- ============================================================
-- END OF MODULE 03: JOBS AND APPLICATIONS
-- Total logical tables: 16
-- Application hash partitions: 64
-- Owner: Member C - Swathi Polavaram
-- Status: Initial DDL implementation complete
-- Integration and validation pending
-- ============================================================
-- ============================================================
-- PART 5: INTEGRITY FUNCTIONS AND TRIGGERS
-- ============================================================


-- ============================================================
-- FUNCTION 01: APPEND-ONLY PROTECTION
-- ============================================================

CREATE OR REPLACE FUNCTION fn_jobs_prevent_history_changes()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    RAISE EXCEPTION
        'Operation % is not allowed on append-only table %',
        TG_OP,
        TG_TABLE_NAME;

    RETURN NULL;

END;
$$;


-- Protect job requirement history

CREATE TRIGGER trg_job_requirement_history_protect
BEFORE UPDATE OR DELETE OR TRUNCATE
ON job_requirement_status_history
FOR EACH STATEMENT
EXECUTE FUNCTION fn_jobs_prevent_history_changes();


-- Protect application history

CREATE TRIGGER trg_application_history_protect
BEFORE UPDATE OR DELETE OR TRUNCATE
ON application_status_history
FOR EACH STATEMENT
EXECUTE FUNCTION fn_jobs_prevent_history_changes();


-- Protect candidate search history

CREATE TRIGGER trg_candidate_search_history_protect
BEFORE UPDATE OR DELETE OR TRUNCATE
ON candidate_job_search_history
FOR EACH STATEMENT
EXECUTE FUNCTION fn_jobs_prevent_history_changes();

-- ============================================================
-- FUNCTION 02: AUTOMATIC JOB STATUS HISTORY
-- ============================================================

CREATE OR REPLACE FUNCTION fn_record_job_status()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF TG_OP = 'INSERT' THEN

        INSERT INTO job_requirement_status_history (
            job_requirement_id,
            from_status_enum_value_id,
            to_status_enum_value_id,
            changed_at,
            created_by
        )
        VALUES (
            NEW.id,
            NULL,
            NEW.status_enum_value_id,
            NOW(),
            NEW.created_by
        );

    ELSIF OLD.status_enum_value_id
          IS DISTINCT FROM NEW.status_enum_value_id THEN

        INSERT INTO job_requirement_status_history (
            job_requirement_id,
            from_status_enum_value_id,
            to_status_enum_value_id,
            changed_at,
            created_by
        )
        VALUES (
            NEW.id,
            OLD.status_enum_value_id,
            NEW.status_enum_value_id,
            NOW(),
            NEW.updated_by
        );

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_record_job_status
AFTER INSERT OR UPDATE OF status_enum_value_id
ON job_requirement
FOR EACH ROW
EXECUTE FUNCTION fn_record_job_status();

-- ============================================================
-- FUNCTION 03: AUTOMATIC APPLICATION STATUS HISTORY
-- ============================================================

CREATE OR REPLACE FUNCTION fn_record_application_status()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF TG_OP = 'INSERT' THEN

        INSERT INTO application_status_history (
            application_id,
            job_requirement_id,
            from_status_enum_value_id,
            to_status_enum_value_id,
            changed_at,
            created_by
        )
        VALUES (
            NEW.id,
            NEW.job_requirement_id,
            NULL,
            NEW.current_status_enum_value_id,
            NOW(),
            NEW.created_by
        );

    ELSIF OLD.current_status_enum_value_id
          IS DISTINCT FROM NEW.current_status_enum_value_id THEN

        INSERT INTO application_status_history (
            application_id,
            job_requirement_id,
            from_status_enum_value_id,
            to_status_enum_value_id,
            changed_at,
            created_by
        )
        VALUES (
            NEW.id,
            NEW.job_requirement_id,
            OLD.current_status_enum_value_id,
            NEW.current_status_enum_value_id,
            NOW(),
            NEW.updated_by
        );

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_record_application_status
AFTER INSERT OR UPDATE OF current_status_enum_value_id
ON application
FOR EACH ROW
EXECUTE FUNCTION fn_record_application_status();

-- ============================================================
-- FUNCTION 04: VALIDATE APPLICATION QUESTION
-- ============================================================

CREATE OR REPLACE FUNCTION fn_validate_application_question()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF NOT EXISTS (

        SELECT 1
        FROM questionnaire_question qq

        JOIN questionnaire q
            ON q.id = qq.questionnaire_id

        WHERE qq.id = NEW.questionnaire_question_id

          AND q.job_requirement_id =
              NEW.job_requirement_id

          AND qq.deleted_at IS NULL

          AND q.deleted_at IS NULL

    ) THEN

        RAISE EXCEPTION
            'Question does not belong to the application job';

    END IF;

    IF NEW.questionnaire_option_id IS NOT NULL
       AND NOT EXISTS (

        SELECT 1
        FROM questionnaire_option qo

        WHERE qo.id = NEW.questionnaire_option_id

          AND qo.questionnaire_question_id =
              NEW.questionnaire_question_id

          AND qo.deleted_at IS NULL

    ) THEN

        RAISE EXCEPTION
            'Invalid or deleted questionnaire option';

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_validate_application_question
BEFORE INSERT OR UPDATE OF
    questionnaire_question_id,
    questionnaire_option_id,
    job_requirement_id
ON application_answer
FOR EACH ROW
EXECUTE FUNCTION fn_validate_application_question();

-- ============================================================
-- FUNCTION 05: VALIDATE RESUME OWNERSHIP
-- ============================================================

CREATE OR REPLACE FUNCTION fn_validate_application_resume()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF NEW.resume_version_id IS NOT NULL THEN

        IF NOT EXISTS (

            SELECT 1
            FROM resume_version rv

            WHERE rv.id = NEW.resume_version_id

              AND rv.candidate_profile_id =
                  NEW.candidate_profile_id

              AND rv.deleted_at IS NULL

        ) THEN

            RAISE EXCEPTION
                'Resume does not belong to the candidate or is deleted';

        END IF;

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_validate_application_resume
BEFORE INSERT OR UPDATE OF
    resume_version_id,
    candidate_profile_id
ON application
FOR EACH ROW
EXECUTE FUNCTION fn_validate_application_resume();


-- ============================================================
-- END OF INTEGRITY FUNCTIONS
-- ============================================================