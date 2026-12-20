\set dev random(:first_device, :first_device + 19)
SELECT sp_start_session(:user_id, :dev, :licence_id, md5(random()::text || :client_id::text));
