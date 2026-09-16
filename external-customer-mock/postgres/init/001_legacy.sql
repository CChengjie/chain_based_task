CREATE TABLE IF NOT EXISTS legacy_city311_requests (
  request_id TEXT PRIMARY KEY,
  request_number TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL,
  department TEXT NOT NULL,
  district TEXT,
  civicworks_work_order_id TEXT,
  updated_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE IF NOT EXISTS legacy_city311_users (
  user_id TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  role_name TEXT NOT NULL,
  department TEXT,
  district TEXT
);
INSERT INTO legacy_city311_users(user_id,email,role_name,department,district)
VALUES ('legacy-staff-001','staff@example.test','SERVICE_AGENT','public-works','north')
ON CONFLICT (user_id) DO NOTHING;
INSERT INTO legacy_city311_requests(request_id,request_number,status,department,district,civicworks_work_order_id,updated_at)
VALUES ('legacy-request-001','C311-LEGACY-0001','SUBMITTED','public-works','north','WO-LEGACY-0001','2026-08-20T10:00:00Z')
ON CONFLICT (request_id) DO NOTHING;
