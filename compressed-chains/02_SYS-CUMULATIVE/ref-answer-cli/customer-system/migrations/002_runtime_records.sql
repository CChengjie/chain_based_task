CREATE TABLE IF NOT EXISTS runtime_records (id BIGSERIAL PRIMARY KEY, value TEXT NOT NULL, revision BIGINT NOT NULL DEFAULT 1);
INSERT INTO schema_migrations(version) VALUES ('002_runtime_records') ON CONFLICT DO NOTHING;
