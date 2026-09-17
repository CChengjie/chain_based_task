-- Legacy baseline migration. This file is intentionally safe to run both from
-- docker-entrypoint-initdb.d and against an already-migrated database.
BEGIN;
CREATE TABLE IF NOT EXISTS legacy_schema_migrations (
  version TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS legacy_city311_requests (
  request_id TEXT PRIMARY KEY,
  request_number TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL,
  department TEXT NOT NULL,
  district TEXT,
  civicworks_work_order_id TEXT,
  source_system TEXT NOT NULL DEFAULT 'legacy-city311',
  priority TEXT NOT NULL DEFAULT 'NORMAL',
  updated_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE IF NOT EXISTS legacy_city311_users (
  user_id TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  role_name TEXT NOT NULL,
  department TEXT,
  district TEXT
);

ALTER TABLE legacy_city311_requests
  ADD COLUMN IF NOT EXISTS source_system TEXT NOT NULL DEFAULT 'legacy-city311';
ALTER TABLE legacy_city311_requests
  ADD COLUMN IF NOT EXISTS priority TEXT NOT NULL DEFAULT 'NORMAL';
INSERT INTO legacy_city311_users(user_id,email,role_name,department,district)
VALUES ('legacy-staff-001','staff@example.test','SERVICE_AGENT','public-works','north')
ON CONFLICT (user_id) DO NOTHING;
INSERT INTO legacy_city311_requests(request_id,request_number,status,department,district,civicworks_work_order_id,updated_at)
VALUES ('legacy-request-001','C311-LEGACY-0001','SUBMITTED','public-works','north','WO-LEGACY-0001','2026-08-20T10:00:00Z')
ON CONFLICT (request_id) DO NOTHING;

INSERT INTO legacy_schema_migrations(version)
VALUES ('001_legacy_city311')
ON CONFLICT (version) DO NOTHING;
COMMIT;
