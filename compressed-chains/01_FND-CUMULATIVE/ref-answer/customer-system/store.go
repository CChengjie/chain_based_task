package main

import (
	"context"
	"database/sql"
	"embed"
	"encoding/json"
	"fmt"
	"sync/atomic"
	"time"

	_ "github.com/lib/pq"
)

//go:embed annexes/translation-catalogue.json migrations/*.sql
var assets embed.FS

var helpKeys = map[string]string{
	"public_request_submission": "public.request.submit",
	"anonymous_status_lookup":   "public.request.lookup",
	"staff_triage":              "staff.request.triage",
	"reassignment":              "staff.request.reassign",
	"bulk_update":               "staff.request.bulk-update",
	"workflow_authoring":        "admin.workflow.author",
	"report_creation":           "staff.report.create",
	"branding_publication":      "admin.branding.publish",
}

var vocabularyValues = map[string][]string{
	"service_request_status": {"DRAFT", "SUBMITTED", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"},
	"source_channel":         {"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"},
	"origin_class":           {"EXTERNAL", "INTERNAL"},
	"relationship_type":      {"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"},
	"reminder_status":        {"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"},
	"reminder_channel":       {"EMAIL", "IN_APP"},
	"language":               {"EN", "ES", "VI"},
	"custom_field_type":      {"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"},
}

type catalogue struct {
	Help   map[string]map[string]string `json:"help"`
	Status map[string]map[string]string `json:"service_request_status"`
}

type store struct {
	db    *sql.DB
	ready atomic.Bool
}

func openStore(connection string) (*store, error) {
	db, err := sql.Open("postgres", connection)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(12)
	db.SetMaxIdleConns(4)
	return &store{db: db}, nil
}

func (storage *store) provision(ctx context.Context) error {
	data, err := assets.ReadFile("annexes/translation-catalogue.json")
	if err != nil {
		return err
	}
	var translations catalogue
	if err = json.Unmarshal(data, &translations); err != nil {
		return err
	}
	migration, err := assets.ReadFile("migrations/001_foundation.sql")
	if err != nil {
		return err
	}
	transaction, err := storage.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer transaction.Rollback()
	if _, err = transaction.ExecContext(ctx, "SELECT pg_advisory_xact_lock(311202601)"); err != nil {
		return err
	}
	if _, err = transaction.ExecContext(ctx, string(migration)); err != nil {
		return err
	}
	for key, contextKey := range helpKeys {
		if translations.Help[contextKey]["EN"] == "" {
			return fmt.Errorf("missing English help")
		}
		encoded, _ := json.Marshal(translations.Help[contextKey])
		if _, err = transaction.ExecContext(ctx, "INSERT INTO help_content(help_key, context_key, translations) VALUES ($1,$2,$3) ON CONFLICT DO NOTHING", key, contextKey, string(encoded)); err != nil {
			return err
		}
	}
	for _, value := range vocabularyValues["service_request_status"] {
		if translations.Status[value]["EN"] == "" {
			return fmt.Errorf("missing English status")
		}
		encoded, _ := json.Marshal(translations.Status[value])
		if _, err = transaction.ExecContext(ctx, "INSERT INTO status_labels(value, translations) VALUES ($1,$2) ON CONFLICT DO NOTHING", value, string(encoded)); err != nil {
			return err
		}
	}
	return transaction.Commit()
}

func (storage *store) maintain(ctx context.Context) {
	for {
		attempt, cancel := context.WithTimeout(ctx, 3*time.Second)
		err := storage.provision(attempt)
		cancel()
		if err == nil {
			storage.ready.Store(true)
			return
		}
		select {
		case <-ctx.Done():
			return
		case <-time.After(time.Second):
		}
	}
}

func (storage *store) healthy(ctx context.Context) bool {
	return storage.ready.Load() && storage.db.PingContext(ctx) == nil
}

func translated(texts map[string]string, selected string) (string, string) {
	if text := texts[selected]; text != "" {
		return text, selected
	}
	return texts["EN"], "EN"
}
