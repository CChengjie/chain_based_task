package main

import (
	"context"
	"math"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func sessionRefreshFixture(t *testing.T) *state {
	t.Helper()
	s := mailDueFixture(t, isolatedSYSDatabase(t))
	dynamicAuthorizationSession(s, "refresh-admin", user{ID: "refresh-admin-id", Email: "refresh-admin", Active: true, ActorType: "staff", Roles: []string{"platform_administrator"}})
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	return s
}

func sessionRefreshHandler(s *state, change func()) http.Handler {
	return transactionalRequests(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := requireRoleLocked(w, r, s, "platform_administrator"); !ok {
			return
		}
		if change != nil {
			change()
		}
		w.Header().Set("Set-Cookie", "success-only=1")
		jsonResponse(w, 200, map[string]bool{"ok": true})
	}))
}

func TestUnchangedRequestPersistsOnlySessionRefresh(t *testing.T) {
	s := sessionRefreshFixture(t)
	before := s.sessionTimes["refresh-admin"]
	var metadata string
	if err := s.db.QueryRow(`SELECT payload::text FROM sys_records WHERE id='__metadata'`).Scan(&metadata); err != nil {
		t.Fatal(err)
	}
	if _, err := s.db.Exec(`CREATE FUNCTION reject_business_refresh() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'read-only request rewrote business state'; END $$; CREATE TRIGGER reject_business_refresh BEFORE UPDATE OR DELETE ON sys_records FOR EACH ROW EXECUTE FUNCTION reject_business_refresh()`); err != nil {
		t.Fatal(err)
	}
	got := dynamicAuthorizationCall(sessionRefreshHandler(s, nil), "GET", "/read", "", "refresh-admin")
	if got.Code != 200 {
		t.Fatalf("unchanged authenticated request: %d %s", got.Code, got.Body.String())
	}
	var createdRaw, lastUsedRaw string
	if err := s.db.QueryRow(`SELECT payload#>>'{Lifetime,created_at}',payload#>>'{Lifetime,last_used}' FROM sys_sessions WHERE id='refresh-admin'`).Scan(&createdRaw, &lastUsedRaw); err != nil {
		t.Fatal(err)
	}
	created, err := time.Parse(time.RFC3339Nano, createdRaw)
	if err != nil {
		t.Fatal(err)
	}
	lastUsed, err := time.Parse(time.RFC3339Nano, lastUsedRaw)
	if err != nil {
		t.Fatal(err)
	}
	if !created.Equal(before.CreatedAt) || !lastUsed.After(before.LastUsed) {
		t.Fatalf("session refresh not committed: created=%s lastUsed=%s before=%s", created, lastUsed, before.LastUsed)
	}
	var after string
	if err := s.db.QueryRow(`SELECT payload::text FROM sys_records WHERE id='__metadata'`).Scan(&after); err != nil || after != metadata {
		t.Fatal("unchanged request changed business metadata", err)
	}
}

func TestSessionRefreshFailureAndCancellationDoNotReleaseSuccess(t *testing.T) {
	for _, mode := range []string{"statement-failure", "commit-failure", "request-cancellation"} {
		t.Run(mode, func(t *testing.T) {
			s := sessionRefreshFixture(t)
			beforeTime := s.sessionTimes["refresh-admin"]
			var before string
			if err := s.db.QueryRow(`SELECT payload::text FROM sys_sessions WHERE id='refresh-admin'`).Scan(&before); err != nil {
				t.Fatal(err)
			}
			ctx, cancel := context.WithCancel(context.Background())
			defer cancel()
			var change func()
			if mode == "request-cancellation" {
				change = cancel
			} else {
				if _, err := s.db.Exec(`CREATE FUNCTION reject_session_refresh() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'session storage unavailable'; END $$`); err != nil {
					t.Fatal(err)
				}
				trigger := `CREATE TRIGGER reject_session_refresh BEFORE UPDATE ON sys_sessions FOR EACH ROW EXECUTE FUNCTION reject_session_refresh()`
				if mode == "commit-failure" {
					trigger = `CREATE CONSTRAINT TRIGGER reject_session_refresh AFTER UPDATE ON sys_sessions DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION reject_session_refresh()`
				}
				if _, err := s.db.Exec(trigger); err != nil {
					t.Fatal(err)
				}
			}
			request := httptest.NewRequest("GET", "/read", nil).WithContext(ctx)
			request.AddCookie(&http.Cookie{Name: "city311_session", Value: "refresh-admin"})
			response := httptest.NewRecorder()
			sessionRefreshHandler(s, change).ServeHTTP(response, request)
			if response.Code != 503 || response.Header().Get("Set-Cookie") != "" {
				t.Fatalf("failed refresh released success: %d %s", response.Code, response.Body.String())
			}
			var after string
			if err := s.db.QueryRow(`SELECT payload::text FROM sys_sessions WHERE id='refresh-admin'`).Scan(&after); err != nil || after != before {
				t.Fatal("failed refresh was not rolled back", err)
			}

			afterTime := s.sessionTimes["refresh-admin"]
			if s.tx != nil || !afterTime.CreatedAt.Equal(beforeTime.CreatedAt) || !afterTime.LastUsed.Equal(beforeTime.LastUsed) {
				t.Fatal("failed refresh retained transaction or in-memory mutation")
			}
			tx, err := s.db.BeginTx(context.Background(), nil)
			if err != nil {
				t.Fatal(err)
			}
			defer tx.Rollback()
			var acquired bool
			if err := tx.QueryRow(`SELECT pg_try_advisory_xact_lock(3112026,3)`).Scan(&acquired); err != nil || !acquired {
				t.Fatalf("failed refresh retained business lock: acquired=%v err=%v", acquired, err)
			}
		})
	}
}

func TestBusinessMutationOnGETStillCommitsDATAAndAudit(t *testing.T) {
	s := sessionRefreshFixture(t)
	key := "legacy-setting/session-refresh-regression"
	handler := sessionRefreshHandler(s, func() {
		s.values[key] = "changed"
		s.recordLocked("refresh-admin", key, "integration.changed", nil)
		s.saveLocked()
	})
	got := dynamicAuthorizationCall(handler, "GET", "/mutation", "", "refresh-admin")
	if got.Code != 200 {
		t.Fatalf("business request: %d %s", got.Code, got.Body.String())
	}
	var records, events, audits int
	if err := s.db.QueryRow(`SELECT count(*) FROM data_records WHERE model='integration' AND source_key=$1`, key).Scan(&records); err != nil {
		t.Fatal(err)
	}
	if err := s.db.QueryRow(`SELECT count(*) FROM data_events WHERE payload->>'resource_type'='integration' AND payload->>'change_kind'='CREATED' AND payload->>'resource_id'=(SELECT id FROM data_records WHERE model='integration' AND source_key=$1)`, key).Scan(&events); err != nil {
		t.Fatal(err)
	}
	if err := s.db.QueryRow(`SELECT count(*) FROM sys_audit WHERE payload->>'entity_id'=$1 AND payload->>'event_type'='integration.changed'`, key).Scan(&audits); err != nil {
		t.Fatal(err)
	}
	if records != 1 || events != 1 || audits != 1 {
		t.Fatalf("GET mutation lost atomic typed records/events/audit: %d/%d/%d", records, events, audits)
	}
}

func TestMailReadRefreshUsesCommittedCrossStateAuthorization(t *testing.T) {
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	s := sessionRefreshFixture(t)
	dynamicAuthorizationSession(s, "scope-reader", user{ID: "scope-reader-id", Email: "scope-reader", Active: true, ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}})
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	mux := http.NewServeMux()
	registerSYSMail(s, mux)
	registerSYSAdministration(s, mux)
	writer := transactionalRequests(s, mux)
	sent := dynamicAuthorizationCall(writer, "POST", "/api/v1/staff/mail", `{"recipients":["private-recipient@example.test"],"subject":"Authorization","text_body":"Scope record"}`, "scope-reader")
	if sent.Code != 202 {
		t.Fatalf("send: %d %s", sent.Code, sent.Body.String())
	}
	var id string
	if err := s.db.QueryRow(`SELECT source_key FROM data_records WHERE model='mail_delivery'`).Scan(&id); err != nil {
		t.Fatal(err)
	}
	other := mailDueFixture(t, s.db)
	readMux := http.NewServeMux()
	registerSYSMail(other, readMux)
	reader := transactionalRequests(other, readMux)
	path := "/api/v1/staff/mail/" + id
	if got := dynamicAuthorizationCall(reader, "GET", path, "", "scope-reader"); got.Code != 200 {
		t.Fatal("initial in-scope read", got.Code)
	}
	for _, tc := range []struct {
		body   string
		status int
	}{
		{`{"district_codes":["SOUTH"]}`, 403},
		{`{"district_codes":["NORTH"],"department_codes":["SANITATION"]}`, 403},
		{`{"department_codes":["STREETS"],"roles":["workflow_designer"]}`, 403},
		{`{"roles":["service_agent"]}`, 200},
		{`{"active":false}`, 401},
	} {
		if got := dynamicAuthorizationCall(writer, "PATCH", "/api/v1/admin/accounts/scope-reader-id", tc.body, "refresh-admin"); got.Code != 200 {
			t.Fatalf("authority update: %d %s", got.Code, got.Body.String())
		}
		if got := dynamicAuthorizationCall(reader, "GET", path, "", "scope-reader"); got.Code != tc.status {
			t.Fatalf("cross-state authority after %s: %d want=%d", tc.body, got.Code, tc.status)
		}
	}
}

func TestRequestEncodingFailureReleasesBusinessLock(t *testing.T) {
	s := sessionRefreshFixture(t)
	handler := sessionRefreshHandler(s, func() { s.data.Records["invalid"] = dataRecord{Fields: map[string]any{"invalid": math.NaN()}} })
	got := dynamicAuthorizationCall(handler, "GET", "/encoding-failure", "", "refresh-admin")
	if got.Code != 503 || s.tx != nil {
		t.Fatalf("encoding failure did not rollback: status=%d transactionOpen=%v", got.Code, s.tx != nil)
	}
	tx, err := s.db.BeginTx(context.Background(), nil)
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	var acquired bool
	if err := tx.QueryRow(`SELECT pg_try_advisory_xact_lock(3112026,3)`).Scan(&acquired); err != nil || !acquired {
		t.Fatalf("encoding failure retained business lock: acquired=%v err=%v", acquired, err)
	}
}
