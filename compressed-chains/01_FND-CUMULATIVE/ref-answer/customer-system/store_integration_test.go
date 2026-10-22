package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/url"
	"os"
	"reflect"
	"strings"
	"testing"
	"time"
)

func integrationStore(t *testing.T) *store {
	t.Helper()
	connection := os.Getenv("TEST_DATABASE_URL")
	if connection == "" {
		t.Skip("integration requires TEST_DATABASE_URL pointing to isolated PostgreSQL; not counted as an integration pass")
	}
	root, err := openStore(connection)
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	schema := fmt.Sprintf("test_%d", time.Now().UnixNano())
	if _, err = root.db.ExecContext(ctx, "CREATE SCHEMA "+schema); err != nil {
		t.Fatal(err)
	}
	parsed, err := url.Parse(connection)
	if err != nil {
		t.Fatal(err)
	}
	query := parsed.Query()
	query.Set("search_path", schema)
	parsed.RawQuery = query.Encode()
	storage, err := openStore(parsed.String())
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		storage.db.Close()
		cleanup, stop := context.WithTimeout(context.Background(), 5*time.Second)
		defer stop()
		if _, err := root.db.ExecContext(cleanup, "DROP SCHEMA "+schema+" CASCADE"); err != nil {
			t.Error(err)
		}
		root.db.Close()
	})
	return storage
}

func TestPostgresProvisionAndAllContent(t *testing.T) {
	storage := integrationStore(t)
	ctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
	defer cancel()
	if storage.healthy(ctx) {
		t.Fatal("healthy before provisioning")
	}
	if err := storage.provision(ctx); err != nil {
		t.Fatal(err)
	}
	storage.ready.Store(true)
	if !storage.healthy(ctx) {
		t.Fatal("not healthy after provisioning")
	}
	app := testApplication(io.Discard)
	app.storage = storage
	raw, err := assets.ReadFile("annexes/translation-catalogue.json")
	if err != nil {
		t.Fatal(err)
	}
	var expected catalogue
	if err = json.Unmarshal(raw, &expected); err != nil {
		t.Fatal(err)
	}
	expectedHelp := map[string]string{
		"public_request_submission": "public.request.submit", "anonymous_status_lookup": "public.request.lookup", "staff_triage": "staff.request.triage", "reassignment": "staff.request.reassign", "bulk_update": "staff.request.bulk-update", "workflow_authoring": "admin.workflow.author", "report_creation": "staff.report.create", "branding_publication": "admin.branding.publish",
	}
	snapshots := map[string]string{}
	for key, contextKey := range expectedHelp {
		for _, language := range []string{"EN", "ES", "VI"} {
			response := perform(app, "GET", "/api/v1/public/help/"+key+"?language="+language, "")
			if response.Code != 200 {
				t.Fatal(response.Body.String())
			}
			var item struct {
				HelpKey         string `json:"help_key"`
				ContextKey      string `json:"context_key"`
				Language        string
				ContentLanguage string `json:"content_language"`
				Content         string
				Version         int
				UpdatedAt       string `json:"updated_at"`
			}
			if err = json.Unmarshal(response.Body.Bytes(), &item); err != nil {
				t.Fatal(err)
			}
			contentLanguage := language
			if expected.Help[contextKey][language] == "" {
				contentLanguage = "EN"
			}
			if item.HelpKey != key || item.ContextKey != contextKey || item.Language != language || item.ContentLanguage != contentLanguage || item.Content != expected.Help[contextKey][contentLanguage] || item.Version < 1 {
				t.Fatalf("incorrect help %s %s: %+v", key, language, item)
			}
			if _, err = time.Parse(time.RFC3339Nano, item.UpdatedAt); err != nil {
				t.Fatal(err)
			}
			snapshots[key+language] = response.Body.String()
		}
	}
	expectedVocabulary := map[string][]string{
		"service_request_status": {"DRAFT", "SUBMITTED", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"},
		"source_channel":         {"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"},
		"origin_class":           {"EXTERNAL", "INTERNAL"},
		"relationship_type":      {"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"},
		"reminder_status":        {"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"},
		"reminder_channel":       {"EMAIL", "IN_APP"}, "language": {"EN", "ES", "VI"},
		"custom_field_type": {"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"},
	}
	for _, language := range []string{"EN", "ES", "VI"} {
		response := perform(app, "GET", "/api/v1/public/vocabularies?language="+language, "")
		if response.Code != 200 {
			t.Fatal(response.Body.String())
		}
		var body struct {
			Language     string
			Vocabularies map[string][]map[string]string
		}
		if err = json.Unmarshal(response.Body.Bytes(), &body); err != nil {
			t.Fatal(err)
		}
		if body.Language != language || len(body.Vocabularies) != len(expectedVocabulary) {
			t.Fatal("incorrect vocabulary membership or language")
		}
		for name, expectedValues := range expectedVocabulary {
			items := body.Vocabularies[name]
			values := []string{}
			for _, item := range items {
				value := item["value"]
				values = append(values, value)
				if name == "service_request_status" {
					labelLanguage := language
					if expected.Status[value][language] == "" {
						labelLanguage = "EN"
					}
					if len(item) != 3 || item["label_language"] != labelLanguage || item["label"] != expected.Status[value][labelLanguage] {
						t.Fatal("incorrect status label", item)
					}
				} else if len(item) != 1 {
					t.Fatal("unexpected item fields")
				}
			}
			if !reflect.DeepEqual(values, expectedValues) {
				t.Fatal("incorrect vocabulary order", name, values)
			}
		}
	}
	fingerprint := func() string {
		var data string
		if err := storage.db.QueryRowContext(ctx, "SELECT json_agg(row_to_json(records) ORDER BY id)::text FROM help_content records").Scan(&data); err != nil {
			t.Fatal(err)
		}
		return data
	}
	before := fingerprint()
	for count := 0; count < 3; count++ {
		if err := storage.provision(ctx); err != nil {
			t.Fatal(err)
		}
	}
	if fingerprint() != before {
		t.Fatal("provision changed committed identity/content/version/timestamps")
	}
	for key := range expectedHelp {
		for _, language := range []string{"EN", "ES", "VI"} {
			if response := perform(app, "GET", "/api/v1/public/help/"+key+"?language="+language, ""); response.Body.String() != snapshots[key+language] {
				t.Fatal("response changed on reprovision")
			}
		}
	}
	if _, err = storage.db.ExecContext(ctx, "UPDATE help_content SET version=7, translations=jsonb_set(translations,'{EN}', '\"Committed edit\"') WHERE help_key='staff_triage'"); err != nil {
		t.Fatal(err)
	}
	before = fingerprint()
	if err = storage.provision(ctx); err != nil {
		t.Fatal(err)
	}
	if fingerprint() != before {
		t.Fatal("provision overwrote edited record")
	}
}

func TestPostgresTransactionsTimeoutAndRecovery(t *testing.T) {
	storage := integrationStore(t)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	lock, err := storage.db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = lock.ExecContext(ctx, "SELECT pg_advisory_xact_lock(311202601)"); err != nil {
		t.Fatal(err)
	}
	attempt, stop := context.WithTimeout(ctx, 150*time.Millisecond)
	err = storage.provision(attempt)
	stop()
	if err == nil || storage.healthy(ctx) {
		t.Fatal("migration lock did not block readiness")
	}
	lock.Rollback()
	storage.maintain(ctx)
	if !storage.healthy(ctx) {
		t.Fatal("migration retry did not recover")
	}
	app := testApplication(io.Discard)
	app.storage = storage
	lock, err = storage.db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = lock.ExecContext(ctx, "LOCK TABLE help_content IN ACCESS EXCLUSIVE MODE"); err != nil {
		t.Fatal(err)
	}
	started := time.Now()
	response := perform(app, "GET", "/api/v1/public/help/staff_triage", "")
	elapsed := time.Since(started)
	if response.Code != 503 || elapsed > 4*time.Second || !strings.Contains(response.Body.String(), "TEMPORARILY_UNAVAILABLE") {
		t.Fatal("blocked query not bounded", response.Code, elapsed)
	}
	lock.Rollback()
	if response = perform(app, "GET", "/api/v1/public/help/staff_triage", ""); response.Code != 200 {
		t.Fatal("query did not recover")
	}
}
