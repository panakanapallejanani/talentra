-- Q8 (transactional): recharge wallet, then consume credit for a profile download (idempotent through idempotency_key). Rolled back.
BEGIN;
SELECT set_config('app.user_id', '1', true);
SELECT sp_recharge_wallet(1, 500, NULL, 'bench-rch-' || txid_current());
SELECT sp_download_profile(100, (SELECT app_user_id FROM licence_seat LIMIT 1), 1, 1, 3, 'bench-dl-' || txid_current());
ROLLBACK;
