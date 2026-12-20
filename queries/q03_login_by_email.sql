-- Q3 (lookup): candidate login by email (unique index, index-only on the key).
SELECT u.id, u.status_enum_value_id, c.secret_hash
  FROM app_user u JOIN credential c ON c.app_user_id = u.id AND c.credential_type_enum_value_id = fn_enum_id('credential_type', 'password')
 WHERE u.email = 'cand1@mail.test' AND u.deleted_at IS NULL;
