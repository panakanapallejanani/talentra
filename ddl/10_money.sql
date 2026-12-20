-- ============================================================
-- TALENTRA DATABASE
-- MODULE 09: SUBSCRIPTIONS, WALLET, PAYMENTS AND DOWNLOADS
-- Owner: Member C - Swathi Polavaram
-- Phase: 3
-- Milestones: M11-M14
-- ============================================================

CREATE EXTENSION IF NOT EXISTS btree_gist;


-- ============================================================
-- TABLE 01: PLAN
-- Subscription plan definitions
-- Deletion type: Hard / Reference
-- ============================================================

CREATE TABLE plan (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    code VARCHAR(60) NOT NULL,

    display_name VARCHAR(100) NOT NULL,

    price NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    billing_period_enum_value_id BIGINT NOT NULL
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

    -- Business constraints

    CONSTRAINT uq_plan_code
        UNIQUE (code),

    CONSTRAINT chk_plan_code
        CHECK (BTRIM(code) <> ''),

    CONSTRAINT chk_plan_display_name
        CHECK (BTRIM(display_name) <> ''),

    CONSTRAINT chk_plan_price
        CHECK (price >= 0)

);


-- ============================================================
-- TABLE 02: PLAN ENTITLEMENT
-- Features and limits provided by each plan
-- Deletion type: Hard / Reference
-- ============================================================

CREATE TABLE plan_entitlement (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    plan_id BIGINT NOT NULL
        REFERENCES plan(id)
        ON DELETE CASCADE ON UPDATE RESTRICT,

    entitlement_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- NULL represents unlimited entitlement

    limit_value INTEGER,

    -- Standard audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent duplicate entitlements within a plan

    CONSTRAINT uq_plan_entitlement_plan_feature
        UNIQUE (
            plan_id,
            entitlement_enum_value_id
        ),

    CONSTRAINT chk_plan_entitlement_limit
        CHECK (limit_value >= 0)

);


-- ============================================================
-- TABLE 03: SUBSCRIPTION
-- Account subscription periods
-- Deletion type: Soft
-- ============================================================

CREATE TABLE subscription (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    account_id BIGINT NOT NULL
        REFERENCES account(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    plan_id BIGINT NOT NULL
        REFERENCES plan(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Provisional licence group identifier
    -- Scope semantics require Member A confirmation

    licence_scope_id BIGINT NOT NULL,

    starts_on DATE NOT NULL,

    ends_on DATE NOT NULL,

    -- Automatically generated subscription period
    -- Both start and end dates are inclusive

    period DATERANGE GENERATED ALWAYS AS (

        DATERANGE(starts_on, ends_on, '[]')

    ) STORED NOT NULL,

    status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    cancelled_at TIMESTAMPTZ,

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

    CONSTRAINT chk_subscription_dates
        CHECK (ends_on >= starts_on),

    CONSTRAINT chk_subscription_finite_dates
        CHECK (
            ISFINITE(starts_on)
            AND ISFINITE(ends_on)
        ),

    CONSTRAINT chk_subscription_licence_scope
        CHECK (licence_scope_id > 0),

    -- Prevent overlapping subscription periods
    -- Within the same account and licence scope

    CONSTRAINT ex_subscription_period

        EXCLUDE USING GIST (

            account_id WITH =,

            licence_scope_id WITH =,

            period WITH &&

        )

);


-- ============================================================
-- PART 1 COMPLETE
-- Next: Wallet, Payment Order and Wallet Ledger Entry
-- ============================================================
-- ============================================================
-- PART 2: WALLET, PAYMENT ORDER AND WALLET LEDGER
-- ============================================================


-- ============================================================
-- TABLE 04: WALLET
-- Account wallet and available balance
-- Deletion type: Soft
-- ============================================================

CREATE TABLE wallet (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    account_id BIGINT NOT NULL
        REFERENCES account(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    balance NUMERIC(14,2) NOT NULL DEFAULT 0.00,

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

    -- One wallet per account and currency

    CONSTRAINT uq_wallet_account_currency
        UNIQUE (account_id, currency_id),

    -- Required for composite ledger foreign key

    CONSTRAINT uq_wallet_id_currency
        UNIQUE (id, currency_id),

    -- Wallet balance must never become negative

    CONSTRAINT chk_wallet_balance
        CHECK (
            balance >= 0
            AND balance <> 'NaN'::NUMERIC
        )

);


-- ============================================================
-- TABLE 05: PAYMENT ORDER
-- External payment gateway orders
-- Deletion type: Soft
-- ============================================================

CREATE TABLE payment_order (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    account_id BIGINT NOT NULL
        REFERENCES account(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Gateway token only
    -- Never store card or bank account details

    gateway_reference VARCHAR(100) NOT NULL,

    amount NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    status_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- NULL until payment capture

    paid_at TIMESTAMPTZ,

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

    -- Prevent duplicate gateway orders

    CONSTRAINT uq_payment_order_gateway_reference
        UNIQUE (gateway_reference),

    CONSTRAINT uq_payment_order_id_currency
        UNIQUE (id, currency_id),

    CONSTRAINT chk_payment_order_gateway_reference
        CHECK (BTRIM(gateway_reference) <> ''),

    CONSTRAINT chk_payment_order_amount
        CHECK (
            amount > 0
            AND amount <> 'NaN'::NUMERIC
        ),

    CONSTRAINT chk_payment_order_paid_at
        CHECK (
            paid_at IS NULL
            OR ISFINITE(paid_at)
        )

);


-- ============================================================
-- TABLE 06: WALLET LEDGER ENTRY
-- Append-only financial transaction history
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE wallet_ledger_entry (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    wallet_id BIGINT NOT NULL,

    entry_kind_enum_value_id BIGINT NOT NULL
        REFERENCES enum_value(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Positive amount = credit
    -- Negative amount = debit

    amount NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Original transaction when correcting an entry

    reverses_entry_id BIGINT,

    -- NULL when no payment order is associated

    payment_order_id BIGINT,

    -- Prevent duplicate transaction processing

    idempotency_key VARCHAR(100) NOT NULL,

    -- Optional reference to the business operation

    created_for_ref VARCHAR(100),

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Wallet and currency must match

    CONSTRAINT fk_wallet_ledger_wallet_currency

        FOREIGN KEY (wallet_id, currency_id)

        REFERENCES wallet(id, currency_id)

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Payment and ledger currencies must match

    CONSTRAINT fk_wallet_ledger_payment_currency

        FOREIGN KEY (payment_order_id, currency_id)

        REFERENCES payment_order(id, currency_id)

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Required for correction entry validation

    CONSTRAINT uq_wallet_ledger_id_wallet_currency

        UNIQUE (id, wallet_id, currency_id),

    -- Corrections must reference the same wallet and currency

    CONSTRAINT fk_wallet_ledger_reversal

        FOREIGN KEY (
            reverses_entry_id,
            wallet_id,
            currency_id
        )

        REFERENCES wallet_ledger_entry(
            id,
            wallet_id,
            currency_id
        )

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent repeated full reversals

    CONSTRAINT uq_wallet_ledger_reversal
        UNIQUE (reverses_entry_id),

    -- Prevent duplicate financial transactions

    CONSTRAINT uq_wallet_ledger_idempotency_key
        UNIQUE (idempotency_key),

    CONSTRAINT chk_wallet_ledger_amount
        CHECK (
            amount <> 0
            AND amount <> 'NaN'::NUMERIC
        ),

    CONSTRAINT chk_wallet_ledger_idempotency_key
        CHECK (BTRIM(idempotency_key) <> ''),

    CONSTRAINT chk_wallet_ledger_self_reversal
        CHECK (
            reverses_entry_id IS NULL
            OR reverses_entry_id <> id
        ),

    CONSTRAINT chk_wallet_ledger_created_for_ref
        CHECK (
            created_for_ref IS NULL
            OR BTRIM(created_for_ref) <> ''
        )

);


-- ============================================================
-- PART 2 COMPLETE
-- Next: Invoice, Refund and Profile Download Event
-- ============================================================
-- ============================================================
-- PART 3: INVOICE, REFUND AND PROFILE DOWNLOAD EVENT
-- ============================================================


-- ============================================================
-- TABLE 07: INVOICE
-- Invoices generated for payment orders
-- Deletion type: Soft
-- ============================================================

CREATE TABLE invoice (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    payment_order_id BIGINT NOT NULL,

    invoice_number VARCHAR(40) NOT NULL,

    tax_amount NUMERIC(14,2) NOT NULL,

    total_amount NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    issued_on DATE NOT NULL,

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

    -- Invoice and payment currencies must match

    CONSTRAINT fk_invoice_payment_currency

        FOREIGN KEY (payment_order_id, currency_id)

        REFERENCES payment_order(id, currency_id)

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Business constraints

    CONSTRAINT uq_invoice_number
        UNIQUE (invoice_number),

    CONSTRAINT chk_invoice_number
        CHECK (BTRIM(invoice_number) <> ''),

    CONSTRAINT chk_invoice_tax
        CHECK (
            tax_amount >= 0
            AND tax_amount <> 'NaN'::NUMERIC
        ),

    CONSTRAINT chk_invoice_total
        CHECK (
            total_amount >= 0
            AND total_amount <> 'NaN'::NUMERIC
        ),

    CONSTRAINT chk_invoice_tax_total
        CHECK (tax_amount <= total_amount),

    CONSTRAINT chk_invoice_issued_on
        CHECK (ISFINITE(issued_on))

);


-- ============================================================
-- TABLE 08: REFUND
-- Refund transactions associated with payment orders
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE refund (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    payment_order_id BIGINT NOT NULL,

    amount NUMERIC(14,2) NOT NULL,

    currency_id BIGINT NOT NULL
        REFERENCES currency(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- External gateway token only

    gateway_refund_reference VARCHAR(100),

    refunded_at TIMESTAMPTZ NOT NULL,

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Refund and payment currencies must match

    CONSTRAINT fk_refund_payment_currency

        FOREIGN KEY (payment_order_id, currency_id)

        REFERENCES payment_order(id, currency_id)

        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Prevent duplicate acknowledged gateway refunds

    CONSTRAINT uq_refund_gateway_reference
        UNIQUE (gateway_refund_reference),

    CONSTRAINT chk_refund_amount
        CHECK (
            amount > 0
            AND amount <> 'NaN'::NUMERIC
        ),

    CONSTRAINT chk_refund_gateway_reference
        CHECK (
            gateway_refund_reference IS NULL
            OR BTRIM(gateway_refund_reference) <> ''
        ),

    CONSTRAINT chk_refund_timestamp
        CHECK (ISFINITE(refunded_at))

);


-- ============================================================
-- TABLE 09: PROFILE DOWNLOAD EVENT
-- Candidate profile download and credit deduction history
-- Deletion type: Append-only
-- ============================================================

CREATE TABLE profile_download_event (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    candidate_profile_id BIGINT NOT NULL
        REFERENCES candidate_profile(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    downloader_app_user_id BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    organisation_id BIGINT NOT NULL
        REFERENCES organisation(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- NULL when covered by plan entitlement

    wallet_ledger_entry_id BIGINT
        REFERENCES wallet_ledger_entry(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    credits_deducted INTEGER NOT NULL,

    downloaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Append-only audit columns

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_by BIGINT NOT NULL
        REFERENCES app_user(id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,

    -- Credits cannot be negative

    CONSTRAINT chk_profile_download_credits
        CHECK (credits_deducted >= 0),

    -- One debit entry per charged download

    CONSTRAINT uq_profile_download_ledger_entry
        UNIQUE (wallet_ledger_entry_id),

    -- Paid downloads require a ledger reference
    -- Entitlement-covered downloads do not

    CONSTRAINT chk_profile_download_ledger_reference

        CHECK (

            (
                credits_deducted = 0
                AND wallet_ledger_entry_id IS NULL
            )

            OR

            (
                credits_deducted > 0
                AND wallet_ledger_entry_id IS NOT NULL
            )

        ),

    CONSTRAINT chk_profile_download_timestamp
        CHECK (ISFINITE(downloaded_at))

);


-- ============================================================
-- END OF MONEY MODULE TABLE DEFINITIONS
-- Total tables: 9
-- Owner: Member C - Swathi Polavaram
-- Status: Initial DDL implementation complete
-- Financial integrity functions and testing pending
-- ============================================================
