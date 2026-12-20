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
-- ============================================================
-- PART 4: GIG MARKETPLACE INTEGRITY FUNCTIONS
-- ============================================================


-- ============================================================
-- FUNCTION 01: PROTECT APPEND-ONLY EARNINGS
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_protect_earnings()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    RAISE EXCEPTION
        'Gig earning references are append-only. Operation % is not allowed.',
        TG_OP;

END;
$$;


CREATE TRIGGER trg_gig_earning_reference_protect

BEFORE UPDATE OR DELETE OR TRUNCATE
ON gig_earning_reference

FOR EACH STATEMENT

EXECUTE FUNCTION fn_gig_protect_earnings();


-- ============================================================
-- FUNCTION 02: VALIDATE WORKER AND CANDIDATE IDENTITY
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_validate_worker_identity()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF NEW.candidate_profile_id IS NOT NULL THEN

        IF NOT EXISTS (

            SELECT 1
            FROM candidate_profile cp

            WHERE cp.id = NEW.candidate_profile_id
              AND cp.app_user_id = NEW.app_user_id
              AND cp.deleted_at IS NULL

        ) THEN

            RAISE EXCEPTION
                'Candidate profile must belong to the same user as the gig worker';

        END IF;

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_gig_validate_worker_identity

BEFORE INSERT OR UPDATE OF
    app_user_id,
    candidate_profile_id

ON gig_worker_profile

FOR EACH ROW

EXECUTE FUNCTION fn_gig_validate_worker_identity();


-- ============================================================
-- FUNCTION 03: VALIDATE GIG CATEGORY
-- Proposed enum type code: job_category
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_validate_request_category()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF NOT EXISTS (

        SELECT 1

        FROM job_requirement jr

        JOIN enum_value ev
            ON ev.id = jr.category_enum_value_id

        JOIN enum_type et
            ON et.id = ev.enum_type_id

        WHERE jr.id = NEW.job_requirement_id
          AND et.code = 'job_category'
          AND ev.code = 'gig'
          AND jr.deleted_at IS NULL

    ) THEN

        RAISE EXCEPTION
            'Gig requests must reference a live job requirement with gig category';

    END IF;

    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_gig_validate_request_category

BEFORE INSERT OR UPDATE OF job_requirement_id
ON gig_request

FOR EACH ROW

EXECUTE FUNCTION fn_gig_validate_request_category();


-- ============================================================
-- FUNCTION 04: VALIDATE ACCEPTED APPLICATION AND WORK WINDOW
-- Proposed enum type code: gig_application_status
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_validate_assignment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE

    v_window_start TIMESTAMPTZ;
    v_window_end TIMESTAMPTZ;

BEGIN

    SELECT
        gr.window_start,
        gr.window_end

    INTO
        v_window_start,
        v_window_end

    FROM gig_application ga

    JOIN gig_request gr
        ON gr.id = ga.gig_request_id

    JOIN enum_value ev
        ON ev.id = ga.status_enum_value_id

    JOIN enum_type et
        ON et.id = ev.enum_type_id

    WHERE ga.id = NEW.gig_application_id

      AND ga.gig_worker_profile_id =
          NEW.gig_worker_profile_id

      AND et.code = 'gig_application_status'

      AND ev.code = 'accepted'

      AND ga.deleted_at IS NULL

      AND gr.deleted_at IS NULL;


    IF NOT FOUND THEN

        RAISE EXCEPTION
            'Assignments require an accepted gig application for the same worker';

    END IF;


    IF NOT (

        NEW.assigned_during <@
        TSTZRANGE(v_window_start, v_window_end, '[)')

    ) THEN

        RAISE EXCEPTION
            'Assignment period must fall within the gig request window';

    END IF;


    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_gig_validate_assignment

BEFORE INSERT OR UPDATE OF

    gig_application_id,
    gig_worker_profile_id,
    assigned_during

ON gig_assignment

FOR EACH ROW

EXECUTE FUNCTION fn_gig_validate_assignment();


-- ============================================================
-- FUNCTION 05: SYNCHRONIZE ACTIVE ASSIGNMENT STATUS
-- Proposed status codes require Member A confirmation
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_sync_assignment_status()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE

    v_status_code VARCHAR(60);

BEGIN

    SELECT ev.code

    INTO v_status_code

    FROM enum_value ev

    JOIN enum_type et
        ON et.id = ev.enum_type_id

    WHERE ev.id = NEW.status_enum_value_id

      AND et.code = 'gig_assignment_status';


    IF NOT FOUND THEN

        RAISE EXCEPTION
            'Invalid gig assignment status';

    END IF;


    -- Proposed active statuses

    IF v_status_code IN (

        'handoff_pending',
        'assigned',
        'in_progress'

    ) THEN

        NEW.status_is_active := TRUE;


    -- Proposed inactive statuses

    ELSIF v_status_code IN (

        'completed',
        'cancelled'

    ) THEN

        NEW.status_is_active := FALSE;

    ELSE

        RAISE EXCEPTION
            'Unrecognized gig assignment status: %',
            v_status_code;

    END IF;


    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_gig_sync_assignment_status

BEFORE INSERT OR UPDATE
ON gig_assignment

FOR EACH ROW

EXECUTE FUNCTION fn_gig_sync_assignment_status();


-- ============================================================
-- FUNCTION 06: VALIDATE COMPLETED ASSIGNMENT RATINGS
-- ============================================================

CREATE OR REPLACE FUNCTION fn_gig_validate_rating()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN

    IF NEW.deleted_at IS NOT NULL THEN
        RETURN NEW;
    END IF;


    IF NOT EXISTS (

        SELECT 1

        FROM gig_assignment ga

        JOIN enum_value ev
            ON ev.id = ga.status_enum_value_id

        JOIN enum_type et
            ON et.id = ev.enum_type_id

        WHERE ga.id = NEW.gig_assignment_id

          AND et.code = 'gig_assignment_status'

          AND ev.code = 'completed'

          AND ga.deleted_at IS NULL

    ) THEN

        RAISE EXCEPTION
            'Only completed gig assignments can receive ratings';

    END IF;


    RETURN NEW;

END;
$$;


CREATE TRIGGER trg_gig_validate_rating

BEFORE INSERT OR UPDATE
ON gig_rating

FOR EACH ROW

EXECUTE FUNCTION fn_gig_validate_rating();


-- ============================================================
-- END OF INITIAL GIG INTEGRITY FUNCTIONS
-- Enum contracts and integration testing pending
-- ============================================================

-- ============================================================
-- VIEW: GIG WORKER AVERAGE RATINGS
-- ============================================================

CREATE VIEW v_gig_worker_rating

WITH (security_invoker = true)

AS

SELECT

    gw.id AS gig_worker_profile_id,

    COUNT(gr.id) AS total_ratings,

    ROUND(AVG(gr.rating_value), 2) AS avg_rating

FROM gig_worker_profile gw

LEFT JOIN gig_assignment ga

    ON ga.gig_worker_profile_id = gw.id

    AND ga.deleted_at IS NULL

    AND EXISTS (

        SELECT 1

        FROM enum_value ev

        JOIN enum_type et
            ON et.id = ev.enum_type_id

        WHERE ev.id = ga.status_enum_value_id

          AND et.code = 'gig_assignment_status'

          AND ev.code = 'completed'

    )

LEFT JOIN gig_rating gr

    ON gr.gig_assignment_id = ga.id

    AND gr.deleted_at IS NULL

WHERE gw.deleted_at IS NULL

GROUP BY gw.id;