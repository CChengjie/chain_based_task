package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestDATAFieldTypes(t *testing.T) {
	for _, tc := range []struct {
		kind           string
		valid, invalid any
	}{{"TEXT", "text", 1}, {"INTEGER", float64(3), 3.5}, {"DECIMAL", 3.5, "3.5"}, {"BOOLEAN", true, "true"}, {"DATE", "2026-10-16", "2026-02-30"}, {"DATETIME", "2026-10-16T01:02:03Z", "yesterday"}, {"REFERENCE", "opaque", true}, {"JSON", map[string]any{"k": "v"}, make(chan int)}} {
		if !dataTypeValid(tc.kind, tc.valid) || dataTypeValid(tc.kind, tc.invalid) {
			t.Fatalf("incorrect %s field validation", tc.kind)
		}
	}
}
func TestDATARecordTimeVersionAndEvents(t *testing.T) {
	s := sysTestState(t)
	s.users["resident@example.test"] = user{ID: "opaque", Email: "resident@example.test", ActorType: "constituent", CreatedAt: "2020-01-01T00:00:00Z", Active: true}
	if e := s.persistLocked(); e != nil {
		t.Fatal(e)
	}
	first := s.data.Records["account/resident@example.test"]
	if first.UpdatedAt != first.CreatedAt || first.CreatedAt != "2020-01-01T00:00:00Z" || first.Version != 1 {
		t.Fatal(first)
	}
	count := len(s.data.Events)
	if e := s.persistLocked(); e != nil {
		t.Fatal(e)
	}
	if len(s.data.Events) != count {
		t.Fatal("read/restart created event")
	}
	u := s.users["resident@example.test"]
	u.DisplayName = "changed"
	s.users[u.Email] = u
	if e := s.persistLocked(); e != nil {
		t.Fatal(e)
	}
	next := s.data.Records["account/"+u.Email]
	if next.ID != first.ID || next.CreatedAt != first.CreatedAt || next.UpdatedAt == first.UpdatedAt || next.Version <= first.Version || len(s.data.Events) != count+1 {
		t.Fatal("change identity/time/event", next)
	}
	loaded := sysTestState(t)
	loaded.dataPath = s.dataPath
	loaded.load()
	if !reflect.DeepEqual(s.data, loaded.data) {
		t.Fatal("DATA state not restored")
	}
}
func TestDATAEventCommitFailureRollsBackBusinessAndLog(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	var before int
	if e := db.QueryRow(`SELECT count(*) FROM data_events`).Scan(&before); e != nil {
		t.Fatal(e)
	}
	if _, e := db.Exec(`CREATE FUNCTION reject_data_event_commit() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NEW.payload->>'change_kind'='UPDATED' THEN RAISE EXCEPTION 'deferred event commit rejected'; END IF;
            RETURN NEW;
        END $$;
        CREATE CONSTRAINT TRIGGER reject_test_event AFTER INSERT ON data_events
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION reject_data_event_commit()`); e != nil {
		t.Fatal(e)
	}
	var email string
	for key := range s.users {
		email = key
		break
	}
	old := s.users[email]
	request := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		u := s.users[email]
		u.DisplayName = "must rollback"
		s.users[email] = u
		if err := s.prepareDATARecordsLocked(); err != nil {
			s.transactionError = err
		}
		s.saveLocked()
		s.mu.Unlock()
		w.WriteHeader(200)
	})
	w := httptest.NewRecorder()
	transactionalRequests(s, request).ServeHTTP(w, httptest.NewRequest("PATCH", "/api/v1/account/profile", nil))
	if w.Code != 503 || s.users[email].DisplayName != old.DisplayName {
		t.Fatal("commit error escaped", w.Code)
	}
	var after int
	if e := db.QueryRow(`SELECT count(*) FROM data_events`).Scan(&after); e != nil || before != after {
		t.Fatal("partial event", before, after, e)
	}
	if record := s.committedDATARecords["account/"+email]; record.Version != old.Version || record.Fields["display_name"] != old.DisplayName {
		t.Fatal("failed commit advanced the committed account baseline", record)
	}
	if _, err := db.Exec(`DROP TRIGGER reject_test_event ON data_events`); err != nil {
		t.Fatal(err)
	}
	w = httptest.NewRecorder()
	transactionalRequests(s, request).ServeHTTP(w, httptest.NewRequest("PATCH", "/api/v1/account/profile", nil))
	if w.Code != 200 {
		t.Fatal("retry after failed commit was not acknowledged", w.Code, w.Body.String())
	}
	var storedVersion int
	var storedName, legacyName string
	if err := db.QueryRow(`SELECT version, fields->>'display_name' FROM data_records WHERE model='account' AND id=$1`, old.ID).Scan(&storedVersion, &storedName); err != nil || storedVersion != old.Version+1 || storedName != "must rollback" {
		t.Fatalf("retry skipped the typed record: version=%d name=%q err=%v", storedVersion, storedName, err)
	}
	if err := db.QueryRow(`SELECT payload->>'DisplayName' FROM sys_accounts WHERE id=$1`, email).Scan(&legacyName); err != nil || legacyName != storedName {
		t.Fatalf("retry skipped the account representation: name=%q err=%v", legacyName, err)
	}
	if err := db.QueryRow(`SELECT count(*) FROM data_events`).Scan(&after); err != nil || after != before+1 {
		t.Fatal("retry did not commit exactly one event", before, after, err)
	}
}

func TestDATASeparateProcessesRefreshCommittedState(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	server := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(server)
	cli := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(cli)
	if !server.ready.Load() || !cli.ready.Load() {
		t.Fatal("initialization failed")
	}
	change := func(s *state, key string) {
		w := httptest.NewRecorder()
		transactionalRequests(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			s.mu.Lock()
			s.values["legacy-setting/"+key] = key
			s.saveLocked()
			s.mu.Unlock()
			w.WriteHeader(200)
		})).ServeHTTP(w, httptest.NewRequest("POST", "/change", nil))
		if w.Code != 200 {
			t.Fatal(w.Code, w.Body.String())
		}
	}
	change(cli, "cli-committed")
	change(server, "http-committed")
	change(cli, "cli-next")
	if cli.values["legacy-setting/http-committed"] != "http-committed" || server.values["legacy-setting/cli-committed"] != "cli-committed" {
		t.Fatal("one process overwrote another process's committed records")
	}
	restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	for _, key := range []string{"cli-committed", "http-committed", "cli-next"} {
		if restarted.values["legacy-setting/"+key] != key {
			t.Fatal("lost", key)
		}
	}
}

func TestDATAPostgreSQLPersistsListAndExportCursors(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	actor := ""
	for email := range s.users {
		if s.hasRole(email, "platform_administrator") {
			actor = email
		}
	}
	s.sessions["cursor-session"] = actor
	s.sessionTimes["cursor-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	h := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	export := transactionalRequests(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		dataExportLocked(w, r, s, "local-operator", "accounts")
	}))
	for _, path := range []string{"/api/gateway/events", "/api/v1/staff/audit-events", "/api/v1/export/accounts"} {
		var handler http.Handler = h
		if strings.Contains(path, "/export/") {
			handler = export
		}
		call := func(token string) map[string]any {
			r := httptest.NewRequest("GET", path+"?page_size=1&page_token="+url.QueryEscape(token), nil)
			r.AddCookie(&http.Cookie{Name: "city311_session", Value: "cursor-session"})
			w := httptest.NewRecorder()
			handler.ServeHTTP(w, r)
			if w.Code != 200 {
				t.Fatalf("%s cursor transaction: %d %s err=%v", path, w.Code, w.Body.String(), s.dbErr)
			}
			var b map[string]any
			if err := json.Unmarshal(w.Body.Bytes(), &b); err != nil {
				t.Fatal(err)
			}
			return b
		}
		first := call("")
		token, ok := first["next_page_token"].(string)
		if !ok || token == "" {
			t.Fatal("missing cursor", path)
		}
		next := call(token)
		if len(next["items"].([]any)) != 1 || reflect.DeepEqual(next["items"], first["items"]) {
			t.Fatal("pagination repeated/omitted row", path)
		}
	}
}

func TestDATAHealthOutageResponseDoesNotWaitForBusinessLock(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx, requests: map[metricKey]uint64{}}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	if err := db.Close(); err != nil {
		t.Fatal(err)
	}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	handler := requestID(metrics(s, transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))))
	done := make(chan int, 1)
	s.mu.Lock()
	go func() {
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, httptest.NewRequest("GET", "/healthz", nil))
		done <- w.Code
	}()
	select {
	case code := <-done:
		s.mu.Unlock()
		if code != 503 {
			t.Fatal("outage status", code)
		}
	case <-time.After(time.Second):
		s.mu.Unlock()
		<-done
		t.Fatal("health deadline includes unrelated business-state lock")
	}
}

func TestDATACommitCancelsWithRequestOrShutdown(t *testing.T) {
	for _, kind := range []string{"request", "shutdown"} {
		t.Run(kind, func(t *testing.T) {
			db := isolatedSYSDatabase(t)
			lifetime, stop := context.WithCancel(context.Background())
			defer stop()
			s := &state{db: db, ctx: lifetime, stop: make(chan struct{}), dataPath: t.TempDir()}
			initializeDatabase(s)
			if !s.ready.Load() {
				t.Fatal(s.dbErr)
			}
			requestContext, cancel := context.WithCancel(context.Background())
			defer cancel()
			request := httptest.NewRequest("POST", "/cancel-commit", nil).WithContext(requestContext)
			response := httptest.NewRecorder()
			handler := transactionalRequests(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				s.mu.Lock()
				s.values["legacy-setting/cancelled"] = "must not commit"
				s.mu.Unlock()
				if kind == "request" {
					cancel()
				} else {
					stop()
				}
				w.WriteHeader(200)
			}))
			handler.ServeHTTP(response, request)
			if response.Code != 503 || s.values["legacy-setting/cancelled"] != "" {
				t.Fatal("cancelled transaction acknowledged or retained", response.Code)
			}
			var count int
			if err := db.QueryRow(`SELECT count(*) FROM sys_records WHERE id='legacy-setting/cancelled'`).Scan(&count); err != nil || count != 0 {
				t.Fatal("cancelled commit persisted", count, err)
			}
		})
	}
}

func TestDATAIdleWorkersDoNotReloadBusinessState(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	for _, worker := range []struct {
		name string
		run  func(*state)
	}{{"import", processDATAImports}, {"mail", processMailDue}} {
		t.Run(worker.name, func(t *testing.T) {
			s.txMu.Lock()
			done := make(chan struct{})
			go func() { worker.run(s); close(done) }()
			select {
			case <-done:
				s.txMu.Unlock()
			case <-time.After(time.Second):
				s.txMu.Unlock()
				<-done
				t.Fatal("idle worker entered full business transaction")
			}
		})
	}
}
