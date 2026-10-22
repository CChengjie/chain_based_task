CREATE TABLE IF NOT EXISTS data_models (model_key TEXT PRIMARY KEY, fields JSONB NOT NULL);
CREATE TABLE IF NOT EXISTS data_records (
 model_key TEXT NOT NULL REFERENCES data_models(model_key),
 id TEXT NOT NULL, payload JSONB NOT NULL,
 created_at TIMESTAMPTZ NOT NULL, updated_at TIMESTAMPTZ NOT NULL,
 version BIGINT NOT NULL CHECK(version>0), PRIMARY KEY(model_key,id)
);
CREATE INDEX IF NOT EXISTS data_records_updated ON data_records(model_key,updated_at,id);
ALTER TABLE sys_accounts ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_accounts SET updated_at=created_at WHERE updated_at IS NULL;
ALTER TABLE sys_records ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_records SET updated_at=created_at WHERE updated_at IS NULL;
ALTER TABLE sys_attachments ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_attachments SET updated_at=created_at WHERE updated_at IS NULL;
ALTER TABLE sys_audit ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_audit SET updated_at=created_at WHERE updated_at IS NULL;
INSERT INTO schema_migrations(version) VALUES ('005_data') ON CONFLICT DO NOTHING;
ALTER TABLE sys_sessions ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_sessions SET updated_at=created_at WHERE updated_at IS NULL;
ALTER TABLE sys_reset_tokens ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;
UPDATE sys_reset_tokens SET updated_at=created_at WHERE updated_at IS NULL;
CREATE OR REPLACE FUNCTION city311_record_update_instant() RETURNS trigger AS $$
BEGIN
 IF NEW.payload IS DISTINCT FROM OLD.payload THEN NEW.updated_at=clock_timestamp(); END IF;
 RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['sys_accounts','sys_attachments','sys_records','sys_sessions','sys_reset_tokens'] LOOP
  IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname=t||'_update_instant' AND tgrelid=t::regclass) THEN
   EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE ON %I FOR EACH ROW EXECUTE FUNCTION city311_record_update_instant()',t||'_update_instant',t);
  END IF;
 END LOOP;
END $$;
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['sys_accounts','sys_attachments','sys_records','sys_sessions','sys_reset_tokens','sys_audit'] LOOP
  EXECUTE format('ALTER TABLE %I ALTER COLUMN updated_at SET DEFAULT now()',t);
  EXECUTE format('ALTER TABLE %I ALTER COLUMN updated_at SET NOT NULL',t);
 END LOOP;
END $$;
