CREATE TABLE IF NOT EXISTS schema_migrations (
    version integer PRIMARY KEY,
    applied_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS help_content (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    help_key text NOT NULL UNIQUE,
    context_key text NOT NULL UNIQUE,
    translations jsonb NOT NULL,
    version integer NOT NULL DEFAULT 1 CHECK (version > 0),
    updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS status_labels (
    value text PRIMARY KEY,
    translations jsonb NOT NULL
);
INSERT INTO schema_migrations(version) VALUES (1) ON CONFLICT DO NOTHING;
