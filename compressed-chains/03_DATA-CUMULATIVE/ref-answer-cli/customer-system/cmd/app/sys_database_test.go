package main

import (
	"c311-ref-stage/migrations"
	"context"
	"database/sql"
	"fmt"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"reflect"
	"testing"
	"time"
)

func TestSYSStateMigratesToPostgreSQLAndSurvivesRestart(t *testing.T) {
	db := isolatedSYSDatabase(t)
	dataPath := t.TempDir()
	legacy := sysTestState(t)
	legacy.dataPath = dataPath
	legacy.values["legacy"] = "before-migration"
	legacy.saveLocked()
	legacyBytes, err := os.ReadFile(filepath.Join(dataPath, "state.json"))
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	first := &state{db: db, dataPath: dataPath, stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(first)
	if !first.ready || first.values["legacy"] != "before-migration" {
		t.Fatalf("legacy state not imported: ready=%v values=%v err=%v", first.ready, first.values, first.dbErr)
	}
	first.mu.Lock()
	first.values["legacy"] = "after-migration"
	first.saveLocked()
	first.mu.Unlock()
	if current, err := os.ReadFile(filepath.Join(dataPath, "state.json")); err != nil || string(current) != string(legacyBytes) {
		t.Fatalf("PostgreSQL write changed legacy file: %v", err)
	}
	restarted := &state{db: db, dataPath: dataPath, stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	if !restarted.ready || restarted.values["legacy"] != "after-migration" {
		t.Fatalf("restart did not load PostgreSQL state: ready=%v values=%v err=%v", restarted.ready, restarted.values, restarted.dbErr)
	}
	var migrationCount int
	if err := db.QueryRow(`SELECT count(*) FROM schema_migrations WHERE version = '002_sys_state'`).Scan(&migrationCount); err != nil || migrationCount != 1 {
		t.Fatalf("migration record: count=%d err=%v", migrationCount, err)
	}
}

func isolatedSYSDatabase(t *testing.T) *sql.DB {
	t.Helper()
	dsn := os.Getenv("SYS_TEST_DATABASE_URL")
	if dsn == "" {
		t.Skip("set SYS_TEST_DATABASE_URL to an isolated PostgreSQL database")
	}
	admin, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	id, _ := newSessionToken()
	schema := "test_" + id[:16]
	if _, err = admin.Exec(`CREATE SCHEMA ` + schema); err != nil {
		t.Fatal(err)
	}
	parsed, err := url.Parse(dsn)
	if err != nil {
		t.Fatal(err)
	}
	query := parsed.Query()
	query.Set("search_path", schema)
	parsed.RawQuery = query.Encode()
	db, err := sql.Open("pgx", parsed.String())
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = db.Close(); _, _ = admin.Exec(`DROP SCHEMA ` + schema + ` CASCADE`); _ = admin.Close() })
	return db
}
func TestFailedCommitDoesNotReleaseSuccessOrMutateProduct(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready {
		t.Fatal(s.dbErr)
	}
	if _, err := db.Exec(`ALTER TABLE sys_records ADD CONSTRAINT test_failed_commit CHECK(id <> 'should-rollback')`); err != nil {
		t.Fatal(err)
	}
	next := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		s.values["should-rollback"] = "value"
		s.recordLocked("", "test", "account.changed", nil)
		s.saveLocked()
		s.mu.Unlock()
		w.Header().Set("Set-Cookie", "should-not-escape")
		w.WriteHeader(201)
		_, _ = fmt.Fprint(w, "success")
	})
	recorder := httptest.NewRecorder()
	s.requests = map[metricKey]uint64{}
	metrics(s, transactionalRequests(s, next)).ServeHTTP(recorder, httptest.NewRequest("POST", "/transaction", nil))
	for key := range s.requests {
		if key.status != 503 {
			t.Fatalf("metrics recorded uncommitted response status %d", key.status)
		}
	}
	if recorder.Code != 503 || recorder.Header().Get("Set-Cookie") != "" || s.values["should-rollback"] != "" {
		t.Fatalf("failed commit leaked success: %d %s", recorder.Code, recorder.Body.String())
	}
	var count int
	if err := db.QueryRow(`SELECT count(*) FROM sys_records WHERE id='should-rollback'`).Scan(&count); err != nil || count != 0 {
		t.Fatalf("database mutation persisted %d %v", count, err)
	}
}

func TestSYSProvisionedRecordsKeepIdentityValuesAndTimes(t *testing.T) {
	db := isolatedSYSDatabase(t)
	t.Setenv("SEED_STAFF_PASSWORD", "Original-Seed-Password-123")
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	first := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(first)
	if !first.ready || len(first.users) != 8 {
		t.Fatalf("initial provisioning: ready=%v accounts=%d error=%v", first.ready, len(first.users), first.dbErr)
	}
	var owner string
	for email, account := range first.users {
		owner = email
		account.PasswordHash, _ = hashPassword("Changed-Account-Password-456")
		account.DisplayName = "Changed account name"
		first.users[email] = account
		break
	}
	brand, _ := first.content("BRANDING", "")
	brand.Draft["organisation_name"] = "Changed draft brand"
	brand.Published = copyContent(brand.Draft)
	brand.Version = 2
	brand.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)
	brand.History = []contentPublication{{Version: 2, PublishedAt: brand.UpdatedAt, PublishedBy: first.users[owner].ID, State: copyContent(brand.Published)}}
	first.putContent(brand)
	content, _ := first.content("CONTENT", "HOME")
	content.Draft["EN"] = "Changed home draft"
	first.putContent(content)
	help, _ := first.content("HELP", "staff_triage")
	help.Published["EN"] = "Changed published help"
	first.putContent(help)
	first.values["directory/departments"] = `[{"code":"STREETS","name":"Changed department"}]`
	first.values["directory/districts"] = `[{"code":"NORTH","name":"Changed district"}]`
	now := time.Now().UTC()
	first.attachments["staged-id"] = attachment{ID: "staged-id", Name: "saved.txt", Owner: owner, MediaType: "text/plain", ContentBase64: "c2F2ZWQ=", TokenDigest: resetTokenDigest("receipt"), ExpiresAt: now.Add(time.Hour)}
	first.sessions["persistent-session"] = owner
	first.sessionTimes["persistent-session"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	first.resetTokens[resetTokenDigest("reset")] = resetToken{Email: owner, ExpiresAt: now.Add(15 * time.Minute)}
	if err := first.persistLocked(); err != nil {
		t.Fatal(err)
	}
	snapshot := func() map[string]string {
		t.Helper()
		out := map[string]string{}
		for _, table := range []string{"sys_accounts", "sys_attachments", "sys_records", "sys_sessions", "sys_reset_tokens", "sys_audit"} {
			rows, err := db.Query(`SELECT id,row_to_json(r)::text FROM ` + table + ` r ORDER BY id`)
			if err != nil {
				t.Fatal(err)
			}
			for rows.Next() {
				var id, value string
				if err := rows.Scan(&id, &value); err != nil {
					t.Fatal(err)
				}
				out[table+"/"+id] = value
			}
			if err := rows.Err(); err != nil {
				t.Fatal(err)
			}
			_ = rows.Close()
		}
		return out
	}
	before := snapshot()
	t.Setenv("SEED_STAFF_PASSWORD", "Replacement-Seed-Password-789")
	for i := 0; i < 2; i++ {
		restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
		initializeDatabase(restarted)
		if !restarted.ready || len(restarted.users) != 8 {
			t.Fatalf("repeat provisioning %d: ready=%v accounts=%d error=%v", i, restarted.ready, len(restarted.users), restarted.dbErr)
		}
		after := snapshot()
		if !reflect.DeepEqual(before, after) {
			for key, value := range before {
				if after[key] != value {
					t.Logf("changed row %s", key)
				}
			}
			t.Fatalf("repeat provisioning %d changed a stored identifier, value, timestamp, or record count", i)
		}
	}
}

func TestSYSHealthWaitsForProvisioningCommit(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	entries, err := migrations.Files.ReadDir(".")
	if err != nil {
		t.Fatal(err)
	}
	for _, entry := range entries {
		data, err := migrations.Files.ReadFile(entry.Name())
		if err != nil {
			t.Fatal(err)
		}
		if _, err = db.ExecContext(ctx, string(data)); err != nil {
			t.Fatal(err)
		}
	}
	key := time.Now().UnixNano()
	if _, err := db.ExecContext(ctx, fmt.Sprintf(`CREATE FUNCTION wait_for_provisioning_test() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN PERFORM pg_advisory_xact_lock(%d); RETURN NEW; END $$; CREATE TRIGGER wait_for_provisioning_test BEFORE INSERT ON sys_accounts FOR EACH ROW EXECUTE FUNCTION wait_for_provisioning_test()`, key)); err != nil {
		t.Fatal(err)
	}
	blocker, err := db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer blocker.Rollback()
	if _, err := blocker.ExecContext(ctx, `SELECT pg_advisory_xact_lock($1)`, key); err != nil {
		t.Fatal(err)
	}
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	finished := make(chan struct{})
	go func() { initializeDatabase(s); close(finished) }()
	// Race instrumentation makes the eight password hashes slower; the gate
	// assertion starts only after PostgreSQL confirms entry into provisioning.
	deadline := time.Now().Add(15 * time.Second)
	for {
		var waiting bool
		if err := db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE wait_event='advisory' AND query LIKE 'INSERT INTO sys_accounts%')`).Scan(&waiting); err != nil {
			t.Fatal(err)
		}
		if waiting {
			break
		}
		if time.Now().After(deadline) {
			t.Fatal("did not observe provisioning blocked at account insertion")
		}
		time.Sleep(10 * time.Millisecond)
	}
	mux := http.NewServeMux()
	registerFND01(s, mux)
	health := make(chan int, 1)
	go func() {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("GET", "/healthz", nil))
		health <- w.Code
	}()
	select {
	case code := <-health:
		if code == 200 {
			t.Fatal("healthy before provisioning commit")
		}
	case <-time.After(100 * time.Millisecond):
		// A pending health response is not a healthy result.
	}
	if err := blocker.Rollback(); err != nil {
		t.Fatal(err)
	}
	select {
	case <-finished:
	case <-ctx.Done():
		t.Fatal("initialization did not recover after provisioning was unblocked")
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest("GET", "/healthz", nil))
	if w.Code != 200 {
		t.Fatalf("not healthy after provisioning commit: %d", w.Code)
	}
	var count int
	if err := db.QueryRowContext(ctx, `SELECT count(*) FROM sys_accounts`).Scan(&count); err != nil || count != 8 {
		t.Fatalf("account provisioning incomplete: %d %v", count, err)
	}
}
