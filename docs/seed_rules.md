# Seed rules (generator contract, Member D) - `seed/generate.py`
Scale 1.0 = 1M candidate profiles, 100K job requirements, 5M applications. Run on an EMPTY, freshly built database as a superuser (`session_replication_role = replica` during COPY).
| Topic | Rule |
|---|---|
| Order | master (extended to 300 skills) -> plans -> accounts / organisations -> users, credentials, roles, recruiter map -> candidates + children -> jobs -> applications + history -> blocks -> gig -> licences / devices / sessions -> money -> sourcing / outreach -> notifications / community -> enum top-up -> indexes -> ANALYZE -> attempts -> analytics ETL |
| Ids | assigned by identity sequences in COPY order; the script aborts if a sequence is not aligned (prevents silent FK drift) |
| Skills | Zipf (s = 1.1), 3 to 12 per candidate |
| Applications | per job log-normal (median 20, cap 5000), rescaled to 5M; ~5 per candidate; unique (job, candidate); funnel 100% applied, 35% shortlisted, 15% interviewed, 5% offered, 3% joined, 40% rejected, history rows record each cumulative state |
| Salary | 60% of candidates disclose (log-normal); others NULL with `not_disclosed` / `negotiable` |
| Quality issues | 3% duplicate candidates (same `dedupe_key`, different spelling/case); names in Latin, Devanagari, Telugu, Tamil, Arabic, Chinese; 15% NULL optionals; expired / draft / paused jobs; blocked pairs (50K); historic recruiter mappings |
| Attempts (triggers ON, must be rejected and are counted in `seed/seed_attempts.json`) | overlapping gig assignments; overlapping subscription periods; third-device logins through `sp_start_session`; outreach to candidates who blocked the sender |
| Money | per account wallet; recharges with payment orders, consumes with download events, credit refunds, full-reversal corrections, gateway refunds; balance = sum(ledger) and never negative |
| Enum coverage | after load, any enum code with no row is assigned to a few rows ("top-up"); tiny reference tables may still leave a few codes unused: the validation report lists them |
| Keys on laptops | `app.enc_key = 'seed-enc-key'`, `app.hmac_key = 'seed-hmac-key'` (set in `tests/50_seed_validation.sql` too) |
