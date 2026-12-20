# Talentra data dictionary (generated)

Class = Public / Internal / Personal / Sensitive (rule group 6). Every nullable column carries a justification (rule group 5).

## ui_language

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(10) | NO | Public |  |  |
| display_name | varchar(100) | NO | Public |  |  |
| is_default | boolean DEFAULT false | NO | Public |  |  |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| sort_order | integer DEFAULT 0 | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## enum_type

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(60) | NO | Public |  |  |
| description | varchar(200) | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## enum_value

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| enum_type_id | bigint | NO | Public |  | FK -> enum_type.id ON DELETE CASCADE ON UPDATE RESTRICT |
| code | varchar(60) | NO | Public |  |  |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| sort_order | integer DEFAULT 0 | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## master_label

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| master_table_code | varchar(40) | NO | Public |  |  |
| master_id | bigint | NO | Public |  |  |
| ui_language_id | bigint | NO | Public |  | FK -> ui_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| label | varchar(300) | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## ui_label_key

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| label_key | varchar(150) | NO | Public |  |  |
| context_note | varchar(200) | YES | Public | optional hint for translators |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## ui_label_translation

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| ui_label_key_id | bigint | NO | Public |  | FK -> ui_label_key.id ON DELETE CASCADE ON UPDATE RESTRICT |
| ui_language_id | bigint | NO | Public |  | FK -> ui_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| translated_text | varchar(1000) | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## currency

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | char(3) | NO | Public |  |  |
| minor_units | smallint | NO | Public |  |  |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## country

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| iso2_code | char(2) | NO | Public |  |  |
| iso3_code | char(3) | NO | Public |  |  |
| display_name | varchar(150) | NO | Public |  |  |
| dial_code | varchar(6) | NO | Public |  |  |
| default_currency_id | bigint | YES | Public | not every territory has one | FK -> currency.id ON DELETE SET NULL ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## state_region

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| country_id | bigint | NO | Public |  | FK -> country.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| code | varchar(10) | NO | Public |  |  |
| display_name | varchar(150) | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## city

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| state_region_id | bigint | NO | Public |  | FK -> state_region.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| display_name | varchar(150) | NO | Public |  |  |
| latitude | numeric(9,6) | YES | Public | optional geo service |  |
| longitude | numeric(9,6) | YES | Public | optional geo service |  |
| coordinate_source_enum_value_id | bigint | YES | Public | only set when coordinates set | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| place_reference | varchar(100) | YES | Public | external map place id, optional |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## skill

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| display_name | varchar(150) | NO | Public |  |  |
| skill_category_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| canonical_skill_id | bigint | YES | Public | NULL = canonical; set = alias of another skill | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## qualification

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| display_name | varchar(150) | NO | Public |  |  |
| level_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## industry

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| display_name | varchar(150) | NO | Public |  |  |
| parent_industry_id | bigint | YES | Public | NULL = top level | FK -> industry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## job_role

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| display_name | varchar(150) | NO | Public |  |  |
| industry_id | bigint | YES | Public | generic roles are industry-neutral | FK -> industry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## spoken_language

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| iso_code | varchar(10) | NO | Public |  |  |
| display_name | varchar(100) | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## app_user

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| email | varchar(254) | NO | Personal |  |  |
| account_id | bigint | YES | Internal | NULL for candidates and guests (no commercial account) | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| user_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| display_name | varchar(150) | NO | Internal |  |  |
| preferred_language_id | bigint | NO | Internal |  | FK -> ui_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| email_verified_at | timestamptz | YES | Personal | NULL until the event happens |  |
| last_login_at | timestamptz | YES | Internal | NULL until the event happens |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## credential

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE CASCADE ON UPDATE RESTRICT |
| credential_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| secret_hash | varchar(255) | NO | Sensitive |  |  |
| must_change | boolean DEFAULT false | NO | Internal |  |  |
| failed_attempts | smallint DEFAULT 0 | NO | Internal |  |  |
| expires_on | date | YES | Internal | NULL = open-ended / ongoing / does not expire |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## role

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(60) | NO | Internal |  |  |
| description | varchar(200) | NO | Internal |  |  |
| is_system | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## permission

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(100) | NO | Internal |  |  |
| description | varchar(200) | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## role_permission

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| role_id | bigint | NO | Internal |  | FK -> role.id ON DELETE CASCADE ON UPDATE RESTRICT |
| permission_id | bigint | NO | Internal |  | FK -> permission.id ON DELETE CASCADE ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## user_role

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE CASCADE ON UPDATE RESTRICT |
| role_id | bigint | NO | Internal |  | FK -> role.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| scope_organisation_id | bigint | YES | Internal | NULL = global role | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| valid_from | date | NO | Internal |  |  |
| valid_to | date | YES | Internal | NULL = open-ended / ongoing / does not expire |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## consent_record

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| consent_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| policy_version | varchar(20) | NO | Internal |  |  |
| is_granted | boolean | NO | Internal |  |  |
| recorded_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| source_ip | inet | YES | Personal | NULL when not captured |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## block_entry

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| blocker_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| blocked_app_user_id | bigint | YES | Personal | exactly one of user / organisation is set | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| blocked_organisation_id | bigint | YES | Internal | exactly one of user / organisation is set | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| unblocked_at | timestamptz | YES | Internal | NULL = block active |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## audit_event

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| actor_app_user_id | bigint | YES | Personal | NULL for system actor | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| action_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| entity_table_code | varchar(60) | NO | Internal |  |  |
| entity_id | bigint | YES | Internal | NULL for non-entity actions e.g. failed login (polymorphic ref, deviation D3) |  |
| occurred_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| details | jsonb | YES | Personal | masked values only |  |
| prev_hash | varchar(64) | YES | Internal | NULL for first event; hash chain for tamper evidence |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## system_error_log

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| error_code | varchar(60) | NO | Internal |  |  |
| message | varchar(1000) | NO | Internal |  |  |
| context | jsonb | YES | Internal | scrubbed of PII |  |
| occurred_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## candidate_profile

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| full_name | varchar(150) | NO | Personal |  |  |
| preferred_name | varchar(150) | YES | Personal | optional |  |
| date_of_birth | date | YES | Personal | optional, consent based |  |
| gender_enum_value_id | bigint | YES | Internal | optional, self declared | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| headline | varchar(200) | YES | Personal | optional |  |
| summary | varchar(2000) | YES | Personal | optional free text |  |
| current_city_id | bigint | YES | Internal | not yet provided at sign up | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| total_experience_months | smallint | YES | Internal | NULL = unknown, 0 = fresher |  |
| notice_period_days | smallint | YES | Internal | NULL = unknown |  |
| expected_salary_min | numeric(14,2) | YES | Internal | NULL = not disclosed (never 0) |  |
| expected_salary_max | numeric(14,2) | YES | Internal | NULL = not disclosed |  |
| expected_salary_currency_id | bigint | YES | Internal | NULL only when no salary is stored | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| salary_disclosure_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| profile_completion_pct | numeric(5,2) DEFAULT 0 | NO | Internal |  |  |
| visibility_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| last_active_at | timestamptz | YES | Internal | NULL until first activity |  |
| dedupe_key | varchar(64) | YES | Internal | hash of normalised name+DOB+phone; non-unique, duplicate detection |  |
| legacy_source_enum_value_id | bigint | YES | Internal | NULL for natively created profiles | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| legacy_source_ref | varchar(64) | YES | Internal | NULL for natively created profiles |  |
| anonymised_at | timestamptz | YES | Internal | set when erased on request or inactivity |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_phone

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| country_id | bigint | NO | Internal |  | FK -> country.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| e164_number | bytea | NO | Sensitive |  |  |
| e164_hmac | bytea | NO | Sensitive |  |  |
| is_primary | boolean DEFAULT false | NO | Internal |  |  |
| verified_at | timestamptz | YES | Internal | NULL = not verified |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_address

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| address_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| address_line | varchar(200) | NO | Personal |  |  |
| city_id | bigint | NO | Internal |  | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| postal_code | varchar(12) | YES | Personal | not used in every country |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_education

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| qualification_id | bigint | NO | Internal |  | FK -> qualification.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| institution_name | varchar(200) | NO | Internal |  |  |
| field_of_study | varchar(150) | YES | Internal | not always applicable |  |
| started_on | date | NO | Internal |  |  |
| ended_on | date | YES | Internal | NULL = ongoing |  |
| grade_value | numeric(5,2) | YES | Internal | NULL = not stated (normalised 0..100) |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_work_experience

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| organisation_name | varchar(200) | NO | Internal |  |  |
| job_role_id | bigint | YES | Internal | NULL when title is not in master list | FK -> job_role.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_title_text | varchar(150) | NO | Internal |  |  |
| employment_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| started_on | date | NO | Internal |  |  |
| ended_on | date | YES | Internal | NULL = current employer |  |
| description | varchar(2000) | YES | Internal | optional |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_skill

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| skill_id | bigint | NO | Internal |  | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| proficiency_enum_value_id | bigint | YES | Internal | NULL = not self-assessed | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| years_experience | numeric(4,1) | YES | Internal | NULL = unknown |  |
| last_used_on | date | YES | Internal | optional (Naukri IT-skills parity) |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_language

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| spoken_language_id | bigint | NO | Internal |  | FK -> spoken_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| proficiency_enum_value_id | bigint | YES | Internal | NULL = not stated | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| can_read | boolean DEFAULT false | NO | Internal |  |  |
| can_write | boolean DEFAULT false | NO | Internal |  |  |
| can_speak | boolean DEFAULT false | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_project

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| project_kind_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gig_assignment_id | bigint | YES | Internal | only for gig projects | FK -> gig_assignment.id ON DELETE SET NULL ON UPDATE RESTRICT |
| title | varchar(200) | NO | Internal |  |  |
| role_title | varchar(150) | YES | Internal | optional |  |
| started_on | date | NO | Internal |  |  |
| ended_on | date | YES | Internal | NULL = ongoing |  |
| outcome | varchar(1000) | YES | Internal | optional |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_identity_verification

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| provider_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| outcome_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| verification_token | varchar(200) | NO | Sensitive |  |  |
| verified_at | timestamptz | YES | Internal | NULL when outcome is failed or pending |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## resume_template

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(60) | NO | Internal |  |  |
| display_name | varchar(100) | NO | Internal |  |  |
| layout_definition | jsonb | NO | Internal |  |  |
| is_active | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## resume_version

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| resume_template_id | bigint | YES | Internal | NULL for uploaded files | FK -> resume_template.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| version_no | integer | NO | Internal |  |  |
| content_language_id | bigint | YES | Internal | NULL when language unknown | FK -> spoken_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| body_text | text | YES | Personal | unbounded (justified: resume body); NULL for file-only |  |
| file_storage_key | varchar(300) | YES | Internal | object store key; NULL for built resumes |  |
| is_primary | boolean DEFAULT false | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## assessment

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| title | varchar(200) | NO | Internal |  |  |
| skill_id | bigint | YES | Internal | generic assessments have no skill | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| max_score | numeric(6,2) | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## candidate_assessment

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| assessment_id | bigint | NO | Internal |  | FK -> assessment.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| taken_at | timestamptz | NO | Internal |  |  |
| score | numeric(6,2) | NO | Internal |  |  |
| is_self_assessed | boolean DEFAULT false | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## course

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| title | varchar(200) | NO | Internal |  |  |
| provider_name | varchar(150) | NO | Internal |  |  |
| skill_id | bigint | YES | Internal | optional | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| duration_hours | smallint | YES | Internal | unknown for some |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## course_enrolment

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| course_id | bigint | NO | Internal |  | FK -> course.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| enrolled_on | date | NO | Internal |  |  |
| completed_on | date | YES | Internal | NULL until completed |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## profile_view_event

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| viewer_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| viewer_organisation_id | bigint | YES | Internal | NULL for platform staff | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| source_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| viewed_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## shortlist_bookmark

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| owner_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| kind_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_requirement_id | bigint | YES | Internal | bookmarks need not belong to a job | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| removed_at | timestamptz | YES | Internal | NULL = still active |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_activity_log

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| activity_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| device_id | bigint | YES | Internal | NULL for server-side events | FK -> device.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| occurred_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| details | jsonb | YES | Personal | event specific; NULL when none |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## candidate_certification

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| title | varchar(200) | NO | Internal |  |  |
| issuer_name | varchar(200) | YES | Internal | NULL = not stated |  |
| issued_on | date | YES | Internal | NULL = unknown |  |
| expires_on | date | YES | Internal | NULL = does not expire |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_preferred_location

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| city_id | bigint | NO | Internal |  | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| priority_no | smallint | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## account

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| display_name | varchar(200) | NO | Internal |  |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| billing_email | varchar(254) | NO | Personal |  |  |
| base_currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## organisation

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| parent_organisation_id | bigint | YES | Internal | NULL = root of the hierarchy | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| legal_name | varchar(250) | NO | Internal |  |  |
| trade_name | varchar(250) | YES | Internal | NULL if same as legal name |  |
| org_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| industry_id | bigint | YES | Internal | optional | FK -> industry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| verification_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| size_band_enum_value_id | bigint | YES | Internal | NULL = unknown | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## organisation_location

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE CASCADE ON UPDATE RESTRICT |
| city_id | bigint | NO | Internal |  | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| address_line | varchar(200) | NO | Personal |  |  |
| is_head_office | boolean DEFAULT false | NO | Internal |  |  |
| latitude | numeric(9,6) | YES | Internal | optional geo |  |
| longitude | numeric(9,6) | YES | Internal | optional geo |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## organisation_identifier

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE CASCADE ON UPDATE RESTRICT |
| country_id | bigint | NO | Internal |  | FK -> country.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| identifier_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| identifier_value | bytea | NO | Sensitive |  |  |
| identifier_hmac | bytea | NO | Sensitive |  |  |
| verification_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| verified_at | timestamptz | YES | Internal | NULL until verified |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## organisation_recruiter_map

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| recruiter_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| valid_from | date | NO | Internal |  |  |
| valid_to | date | YES | Internal | NULL = current mapping |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## account_admin

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE CASCADE ON UPDATE RESTRICT |
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_primary | boolean DEFAULT false | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## account_status_history

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| changed_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## job_requirement

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| posted_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| category_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| title | varchar(200) | NO | Public |  |  |
| description | text | NO | Public |  |  |
| description_language_id | bigint | YES | Internal | NULL when unknown | FK -> spoken_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_role_id | bigint | YES | Internal | optional | FK -> job_role.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| industry_id | bigint | YES | Internal | optional | FK -> industry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| employment_type_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| work_type_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| publish_state_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_open_to_consultants | boolean DEFAULT false | NO | Internal |  |  |
| salary_min | numeric(14,2) | YES | Public | NULL = not disclosed (never 0) |  |
| salary_max | numeric(14,2) | YES | Public | NULL = not disclosed or no upper bound |  |
| salary_currency_id | bigint | YES | Public | NULL only when no salary stored | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| min_experience_months | smallint | YES | Internal | NULL = no requirement |  |
| published_on | date | YES | Internal | NULL until published |  |
| expires_on | date | YES | Internal | NULL = no expiry |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## job_position

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE CASCADE ON UPDATE RESTRICT |
| position_title | varchar(200) | NO | Public |  |  |
| vacancy_count | smallint | NO | Public |  |  |
| filled_count | smallint DEFAULT 0 | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## job_requirement_skill

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE CASCADE ON UPDATE RESTRICT |
| skill_id | bigint | NO | Internal |  | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| importance_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| min_years | numeric(4,1) | YES | Internal | NULL = no minimum |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## job_requirement_location

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE CASCADE ON UPDATE RESTRICT |
| city_id | bigint | NO | Internal |  | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## job_requirement_status_history

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| from_status_enum_value_id | bigint | YES | Internal | NULL on creation | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| to_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| changed_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## questionnaire

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE CASCADE ON UPDATE RESTRICT |
| title | varchar(200) | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## questionnaire_question

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| questionnaire_id | bigint | NO | Internal |  | FK -> questionnaire.id ON DELETE CASCADE ON UPDATE RESTRICT |
| question_text | varchar(500) | NO | Internal |  |  |
| answer_type_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_required | boolean DEFAULT true | NO | Internal |  |  |
| sort_order | integer DEFAULT 0 | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## questionnaire_option

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| questionnaire_question_id | bigint | NO | Internal |  | FK -> questionnaire_question.id ON DELETE CASCADE ON UPDATE RESTRICT |
| option_text | varchar(300) | NO | Internal |  |  |
| is_knockout | boolean DEFAULT false | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## application

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| current_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| resume_version_id | bigint | YES | Internal | NULL if applied with profile only | FK -> resume_version.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| source_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| applied_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## application_answer

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| application_id | bigint | NO | Internal |  |  |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| questionnaire_question_id | bigint | NO | Internal |  | FK -> questionnaire_question.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| questionnaire_option_id | bigint | YES | Internal | NULL for free-text answers | FK -> questionnaire_option.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| answer_text | varchar(2000) | YES | Personal | NULL for option answers |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## application_status_history

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| application_id | bigint | NO | Internal |  |  |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| from_status_enum_value_id | bigint | YES | Internal | NULL on first status | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| to_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| changed_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| reason | varchar(500) | YES | Internal | optional |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## interview

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| application_id | bigint | NO | Internal |  |  |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| mode_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| scheduled_start | timestamptz | NO | Internal |  |  |
| scheduled_end | timestamptz | NO | Internal |  |  |
| outcome_enum_value_id | bigint | YES | Internal | NULL until held | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## offer

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| application_id | bigint | NO | Internal |  |  |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| offered_salary | numeric(14,2) | YES | Internal | NULL = not disclosed |  |
| offered_currency_id | bigint | YES | Internal | required with salary | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| offered_on | date | NO | Internal |  |  |
| response_enum_value_id | bigint | YES | Internal | NULL until candidate responds | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| joining_on | date | YES | Internal | NULL until agreed |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## job_shortlist

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| shortlisted_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| origin_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## candidate_job_search_history

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| query_text | varchar(300) | YES | Personal | NULL for filter-only searches |  |
| filters | jsonb | YES | Internal | NULL if none |  |
| result_count | integer | NO | Internal |  |  |
| searched_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## saved_job

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_worker_profile

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| candidate_profile_id | bigint | YES | Personal | optional link when the same person is also a candidate | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| headline | varchar(200) | NO | Personal |  |  |
| base_city_id | bigint | YES | Internal | optional | FK -> city.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| default_charge_rate | numeric(14,2) | YES | Internal | NULL = not set |  |
| rate_currency_id | bigint | YES | Internal | required with rate | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| rate_unit_enum_value_id | bigint | YES | Internal | required with rate | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| avg_rating | numeric(3,2) | YES | Internal | derived, NULL until rated |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_service_offering

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_worker_profile_id | bigint | NO | Internal |  | FK -> gig_worker_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| skill_id | bigint | NO | Internal |  | FK -> skill.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| charge_rate | numeric(14,2) | YES | Internal | NULL = use profile default |  |
| rate_currency_id | bigint | YES | Internal | required with rate | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_availability

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_worker_profile_id | bigint | NO | Internal |  | FK -> gig_worker_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| start_ts | timestamptz | NO | Internal |  |  |
| end_ts | timestamptz | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_request

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| window_start | timestamptz | NO | Internal |  |  |
| window_end | timestamptz | NO | Internal |  |  |
| price_model_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| price_amount | numeric(14,2) | NO | Internal |  |  |
| price_currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_application

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_request_id | bigint | NO | Internal |  | FK -> gig_request.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gig_worker_profile_id | bigint | NO | Internal |  | FK -> gig_worker_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| proposed_amount | numeric(14,2) | YES | Internal | NULL = accept listed price |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| decided_by_app_user_id | bigint | YES | Personal | NULL until requester decides | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_assignment

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_application_id | bigint | NO | Internal |  | FK -> gig_application.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gig_worker_profile_id | bigint | NO | Internal |  | FK -> gig_worker_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| assigned_during | tstzrange | NO | Internal |  |  |
| handoff_reference | varchar(100) | YES | Internal | NULL until external ack |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_is_active | boolean DEFAULT true | NO | Internal |  |  |
| last_reconciled_at | timestamptz | YES | Internal | NULL = never reconciled |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_earning_reference

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_assignment_id | bigint | NO | Internal |  | FK -> gig_assignment.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| earning_kind_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| amount | numeric(14,2) | NO | Internal |  |  |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| external_event_id | varchar(100) | NO | Internal |  |  |
| source_asof | timestamptz | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## gig_worker_list

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| requester_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gig_worker_profile_id | bigint | NO | Internal |  | FK -> gig_worker_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| list_kind_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## gig_rating

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_assignment_id | bigint | NO | Internal |  | FK -> gig_assignment.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| rating_value | smallint | NO | Public |  |  |
| comment_text | varchar(1000) | YES | Personal | optional |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## licence

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| subscription_id | bigint | YES | Internal | NULL for complimentary licences | FK -> subscription.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| max_users | integer | NO | Internal |  |  |
| max_devices_per_user | integer | NO | Internal |  |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## licence_seat

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| licence_id | bigint | NO | Internal |  | FK -> licence.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| released_at | timestamptz | YES | Internal | NULL = seat held |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## device

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| device_fingerprint | varchar(128) | NO | Personal |  |  |
| device_label | varchar(100) | YES | Personal | optional |  |
| registered_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| revoked_at | timestamptz | YES | Internal | NULL = active |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## user_session

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| device_id | bigint | NO | Internal |  | FK -> device.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| licence_id | bigint | NO | Internal |  | FK -> licence.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| session_token_hash | varchar(64) | NO | Sensitive |  |  |
| started_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| last_activity_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| ended_at | timestamptz | YES | Internal | NULL = active |  |
| end_reason_enum_value_id | bigint | YES | Internal | NULL while active | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## login_attempt

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | YES | Personal | NULL if email unknown | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| outcome_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| device_fingerprint | varchar(128) | YES | Personal | not available before device registration |  |
| attempted_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## session_revocation

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| user_session_id | bigint | NO | Internal |  | FK -> user_session.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| revoked_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| reason | varchar(300) | YES | Internal | optional |  |
| revoked_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## sourcing_request

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| requested_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| consultant_app_user_id | bigint | YES | Personal | NULL = broadcast to consultants | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| open_to_consultants | boolean DEFAULT true | NO | Internal |  |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## sourcing_decision

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| sourcing_request_id | bigint | NO | Internal |  | FK -> sourcing_request.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| decided_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| decision_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| reason | varchar(500) | YES | Internal | optional |  |
| decided_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## sourcing_shortlist_entry

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| sourcing_request_id | bigint | NO | Internal |  | FK -> sourcing_request.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_shortlist_id | bigint | YES | Internal | NULL until employer accepts | FK -> job_shortlist.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## outreach_batch

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| sender_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_requirement_id | bigint | YES | Internal | NULL for generic outreach | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| channel_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| credit_ledger_entry_id | bigint | YES | Internal | NULL for free-tier outreach | FK -> wallet_ledger_entry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| sent_at | timestamptz | YES | Internal | NULL = draft |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## outreach_recipient

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| outreach_batch_id | bigint | NO | Internal |  | FK -> outreach_batch.id ON DELETE CASCADE ON UPDATE RESTRICT |
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| delivery_status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## plan

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| code | varchar(60) | NO | Public |  |  |
| display_name | varchar(100) | NO | Public |  |  |
| price | numeric(14,2) | NO | Public |  |  |
| currency_id | bigint | NO | Public |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| billing_period_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## plan_entitlement

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| plan_id | bigint | NO | Public |  | FK -> plan.id ON DELETE CASCADE ON UPDATE RESTRICT |
| entitlement_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| limit_value | integer | YES | Public | NULL = unlimited |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## subscription

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| plan_id | bigint | NO | Internal |  | FK -> plan.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| licence_scope_id | bigint | NO | Internal |  |  |
| starts_on | date | NO | Internal |  |  |
| ends_on | date | NO | Internal |  |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| cancelled_at | timestamptz | YES | Internal | NULL = not cancelled |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## wallet

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| balance | numeric(14,2) DEFAULT 0 | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## payment_order

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| account_id | bigint | NO | Internal |  | FK -> account.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gateway_reference | varchar(100) | NO | Sensitive |  |  |
| amount | numeric(14,2) | NO | Internal |  |  |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| paid_at | timestamptz | YES | Internal | NULL until captured |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## wallet_ledger_entry

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| wallet_id | bigint | NO | Internal |  | FK -> wallet.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| entry_kind_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| amount | numeric(14,2) | NO | Internal |  |  |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| reverses_entry_id | bigint | YES | Internal | NULL unless a correction | FK -> wallet_ledger_entry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| payment_order_id | bigint | YES | Internal | NULL for consumption entries | FK -> payment_order.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| idempotency_key | varchar(100) | NO | Internal |  |  |
| created_for_ref | varchar(100) | YES | Internal | optional business reference |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## invoice

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| payment_order_id | bigint | NO | Internal |  | FK -> payment_order.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| invoice_number | varchar(40) | NO | Internal |  |  |
| tax_amount | numeric(14,2) | NO | Internal |  |  |
| total_amount | numeric(14,2) | NO | Internal |  |  |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| issued_on | date | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## refund

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| payment_order_id | bigint | NO | Internal |  | FK -> payment_order.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| amount | numeric(14,2) | NO | Internal |  |  |
| currency_id | bigint | NO | Internal |  | FK -> currency.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| gateway_refund_reference | varchar(100) | YES | Sensitive | NULL until gateway ack |  |
| refunded_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## profile_download_event

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| downloader_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| organisation_id | bigint | NO | Internal |  | FK -> organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| wallet_ledger_entry_id | bigint | YES | Internal | NULL when entitlement covers it | FK -> wallet_ledger_entry.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| credits_deducted | integer | NO | Internal |  |  |
| downloaded_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## notification_preference

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE CASCADE ON UPDATE RESTRICT |
| channel_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| topic_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_enabled | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## job_alert

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Personal |  | FK -> candidate_profile.id ON DELETE CASCADE ON UPDATE RESTRICT |
| criteria | jsonb | NO | Internal |  |  |
| frequency_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## privacy_setting

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| setting_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| value_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## notification

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| template_key_id | bigint | NO | Internal |  | FK -> ui_label_key.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| payload | jsonb | YES | Personal | minimal; NULL when the template needs no data |  |
| created_for_event_ref | varchar(100) | NO | Internal |  |  |
| read_at | timestamptz | YES | Internal | NULL = unread |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## notification_delivery

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| notification_id | bigint | NO | Internal |  | FK -> notification.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| channel_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| provider_message_id | varchar(100) | YES | Internal | NULL until provider ack |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## community_post

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| author_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| body | varchar(4000) | NO | Public |  |  |
| content_language_id | bigint | YES | Internal | NULL = unknown | FK -> spoken_language.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## post_reaction

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| community_post_id | bigint | NO | Public |  | FK -> community_post.id ON DELETE CASCADE ON UPDATE RESTRICT |
| app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| reaction_enum_value_id | bigint | NO | Public |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## support_ticket

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| raised_by_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| subject | varchar(200) | NO | Internal |  |  |
| description | varchar(4000) | NO | Internal |  |  |
| status_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| assigned_to_app_user_id | bigint | YES | Personal | NULL = unassigned | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| deleted_at | timestamptz | YES | Internal | NULL = live row (soft delete) |  |

## faq_entry

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| question_key_id | bigint | NO | Public |  | FK -> ui_label_key.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| answer_key_id | bigint | NO | Public |  | FK -> ui_label_key.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| is_active | boolean DEFAULT true | NO | Public |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## referral_event

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| referrer_app_user_id | bigint | NO | Personal |  | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| referred_app_user_id | bigint | YES | Personal | NULL until sign-up | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| referral_code | varchar(40) | NO | Internal |  |  |
| occurred_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## social_share_event

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| app_user_id | bigint | YES | Personal | NULL for guests | FK -> app_user.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| job_requirement_id | bigint | NO | Internal |  | FK -> job_requirement.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| network_enum_value_id | bigint | NO | Internal |  | FK -> enum_value.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| shared_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_dim_date

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| date_key | integer | NO | Internal |  |  |
| calendar_date | date | NO | Internal |  |  |
| year_no | smallint | NO | Internal |  |  |
| quarter_no | smallint | NO | Internal |  |  |
| month_no | smallint | NO | Internal |  |  |
| day_no | smallint | NO | Internal |  |  |
| iso_week_no | smallint | NO | Internal |  |  |
| is_weekend | boolean | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_dim_job

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| job_requirement_id | bigint | NO | Internal |  |  |
| title | varchar(200) | NO | Internal |  |  |
| category_code | varchar(60) | NO | Internal |  |  |
| valid_from | timestamptz | NO | Internal |  |  |
| valid_to | timestamptz | YES | Internal | NULL = current row |  |
| is_current | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_dim_candidate

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| candidate_profile_id | bigint | NO | Internal |  |  |
| experience_band | varchar(30) | YES | Internal | NULL = unknown experience |  |
| city_code | varchar(40) | YES | Internal | NULL = unknown city |  |
| valid_from | timestamptz | NO | Internal |  |  |
| valid_to | timestamptz | YES | Internal | NULL = current row |  |
| is_current | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_dim_organisation

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| organisation_id | bigint | NO | Internal |  |  |
| industry_code | varchar(60) | YES | Internal | NULL = unknown industry |  |
| valid_from | timestamptz | NO | Internal |  |  |
| valid_to | timestamptz | YES | Internal | NULL = current row |  |
| is_current | boolean DEFAULT true | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_fact_application

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| application_id | bigint | NO | Internal |  |  |
| an_dim_date_id | bigint | NO | Internal |  | FK -> an_dim_date.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_job_id | bigint | NO | Internal |  | FK -> an_dim_job.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_candidate_id | bigint | NO | Internal |  | FK -> an_dim_candidate.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_organisation_id | bigint | NO | Internal |  | FK -> an_dim_organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_code | varchar(60) | NO | Internal |  |  |
| application_count | integer DEFAULT 1 | NO | Internal |  |  |
| days_to_status | integer | YES | Internal | NULL for non-terminal |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_fact_wallet_txn

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| ledger_entry_id | bigint | NO | Internal |  |  |
| an_dim_date_id | bigint | NO | Internal |  | FK -> an_dim_date.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_organisation_id | bigint | NO | Internal |  | FK -> an_dim_organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| entry_kind_code | varchar(60) | NO | Internal |  |  |
| amount | numeric(14,2) | NO | Internal |  |  |
| currency_code | char(3) | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_fact_gig_fulfilment

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| gig_assignment_id | bigint | NO | Internal |  |  |
| an_dim_date_id | bigint | NO | Internal |  | FK -> an_dim_date.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_job_id | bigint | NO | Internal |  | FK -> an_dim_job.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| earned_amount | numeric(14,2) | YES | Internal | NULL until reconciled |  |
| currency_code | char(3) | YES | Internal | NULL until reconciled |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |

## analytics.an_agg_daily_funnel

| column | type | null | class | justification if nullable | FK |
|---|---|---|---|---|---|
| an_dim_date_id | bigint | NO | Internal |  | FK -> an_dim_date.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| an_dim_organisation_id | bigint | NO | Internal |  | FK -> an_dim_organisation.id ON DELETE RESTRICT ON UPDATE RESTRICT |
| status_code | varchar(60) | NO | Internal |  |  |
| application_count | integer | NO | Internal |  |  |
| refreshed_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| created_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
| updated_at | timestamptz DEFAULT now() | NO | Internal |  |  |
| updated_by | bigint DEFAULT fn_current_user_id() | NO | Internal |  |  |
