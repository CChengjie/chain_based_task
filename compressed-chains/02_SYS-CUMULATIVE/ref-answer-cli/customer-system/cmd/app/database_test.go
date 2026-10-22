package main

import (
	"context"
	"database/sql"
	"encoding/json"
	_ "github.com/jackc/pgx/v5/stdlib"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
	"time"
)

func TestStartupMigrationAndProvisionPreserveRecords(t *testing.T) {
	dsn := os.Getenv("DATABASE_TEST_URL")
	if dsn == "" {
		t.Skip("DATABASE_TEST_URL required for PostgreSQL integration")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	cfg, _ := loadConfig()
	s := &state{db: db, config: cfg}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := migrateAndProvision(ctx, s); err != nil {
		t.Fatal(err)
	}
	var exists bool
	if err := db.QueryRowContext(ctx, "SELECT to_regclass('runtime_records') IS NOT NULL").Scan(&exists); err != nil || !exists {
		t.Fatalf("required migration not applied: %v", err)
	}
	var id int64
	if err := db.QueryRowContext(ctx, "INSERT INTO runtime_records(value) VALUES ('retained') RETURNING id").Scan(&id); err != nil {
		t.Fatal(err)
	}
	var count int
	if err := db.QueryRowContext(ctx, "SELECT count(*) FROM help_content").Scan(&count); err != nil || count != len(helpContexts) {
		t.Fatalf("unexpected help records: %d, %v", count, err)
	}
	for key, contextKey := range helpContexts {
		var content string
		if err := db.QueryRowContext(ctx, "SELECT content FROM help_content WHERE help_key=$1", key).Scan(&content); err != nil {
			t.Fatal(err)
		}
		var provisioned map[string]string
		expected := readCatalogue().Help[contextKey]
		if err := json.Unmarshal([]byte(content), &provisioned); err != nil {
			if content != expected["EN"] {
				t.Fatalf("legacy help %s not retained", key)
			}
			continue
		}
		if len(provisioned) != len(expected) {
			t.Fatalf("help %s language count differs", key)
		}
		for language, text := range expected {
			if provisioned[language] != text {
				t.Fatalf("help %s/%s not sourced from catalogue", key, language)
			}
		}
	}
	var before time.Time
	if err := db.QueryRowContext(ctx, "SELECT updated_at FROM help_content WHERE help_key='staff_triage'").Scan(&before); err != nil {
		t.Fatal(err)
	}
	if err := migrateAndProvision(ctx, s); err != nil {
		t.Fatal(err)
	}
	var after time.Time
	var value string
	if err := db.QueryRowContext(ctx, "SELECT updated_at FROM help_content WHERE help_key='staff_triage'").Scan(&after); err != nil {
		t.Fatal(err)
	}
	if !before.Equal(after) {
		t.Fatal("provision replaced existing record")
	}
	if err := db.QueryRowContext(ctx, "SELECT value FROM runtime_records WHERE id=$1", id).Scan(&value); err != nil || value != "retained" {
		t.Fatalf("record lost: %v", err)
	}
}

func TestHelpUsesStoredProvisionedContent(t *testing.T) {
	dsn := os.Getenv("DATABASE_TEST_URL")
	if dsn == "" {
		t.Skip("DATABASE_TEST_URL required for PostgreSQL integration")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	cfg, _ := loadConfig()
	s := &state{db: db, ready: true, config: cfg}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := migrateAndProvision(ctx, s); err != nil {
		t.Fatal(err)
	}
	var original string
	if err := db.QueryRowContext(ctx, "SELECT content FROM help_content WHERE help_key='staff_triage'").Scan(&original); err != nil {
		t.Fatal(err)
	}
	defer db.ExecContext(ctx, "UPDATE help_content SET content=$1 WHERE help_key='staff_triage'", original)
	content := `{"EN":"Previously provisioned help","ES":"Ayuda conservada"}`
	if _, err := db.ExecContext(ctx, "UPDATE help_content SET content=$1 WHERE help_key='staff_triage'", content); err != nil {
		t.Fatal(err)
	}
	if err := migrateAndProvision(ctx, s); err != nil {
		t.Fatal(err)
	}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	for _, language := range []string{"EN", "ES", "VI"} {
		response := httptest.NewRecorder()
		mux.ServeHTTP(response, httptest.NewRequest(http.MethodGet, "/api/v1/public/help/staff_triage?language="+language, nil))
		var body struct {
			Content         string `json:"content"`
			ContentLanguage string `json:"content_language"`
		}
		if err := json.Unmarshal(response.Body.Bytes(), &body); err != nil {
			t.Fatal(err)
		}
		expected, contentLanguage := "Previously provisioned help", "EN"
		if language == "ES" {
			expected, contentLanguage = "Ayuda conservada", "ES"
		}
		if response.Code != http.StatusOK || body.Content != expected || body.ContentLanguage != contentLanguage {
			t.Fatalf("stored help ignored or replaced (%s): %s", language, response.Body.String())
		}
	}
}
