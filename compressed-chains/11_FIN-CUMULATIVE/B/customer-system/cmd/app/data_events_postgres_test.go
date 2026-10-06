package main

import (
	"database/sql"
	"encoding/json"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
)

func TestDATAEventIdentityKeyMigratesWithoutDuplicateEvents(t *testing.T) {
	s := dataEventTestState(t)
	events := len(s.domainEvents)
	legacy := map[string]string{}
	for key, value := range s.domainFingerprints {
		resource, id := dataEventIdentityParts(key)
		legacy[resource+"\x00"+id] = value
	}
	s.domainFingerprints = legacy
	s.saveLocked()
	if s.dbErr != nil || len(s.domainEvents) != events {
		t.Fatalf("migration duplicated changes: %v, %d -> %d", s.dbErr, events, len(s.domainEvents))
	}
	for key := range s.domainFingerprints {
		if strings.ContainsRune(key, 0) {
			t.Fatal("NUL identity survived migration")
		}
	}
	// Different delimiters inside an ID must never alias another resource pair.
	if dataEventIdentityKey("a", "b:c") == dataEventIdentityKey("a:b", "c") {
		t.Fatal("identity collision")
	}
}

func TestDATAEventsPostgresJSONBPersistsCanonicalSession(t *testing.T) {
	dsn := os.Getenv("TEST_DATA_POSTGRES_DSN")
	if dsn == "" {
		t.Skip("set TEST_DATA_POSTGRES_DSN to an isolated PostgreSQL database")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	if _, err = db.Exec(`CREATE TABLE IF NOT EXISTS sys_state(id INTEGER PRIMARY KEY, payload JSONB NOT NULL); DELETE FROM sys_state`); err != nil {
		t.Fatal(err)
	}
	// The previous representation genuinely fails at the storage boundary.
	if _, err = db.Exec(`SELECT '{"account\u0000id":"hash"}'::jsonb`); err == nil {
		t.Fatal("PostgreSQL unexpectedly accepted a NUL JSONB key")
	}
	s := dataEventTestState(t)
	s.db = db
	s.saveLocked()
	if s.dbErr != nil {
		t.Fatal("JSONB baseline commit failed", s.dbErr)
	}
	mux := http.NewServeMux()
	registerSYSAccounts(s, mux)
	registerSYSSession(s, mux)
	registerSYSProfile(s, mux)
	server := httptest.NewServer(dataRequestSecurity(s, mux))
	defer server.Close()
	t.Setenv("APP_BASE_URL", server.URL)
	t.Setenv("APP_ENV", "")
	jar, _ := cookiejar.New(nil)
	client := &http.Client{Jar: jar}
	call := func(method, path, body string) (int, map[string]any) {
		req, _ := http.NewRequest(method, server.URL+path, strings.NewReader(body))
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Origin", server.URL)
		response, e := client.Do(req)
		if e != nil {
			t.Fatal(e)
		}
		defer response.Body.Close()
		var result map[string]any
		if e = json.NewDecoder(response.Body).Decode(&result); e != nil {
			t.Fatal(e)
		}
		return response.StatusCode, result
	}
	if status, body := call("POST", "/api/v1/accounts", `{"email":"pg@example.test","login_identifier":"pg.resident","display_name":"PG Resident","password":"Aa1!validPassword"}`); status != 202 {
		t.Fatal("register", status, body)
	}
	if status, body := call("POST", "/api/v1/session", `{"login_identifier":"pg.resident","password":"Aa1!validPassword"}`); status != 200 {
		t.Fatal("login", status, body)
	}
	status, body := call("GET", "/api/v1/session", "")
	if status != 200 || body["actor_id"] == "" || body["csrf_token"] == nil {
		t.Fatal("cookie authority lost", status, body, s.dbErr)
	}
	if status, body = call("GET", "/api/v1/account/profile", ""); status != 200 || body["email"] != "pg@example.test" {
		t.Fatal("profile", status, body)
	}
	var persisted persistedState
	var raw []byte
	if err = db.QueryRow(`SELECT payload FROM sys_state WHERE id=1`).Scan(&raw); err != nil {
		t.Fatal(err)
	}
	if err = json.Unmarshal(raw, &persisted); err != nil {
		t.Fatal(err)
	}
	restored := sysTestState(t)
	restored.restore(persisted)
	if len(restored.sessions) != len(s.sessions) || !restored.users["pg@example.test"].Active {
		t.Fatal("durable session/account missing after restore")
	}
	for key := range restored.domainFingerprints {
		if strings.ContainsRune(key, 0) {
			t.Fatal("stored NUL fingerprint")
		}
	}
}
