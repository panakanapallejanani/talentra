-- ============================================================
-- TALENTRA DATABASE
-- MODULE 06: GIG MARKETPLACE
-- Owner: Member C - Swathi Polavaram
-- Target: PostgreSQL 17
-- Phase 2 | C4 | M9-M10
-- ============================================================


-- Required for GiST exclusion constraints

CREATE EXTENSION IF NOT EXISTS btree_gist;


-- ============================================================
-- PART 1: WORKER MANAGEMENT
-- ============================================================


-- ============================================================
-- TABLE 01: GIG WORKER PROFILE
-- Separate professional profile for gig workers
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_worker_profile (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    app_user_id BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    candidate_profile_id BIGINT
        REFERENCES candidate_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    headline VARCHAR(200) NOT NULL,

    base_city_id BIGINT
        REFERENCES city(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    default_charge_rate NUMERIC(14,2),

    rate_currency_id BIGINT
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    rate_unit_enum_value_id BIGINT
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    avg_rating NUMERIC(3,2),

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

    -- Unique constraints

    CONSTRAINT uq_gig_worker_profile_app_user
        UNIQUE (app_user_id),

    -- Business constraints

    CONSTRAINT chk_gig_worker_profile_headline
        CHECK (BTRIM(headline) <> ''),

    CONSTRAINT chk_gig_worker_profile_charge_rate
        CHECK (default_charge_rate >= 0),

    CONSTRAINT chk_gig_worker_profile_rating
        CHECK (avg_rating BETWEEN 1 AND 5),

    -- Rate must include currency and unit

    CONSTRAINT chk_gig_worker_profile_rate_details
        CHECK (

            (
                default_charge_rate IS NULL
                AND rate_currency_id IS NULL
                AND rate_unit_enum_value_id IS NULL
            )

            OR

            (
                default_charge_rate IS NOT NULL
                AND rate_currency_id IS NOT NULL
                AND rate_unit_enum_value_id IS NOT NULL
            )

        )

);


-- ============================================================
-- TABLE 02: GIG SERVICE OFFERING
-- Services and charges offered by gig workers
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_service_offering (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_worker_profile_id BIGINT NOT NULL
        REFERENCES gig_worker_profile(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    skill_id BIGINT NOT NULL
        REFERENCES skill(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    charge_rate NUMERIC(14,2),

    rate_currency_id BIGINT
        REFERENCES currency(id)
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

    -- Business constraints

    CONSTRAINT chk_gig_service_offering_charge_rate
        CHECK (charge_rate >= 0),

    CONSTRAINT chk_gig_service_offering_currency
        CHECK (

            (
                charge_rate IS NULL
                AND rate_currency_id IS NULL
            )

            OR

            (
                charge_rate IS NOT NULL
                AND rate_currency_id IS NOT NULL
            )

        )

);


-- ============================================================
-- TABLE 03: GIG AVAILABILITY
-- Worker availability and scheduling windows
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_availability (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_worker_profile_id BIGINT NOT NULL
        REFERENCES gig_worker_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    start_ts TIMESTAMPTZ NOT NULL,

    end_ts TIMESTAMPTZ NOT NULL,

    -- Automatically generate the availability range

    available_during TSTZRANGE
        GENERATED ALWAYS AS (
            TSTZRANGE(start_ts, end_ts, '[)')
        ) STORED NOT NULL,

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

    -- End time must be after start time

    CONSTRAINT chk_gig_availability_window
        CHECK (end_ts > start_ts),

    CONSTRAINT chk_gig_availability_finite
        CHECK (
            ISFINITE(start_ts)
            AND ISFINITE(end_ts)
        ),

    -- Prevent overlapping availability windows
    -- for the same worker

    CONSTRAINT ex_gig_availability_overlap

        EXCLUDE USING GIST (

            gig_worker_profile_id WITH =,

            available_during WITH &&

        )

        WHERE (deleted_at IS NULL)

);


-- ============================================================
-- PART 1 COMPLETE
-- Next: Gig Requests, Applications and Assignments
-- ============================================================
-- ============================================================
-- PART 2: GIG REQUESTS, APPLICATIONS AND ASSIGNMENTS
-- ============================================================


-- ============================================================
-- TABLE 04: GIG REQUEST
-- Gig-specific extension of job_requirement
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_request (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    job_requirement_id BIGINT NOT NULL
        REFERENCES job_requirement(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    window_start TIMESTAMPTZ NOT NULL,

    window_end TIMESTAMPTZ NOT NULL,

    price_model_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    price_amount NUMERIC(14,2) NOT NULL,

    price_currency_id BIGINT NOT NULL
        REFERENCES currency(id)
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

    -- One gig request per job requirement

    CONSTRAINT uq_gig_request_job_requirement
        UNIQUE (job_requirement_id),

    -- Business constraints

    CONSTRAINT chk_gig_request_window
        CHECK (window_end > window_start),

    CONSTRAINT chk_gig_request_finite_window
        CHECK (
            ISFINITE(window_start)
            AND ISFINITE(window_end)
        ),

    CONSTRAINT chk_gig_request_price
        CHECK (price_amount > 0)

);


-- ============================================================
-- TABLE 05: GIG APPLICATION
-- Worker applies to a gig request
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_application (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_request_id BIGINT NOT NULL
        REFERENCES gig_request(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    gig_worker_profile_id BIGINT NOT NULL
        REFERENCES gig_worker_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    proposed_amount NUMERIC(14,2),

    status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    decided_by_app_user_id BIGINT
        REFERENCES app_user(id)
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

    -- Prevent duplicate worker applications

    CONSTRAINT uq_gig_application_request_worker
        UNIQUE (gig_request_id, gig_worker_profile_id),

    -- Supports assignment worker validation

    CONSTRAINT uq_gig_application_id_worker
        UNIQUE (id, gig_worker_profile_id),

    -- Proposed amount uses the request currency

    CONSTRAINT chk_gig_application_amount
        CHECK (proposed_amount > 0)

);


-- ============================================================
-- TABLE 06: GIG ASSIGNMENT
-- Accepted application and external fulfilment handoff
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_assignment (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_application_id BIGINT NOT NULL,

    gig_worker_profile_id BIGINT NOT NULL
        REFERENCES gig_worker_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    assigned_during TSTZRANGE NOT NULL,

    handoff_reference VARCHAR(100),

    status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Additional field supporting the exclusion constraint
    -- Must be synchronized with the assignment status

    status_is_active BOOLEAN NOT NULL DEFAULT TRUE,

    last_reconciled_at TIMESTAMPTZ,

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

    -- One assignment per application

    CONSTRAINT uq_gig_assignment_application
        UNIQUE (gig_application_id),

    -- Prevent duplicate external handoffs

    CONSTRAINT uq_gig_assignment_handoff
        UNIQUE (handoff_reference),

    -- Assignment worker must match application worker

    CONSTRAINT fk_gig_assignment_application_worker

        FOREIGN KEY (
            gig_application_id,
            gig_worker_profile_id
        )

        REFERENCES gig_application (
            id,
            gig_worker_profile_id
        )

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Require a valid finite half-open time range

    CONSTRAINT chk_gig_assignment_range

        CHECK (

            NOT ISEMPTY(assigned_during)

            AND NOT LOWER_INF(assigned_during)

            AND NOT UPPER_INF(assigned_during)

            AND ISFINITE(LOWER(assigned_during))

            AND ISFINITE(UPPER(assigned_during))

            AND LOWER_INC(assigned_during)

            AND NOT UPPER_INC(assigned_during)

            AND UPPER(assigned_during)
                > LOWER(assigned_during)

        ),

    CONSTRAINT chk_gig_assignment_handoff

        CHECK (
            handoff_reference IS NULL
            OR BTRIM(handoff_reference) <> ''
        ),

    -- Prevent overlapping active assignments

    CONSTRAINT ex_gig_assignment_worker_window

        EXCLUDE USING GIST (

            gig_worker_profile_id WITH =,

            assigned_during WITH &&

        )

        WHERE (
            status_is_active = TRUE
            AND deleted_at IS NULL
        )

);


-- ============================================================
-- PART 2 COMPLETE
-- Next: Earnings, Worker Lists and Ratings
-- ============================================================
-- ============================================================
-- PART 3: EARNINGS, WORKER LISTS AND RATINGS
-- ============================================================


-- ============================================================
-- TABLE 07: GIG EARNING REFERENCE
-- Earnings reconciled from external fulfilment systems
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE gig_earning_reference (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_assignment_id BIGINT NOT NULL
        REFERENCES gig_assignment(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    earning_kind_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    amount NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    external_event_id VARCHAR(100) NOT NULL,

    source_asof TIMESTAMPTZ NOT NULL,

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent duplicate external earning events

    CONSTRAINT uq_gig_earning_reference_external_event
        UNIQUE (external_event_id),

    CONSTRAINT chk_gig_earning_reference_event
        CHECK (BTRIM(external_event_id) <> ''),

    CONSTRAINT chk_gig_earning_reference_source_time
        CHECK (ISFINITE(source_asof))

);


-- ============================================================
-- TABLE 08: GIG WORKER LIST
-- Requester favourites and blacklists
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_worker_list (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    requester_app_user_id BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    gig_worker_profile_id BIGINT NOT NULL
        REFERENCES gig_worker_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    list_kind_enum_value_id BIGINT NOT NULL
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

    -- One list relationship per requester and worker

    CONSTRAINT uq_gig_worker_list_requester_worker
        UNIQUE (
            requester_app_user_id,
            gig_worker_profile_id
        )

);


-- ============================================================
-- TABLE 09: GIG RATING
-- Requester feedback for completed assignments
-- Deletion type: Soft
-- ============================================================

CREATE TABLE gig_rating (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    gig_assignment_id BIGINT NOT NULL
        REFERENCES gig_assignment(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    rating_value SMALLINT NOT NULL,

    comment_text VARCHAR(1000),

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

    -- Only one rating per assignment

    CONSTRAINT uq_gig_rating_assignment
        UNIQUE (gig_assignment_id),

    -- Rating must be between 1 and 5

    CONSTRAINT chk_gig_rating_value
        CHECK (rating_value BETWEEN 1 AND 5),

    CONSTRAINT chk_gig_rating_comment
        CHECK (
            comment_text IS NULL
            OR BTRIM(comment_text) <> ''
        )

);


-- ============================================================
-- END OF GIG MARKETPLACE TABLE DEFINITIONS
-- Total tables: 9
-- Owner: Member C - Swathi Polavaram
-- Status: Initial DDL implementation complete
-- Integrity functions and integration testing pending
-- ============================================================