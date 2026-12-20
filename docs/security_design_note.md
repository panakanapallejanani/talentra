# Security design note (Member A collects; combines PII notes per module, threat model, access and audit design) - B75-B79, B81

## 1. Where each privilege is enforced (docket section 3: "in the database or access layer, not only the interface")
| Rule | Mechanism | Where | Test |
|---|---|---|---|
| Recruiter sees only own company's jobs | RLS `pol_job_requirement_recruiter` using `organisation_recruiter_map` (effective dated) | database | `tests/20_access_test.sql` (a) |
| Consultant only on jobs open to consultants | composite FK `sourcing_request(job_requirement_id, open_to_consultants) -> job_requirement(id, is_open_to_consultants)` + `CHECK (open_to_consultants = true)`; RLS `pol_job_requirement_consultant` | database | `tests/10_rules_test.sql` C; access (b) |
| Blocked party must not see the candidate | `v_candidate_visible` (anti-join to active `block_entry`, by user and by organisation); base-table SELECT revoked; outreach trigger `trg_outreach_recipient_blocked`; `sp_download_profile` refuses | database (view + trigger + grants) | access (c) |
| Recruiters cannot register candidates | no INSERT grant on `candidate_profile` / `app_user` for recruiter; RLS WITH CHECK `app_user_id = current user` for candidates | database | access (d) |
| Role-based action rights | `user_role -> role_permission -> permission`; `fn_has_permission(code)` | database function | seeded roles / permissions |
| Every sensitive action audited | row triggers (`fn_audit_row`) on user_role, block_entry, credential, app_user, organisation_identifier, organisation_recruiter_map, candidate_identity_verification, licence, licence_seat, subscription, payment_order, session_revocation, profile_download_event, profile_view_event, wallet ledger (by kind), refund; device-limit and seat-limit breaches via `fn_audit` | database | access (g) |
| Append-only | `REVOKE UPDATE, DELETE, TRUNCATE` + `fn_block_change` trigger (row and TRUNCATE) on 30+ tables; retention by partition DETACH/DROP | database | rules A/C, access (e) |
The access layer's duty: connect as a login role that is a member of ONE `app_*` role, never as the owner (owners bypass RLS unless FORCE; FORCE is set on the RLS tables but superusers always bypass), and per transaction run `SET LOCAL ROLE app_x; SET LOCAL app.user_id = '<id>';`.

## 2. PII handling per module (class from the data dictionary)
| Module | Data | Class | Approach |
|---|---|---|---|
| Administration (A) | password / MFA secret | Sensitive | Argon2id hash with per-user salt and parameters in `secret_hash`; separate `credential` table; no grant to any app role |
| | session token | Sensitive | only SHA-256 stored (`session_token_hash`) |
| | email, display name, IP, device fingerprint | Personal | RLS / views; masked `v_support_candidate`; access audited |
| Licences (A) | device fingerprint | Personal | stored once per user+device; revocation audited |
| Profile (B) | phone | Sensitive | ciphertext (`e164_number`) + HMAC blind index; validated E.164 on plaintext in `sp_add_phone`; decrypt only in the access layer / `fn_decrypt_text` (not granted to support) |
| | national ID | Sensitive | **never stored**; only provider token + outcome (`candidate_identity_verification`) |
| | name, DOB, address, salary | Personal | RLS on `candidate_profile`; employers read only `v_candidate_visible`; salary shown only when `salary_disclosure = disclosed`; DOB not in the view |
| Organisation (B) | GSTIN/PAN/EIN/CIN | Sensitive | ciphertext + HMAC blind index with `UQ(country, type, hmac)`; format validated in `sp_add_org_identifier` |
| Sourcing (B) | outreach recipients | Personal | blocked candidates rejected by trigger |
| Jobs / Gig / Money (C) | gateway reference, refund reference | Sensitive | tokens only; no card or bank data anywhere in the schema |
| | earnings, ledger | Internal | append-only; reachable only via org-scoped RLS (wallet) |
| Notifications / community (D) | notification payload, community text | Personal | minimal payload (CHECK < 2 KB), 90-day payload purge, delivery status retained |
| Analytics (D) | candidate dimension | Internal | pseudonymised: no name / contact / DOB; experience band + city code only |
Keys: production uses a KMS data key (AES-256-GCM) in the application; the laptop fallback is pgcrypto with `app.enc_key` / `app.hmac_key` (never committed).

## 3. Threat model (STRIDE)
| Threat | Example | Control |
|---|---|---|
| Spoofing | credential stuffing | Argon2id, `failed_attempts` lock, `login_attempt` audit, MFA credential type |
| Tampering | edit ledger or audit | REVOKE + triggers, hash chain on `audit_event`, balance only via ledger trigger (SECURITY DEFINER) |
| Repudiation | recruiter denies a download | `profile_download_event` append-only with actor, subject, time, credit entry |
| Information disclosure | recruiter reads another company's jobs; blocked party sees candidate | RLS, view-only access to candidate base data, column encryption |
| Denial of service | concurrent logins exhaust the licence lock | short transactions, `lock_timeout`, rate limit in the access layer |
| Elevation of privilege | recruiter registers candidates | no INSERT grant, RLS WITH CHECK, role tests |

## 4. Session controls
Active session = `ended_at IS NULL AND last_activity_at > now() - idle`. `sp_start_session` locks the licence row (`FOR UPDATE`), expires idle sessions, refuses a new device above `max_devices_per_user` and **returns** `DEVICE_LIMIT` (it does not RAISE, so the `login_attempt` and `audit_event` rows commit). Backstop: partial unique index `uq_user_session_device (app_user_id, device_id) WHERE ended_at IS NULL`. Revocation: `sp_revoke_session` closes the session and inserts `session_revocation` (audited).

## 5. What was NOT tested here (say this at the panel)
- Not executed on PostgreSQL 17 (sandbox had 16.x) and not at 1M/100K/5M scale: run `ops/run_all.sh` on your laptops.
- Superuser bypasses RLS; tests use `SET LOCAL ROLE`. Real login roles for the pool are not created in the repo.
- KMS integration, pg_cron jobs and the hash-chain verifier are described, not implemented. Hash chain serialises audit writers with an advisory lock (throughput cost).

## 6. Retention and erasure
Candidate on request or after 36 months inactive: job sets `anonymised_at`, overwrites name/DOB/phone/address/resume body, keeps applications and analytics rows with the anonymised profile id. Audit 7 years; activity log 24 months; view events 24 months; search history 12 months; notification payload 90 days; ledgers and invoices per tax law. Implementation: partition DETACH/DROP (monthly partitions, `retention_job` role) and a scheduled anonymisation function run by `retention_job`.
