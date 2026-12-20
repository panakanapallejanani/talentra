# Talentra — Money Module ER Diagram

```mermaid
erDiagram

    ACCOUNT ||--o{ SUBSCRIPTION : purchases
    PLAN ||--o{ SUBSCRIPTION : defines
    PLAN ||--o{ PLAN_ENTITLEMENT : includes

    ACCOUNT ||--o{ WALLET : owns
    WALLET ||--o{ WALLET_LEDGER_ENTRY : records

    ACCOUNT ||--o{ PAYMENT_ORDER : initiates

    PAYMENT_ORDER ||--o{ INVOICE : generates
    PAYMENT_ORDER ||--o{ REFUND : receives

    PAYMENT_ORDER o|--o{ WALLET_LEDGER_ENTRY : funds

    WALLET_LEDGER_ENTRY o|--o{ WALLET_LEDGER_ENTRY : corrects

    CANDIDATE_PROFILE ||--o{ PROFILE_DOWNLOAD_EVENT : downloaded

    APP_USER ||--o{ PROFILE_DOWNLOAD_EVENT : initiates

    ORGANISATION ||--o{ PROFILE_DOWNLOAD_EVENT : requests

    WALLET_LEDGER_ENTRY o|--o{ PROFILE_DOWNLOAD_EVENT : funds

    SUBSCRIPTION o|--o{ LICENCE : supports
```

## Notes

- Subscription periods must not overlap within a licence scope.
- Wallet transactions are append-only.
- Payment references contain gateway tokens only.
- Profile downloads may be covered by plan entitlements.
- Cross-module cardinalities require team review.
