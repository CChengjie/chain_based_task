package app

import (
	"context"
	"database/sql"
	"fmt"
	"time"
)

// migrationLockKey serialises migration and provisioning across concurrent starts.
const migrationLockKey = 311001

type migration struct {
	Version    int
	Name       string
	Statements []string
}

// migrations are append-only; an applied version is never edited.
var migrations = []migration{
	{
		Version: 1,
		Name:    "create_help_content",
		Statements: []string{
			`CREATE TABLE IF NOT EXISTS help_content (
				help_key text PRIMARY KEY,
				context_key text NOT NULL UNIQUE,
				version integer NOT NULL CHECK (version > 0),
				updated_at timestamptz NOT NULL
			)`,
			`CREATE TABLE IF NOT EXISTS help_translation (
				help_key text NOT NULL REFERENCES help_content (help_key),
				language text NOT NULL CHECK (language IN ('EN', 'ES', 'VI')),
				content text NOT NULL,
				PRIMARY KEY (help_key, language)
			)`,
		},
	},
}

// HelpRecord is one published help item with its available translations.
type HelpRecord struct {
	HelpKey    string
	ContextKey string
	Version    int
	UpdatedAt  time.Time
	Content    map[string]string
}

// HelpStore reads published help content.
type HelpStore interface {
	Help(ctx context.Context, helpKey string) (HelpRecord, bool, error)
}

// Store is the PostgreSQL-backed product store.
type Store struct {
	db *sql.DB
}

func NewStore(db *sql.DB) *Store {
	return &Store{db: db}
}

// Prepare applies pending migrations and provisions published help in one transaction.
// Reapplying it to a migrated and provisioned database changes nothing.
func (store *Store) Prepare(ctx context.Context, catalogue *Catalogue) (applied int, err error) {
	tx, err := store.db.BeginTx(ctx, nil)
	if err != nil {
		return 0, err
	}
	defer func() {
		if err != nil {
			_ = tx.Rollback()
		}
	}()

	if _, err = tx.ExecContext(ctx, `SELECT pg_advisory_xact_lock($1)`, migrationLockKey); err != nil {
		return 0, err
	}
	if _, err = tx.ExecContext(ctx, `CREATE TABLE IF NOT EXISTS schema_migrations (
		version integer PRIMARY KEY,
		name text NOT NULL,
		applied_at timestamptz NOT NULL DEFAULT now()
	)`); err != nil {
		return 0, err
	}

	for _, step := range migrations {
		var exists bool
		if err = tx.QueryRowContext(ctx, `SELECT EXISTS (SELECT 1 FROM schema_migrations WHERE version = $1)`, step.Version).Scan(&exists); err != nil {
			return 0, err
		}
		if exists {
			continue
		}
		for _, statement := range step.Statements {
			if _, err = tx.ExecContext(ctx, statement); err != nil {
				return 0, fmt.Errorf("migration %d: %w", step.Version, err)
			}
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO schema_migrations (version, name) VALUES ($1, $2)`, step.Version, step.Name); err != nil {
			return 0, err
		}
		applied++
	}

	if err = provisionHelp(ctx, tx, catalogue); err != nil {
		return 0, err
	}
	return applied, tx.Commit()
}

// provisionHelp creates published help exactly once; existing rows are never replaced.
func provisionHelp(ctx context.Context, tx *sql.Tx, catalogue *Catalogue) error {
	for _, item := range helpItems {
		if _, err := tx.ExecContext(ctx,
			`INSERT INTO help_content (help_key, context_key, version, updated_at)
			 VALUES ($1, $2, 1, now())
			 ON CONFLICT (help_key) DO NOTHING`,
			item.HelpKey, item.ContextKey); err != nil {
			return err
		}
		for _, language := range supportedLanguages {
			text := catalogue.Help[item.ContextKey][language]
			if text == "" {
				continue
			}
			if _, err := tx.ExecContext(ctx,
				`INSERT INTO help_translation (help_key, language, content)
				 VALUES ($1, $2, $3)
				 ON CONFLICT (help_key, language) DO NOTHING`,
				item.HelpKey, language, text); err != nil {
				return err
			}
		}
	}
	return nil
}

func (store *Store) Help(ctx context.Context, helpKey string) (HelpRecord, bool, error) {
	rows, err := store.db.QueryContext(ctx,
		`SELECT c.context_key, c.version, c.updated_at, t.language, t.content
		 FROM help_content c
		 LEFT JOIN help_translation t ON t.help_key = c.help_key
		 WHERE c.help_key = $1`, helpKey)
	if err != nil {
		return HelpRecord{}, false, err
	}
	defer rows.Close()

	record := HelpRecord{HelpKey: helpKey, Content: map[string]string{}}
	found := false
	for rows.Next() {
		var language, content sql.NullString
		if err := rows.Scan(&record.ContextKey, &record.Version, &record.UpdatedAt, &language, &content); err != nil {
			return HelpRecord{}, false, err
		}
		found = true
		if language.Valid {
			record.Content[language.String] = content.String
		}
	}
	if err := rows.Err(); err != nil {
		return HelpRecord{}, false, err
	}
	return record, found, nil
}
