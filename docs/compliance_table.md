# Rule compliance table (docket section 5) - Gate 2 deliverable (collected by Member B)
| Rule group | Design complies | Deviation with reason | Evidence in repo |
|---|---|---|---|
| 1: Naming conventions | Yes, with D2 | D2 role-prefixed FK names | `tools/spec.py`; `tests/30_reserved_words.sql` |
| 2: Keys and constraints | Yes, with D8 | D8 composite PK on partitioned tables | bigint identity everywhere; 492 FKs, all with stated ON DELETE / ON UPDATE; `ex_*` exclusions; `sp_start_session` + `uq_user_session_device` for limits; `tests/10_rules_test.sql` |
| 3: Standard domains | Yes (D10 for encrypted columns) | unbounded text only in `job_requirement.description` and `resume_version.body_text` | money `numeric(14,2)` + currency; phone E.164 + country; email lowercase CHECK; coordinates `numeric(9,6)` + `coordinate_source` |
| 4: Audit and lifecycle | Yes, with D5 | D5 no `updated_*` on append-only | `fn_touch_updated`, `fn_block_change`; retention in `docs/security_design_note.md` section 6 |
| 5: Nullability and unknown values | Yes | none | every nullable column justified in `docs/data_dictionary.md`; `<> ''` and `> 0` CHECKs; `tests/50_seed_validation.sql` section 2 |
| 6: Sensitive data classification | Yes | none | class column in `docs/data_dictionary.csv` (Public/Internal/Personal/Sensitive) |
| 7: Multilingual data | Yes, with D3 | D3 polymorphic label refs | UTF8 database; `ui_label_translation`; `fn_ui_text` falls back to default language; user content stored once with `*_language_id`; names in 6 scripts seeded |
| 8: Naming of physical objects | Yes | none | `<table>_p<yyyymm>`, `<table>_p<yyyymmdd>`, `<table>_pNN`; `v_*`; analytics in schema `analytics`, prefix `an_` |
| Reserved keyword check | Yes | none; `role`, `plan`, `offer`, `period`, `value`, `permission` are non-reserved in PostgreSQL (re-check if porting to MySQL, where `role`/`plan`... differ) | `tests/30_reserved_words.sql` returns 0 rows |
| 9: Licensing, devices, sessions | Yes | none | `licence.max_users` / `max_devices_per_user` NOT NULL CHECK > 0; `sp_start_session`; breach audited; `tests/10_rules_test.sql`, `ops/test_concurrency.sh` |
| 10: Money, subscriptions, history | Yes, with D11 | D11 | append-only ledger with `reverses_entry_id`; `ex_subscription_period`; append-only download/view events with actor, subject, time, credits |
