CREATE TABLE IF NOT EXISTS data_records (
  model TEXT NOT NULL,
  source_key TEXT NOT NULL,
  id TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL,
  version BIGINT NOT NULL CHECK (version > 0),
  fields JSONB NOT NULL,
  PRIMARY KEY (model,source_key)
);
CREATE TABLE IF NOT EXISTS data_events (
  sequence BIGSERIAL PRIMARY KEY,
  id TEXT NOT NULL UNIQUE,
  payload JSONB NOT NULL
);
INSERT INTO schema_migrations(version) VALUES ('004_data_models') ON CONFLICT DO NOTHING;
