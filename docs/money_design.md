# Talentra — Subscriptions, Wallet and Payments Design

## 1. Module Information

- Module: 09 — Subscriptions, Wallet, Payments and Downloads
- Owner: Member C — Swathi Polavaram
- Phase: 3
- Milestones: M11–M14
- Task: C5
- Database: PostgreSQL 17
- Implementation file: ddl/10_money.sql
- Status: Design draft

## 2. Objective

Design a secure and consistent database module for managing subscription plans, entitlements, wallet balances, financial transactions, payment orders, invoices, refunds and candidate profile downloads.

## 3. Entities

| Entity | Purpose |
|---|---|
| plan | Subscription plan definitions |
| plan_entitlement | Plan features and limits |
| subscription | Account subscription periods |
| wallet | Account or user wallet |
| wallet_ledger_entry | Append-only financial transactions |
| payment_order | External gateway payment orders |
| invoice | Payment invoices |
| refund | Refund transaction records |
| profile_download_event | Profile download and credit consumption history |

## 4. Entity Relationships

- Account to Subscription: One-to-many.
- Plan to Subscription: One-to-many.
- Plan to Plan Entitlement: One-to-many.
- Account to Wallet: One-to-many.
- Wallet to Wallet Ledger Entry: One-to-many.
- Account to Payment Order: One-to-many.
- Payment Order to Invoice: One-to-many.
- Payment Order to Refund: One-to-many.
- Payment Order to Wallet Ledger Entry: One-to-many.
- Candidate Profile to Profile Download Event: One-to-many.
- Wallet Ledger Entry to Profile Download Event: Optional reference.
- Subscription to Licence: Cross-module relationship requiring coordination with Member A.

## 5. Business Rules

- BR-M01: Subscription periods must not overlap for the same licence scope.
- BR-M02: Wallet balance must never become negative.
- BR-M03: Wallet ledger entries must be append-only.
- BR-M04: Ledger amounts must be signed and nonzero.
- BR-M05: Wallet balance must be maintained through ledger insert operations.
- BR-M06: Every ledger entry must have a unique idempotency key.
- BR-M07: Correction entries must reference the original transaction.
- BR-M08: Payment gateway references must be unique.
- BR-M09: Payment card and bank account details must not be stored.
- BR-M10: Refund amounts must be positive.
- BR-M11: Profile download events must be append-only.
- BR-M12: Credit deductions must not be negative.
- BR-M13: Downloads covered by entitlements may have zero credit deductions.
- BR-M14: Financial operations must be atomic and concurrency-safe.

## 6. PostgreSQL Features

- BIGINT identity primary keys.
- NUMERIC(14,2) monetary values.
- Currency foreign keys.
- Range types and GiST exclusion constraints.
- PL/pgSQL functions and triggers.
- Transactional row locking.
- Unique idempotency keys.
- Foreign key and CHECK constraints.
- Row-level security and restricted permissions.

## 7. External Payment Integration

The external payment gateway is the source of truth for payment capture and refund acknowledgements.

Talentra maintains payment references, statuses, monetary amounts, currency and wallet transaction history.

Wallet credit must not be issued before payment capture is confirmed.

Duplicate gateway events must not create duplicate wallet transactions.

## 8. Dependencies

Member A:
- app_user
- enum_type
- enum_value
- currency
- licence

Member B:
- account
- organisation
- candidate_profile

## 9. Pending Design Decisions

- Confirm payment and ledger enum codes.
- Confirm licence scope semantics.
- Confirm wallet ownership rules.
- Confirm credit-to-currency conversion policy.
- Confirm refund acknowledgement lifecycle.
- Resolve circular foreign keys through dependency ordering or late foreign keys.
- Confirm payment order and invoice lifecycle rules.
- Validate all financial operations under concurrent transactions.

## 10. Implementation Checklist

- [ ] Plan and entitlement tables
- [ ] Subscription table and exclusion constraint
- [ ] Wallet and payment order tables
- [ ] Wallet ledger table
- [ ] Invoice and refund tables
- [ ] Profile download event table
- [ ] Wallet balance trigger
- [ ] Append-only protection
- [ ] Financial integrity validation
- [ ] Integration and concurrency testing