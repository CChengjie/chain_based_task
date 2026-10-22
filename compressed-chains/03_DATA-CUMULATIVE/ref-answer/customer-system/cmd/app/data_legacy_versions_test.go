package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATALegacyPasswordUsesSameAccountVersion(t *testing.T) {
	s := contentTestState(t)
	original := "Original-password-123!"
	changed := "Changed-password-456!"
	hash, err := hashPassword(original)
	if err != nil {
		t.Fatal(err)
	}
	account := s.users["admin@example.test"]
	account.PasswordHash = hash
	s.users[account.Email] = account
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	if err = s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	handler := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	call := func(path, body, version string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("If-Match", version)
		r.Header.Set("X-CSRF-Token", dataCSRFToken("admin-session"))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "admin-session"})
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	legacy := "/api/v1/auth/password/change"
	body := `{"CurrentPassword":"` + original + `","NewPassword":"` + changed + `"}`
	beforeAudit := len(s.audit)
	for _, tc := range []struct {
		version string
		status  int
	}{{"", 428}, {"1", 428}, {`"0"`, 409}} {
		w := call(legacy, body, tc.version)
		if w.Code != tc.status || !passwordMatches(s.users[account.Email], original) || s.users[account.Email].Version != 1 || len(s.audit) != beforeAudit {
			t.Fatalf("legacy password must reject absent/stale version without mutation: status=%d expected=%d body=%s", w.Code, tc.status, w.Body.String())
		}
	}
	w := call(legacy, body, `"1"`)
	var response map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &response)
	if w.Code != 200 || response["version"] != float64(2) || !passwordMatches(s.users[account.Email], changed) {
		t.Fatal("current legacy mutation did not advance account", w.Code, w.Body.String())
	}
	canonicalBody := `{"current_password":"` + changed + `","new_password":"Canonical-password-789!"}`
	if w = call("/api/v1/account/password", canonicalBody, `"1"`); w.Code != 409 || !passwordMatches(s.users[account.Email], changed) {
		t.Fatal("canonical route accepted version stale after legacy mutation", w.Code, w.Body.String())
	}
	w = call("/api/v1/account/password", canonicalBody, `"2"`)
	if w.Code != 200 || s.users[account.Email].Version != 3 {
		t.Fatal(w.Code, w.Body.String())
	}
	if w = call(legacy, body, `"2"`); w.Code != 409 || s.users[account.Email].Version != 3 {
		t.Fatal("legacy route accepted version stale after canonical mutation", w.Code, w.Body.String())
	}
}

func TestDATALegacyReminderVersionsAndRestart(t *testing.T) {
	s := contentTestState(t)
	s.reminders = []map[string]string{{"id": "preserved-reminder-id", "uid": "old-calendar-uid", "status": "scheduled", "summary": "Original content"}}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	handler := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	call := func(method, path, body, version string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		if path == "/api/v1/system/calendar/import" {
			r.Header.Set("Content-Type", "text/calendar")
		}
		r.Header.Set("If-Match", version)
		r.Header.Set("X-CSRF-Token", dataCSRFToken("admin-session"))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "admin-session"})
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/system/reminders/preserved-reminder-id"
	for _, tc := range []struct{ method, path, body string }{{"PATCH", path, `{"status":"completed"}`}, {"POST", path, `{"action":"cancelled"}`}, {"POST", "/api/v1/system/calendar/import", "UID:old-calendar-uid\nSUMMARY:Changed\n"}} {
		for _, version := range []string{"", `"0"`} {
			before, _ := json.Marshal(s.reminders)
			audit := len(s.audit)
			w := call(tc.method, tc.path, tc.body, version)
			want := 428
			if version != "" {
				want = 409
			}
			after, _ := json.Marshal(s.reminders)
			if w.Code != want || string(before) != string(after) || len(s.audit) != audit {
				t.Fatalf("%s %s expected %d without changes: %d %s", tc.method, tc.path, want, w.Code, w.Body.String())
			}
		}
	}
	first, exists := s.data.Records["reminder/preserved-reminder-id"]
	if !exists || first.Version != 1 || first.ID != "preserved-reminder-id" || first.CreatedAt == "" || first.UpdatedAt != first.CreatedAt {
		t.Fatal("legacy reminder has no stable DAL identity", first)
	}
	w := call("PATCH", path, `{"status":"completed"}`, `"1"`)
	var response map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &response)
	if w.Code != 200 || response["version"] != float64(2) {
		t.Fatal(w.Code, w.Body.String())
	}
	w = call("POST", "/api/v1/system/calendar/import", "UID:old-calendar-uid\nSUMMARY:Updated calendar\n", `"2"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	w = call("POST", path, `{"action":"cancelled"}`, `"3"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	current := s.data.Records["reminder/preserved-reminder-id"]
	if current.Version != 4 || current.ID != first.ID || current.CreatedAt != first.CreatedAt || current.UpdatedAt == first.UpdatedAt {
		t.Fatal("identity/version did not track mutations", current)
	}
	w = call("GET", "/api/v1/system/reminders", "", "")
	_ = json.Unmarshal(w.Body.Bytes(), &response)
	items, ok := response["reminders"].([]any)
	if !ok || len(items) != 1 || items[0].(map[string]any)["version"] != float64(4) {
		t.Fatal("read lacks integer version", w.Body.String())
	}
	loaded := sysTestState(t)
	loaded.dataPath = s.dataPath
	loaded.load()
	retained := loaded.data.Records["reminder/preserved-reminder-id"]
	if retained.ID != first.ID || retained.Version != 4 || retained.CreatedAt != first.CreatedAt || retained.UpdatedAt != current.UpdatedAt || loaded.reminders[0]["summary"] != "Updated calendar" {
		t.Fatal("restart lost reminder identity or committed values", retained)
	}
	w = call("POST", "/api/v1/system/calendar/import", "UID:new-calendar-uid\nSUMMARY:New calendar\n", "")
	if w.Code != 200 {
		t.Fatal("new UID must not need an existing version", w.Code, w.Body.String())
	}
	w = call("POST", "/api/v1/system/reminders", `{"due_at":"2026-12-01T00:00:00Z"}`, "")
	if w.Code != 201 {
		t.Fatal("new reminder must not need existing version", w.Code, w.Body.String())
	}
	for _, reminder := range s.reminders {
		record := s.data.Records["reminder/"+reminder["id"]]
		if reminder["id"] == "" || record.Version < 1 {
			t.Fatal("created reminder lacks DAL identity", reminder)
		}
	}
}

func TestDATAPostgreSQLReminderVersionSurvivesRestart(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal("database setup failed", s.dbErr)
	}
	s.users["reminder@example.test"] = user{ID: "reminder-actor", Email: "reminder@example.test", Active: true, ActorType: "staff", Roles: []string{"service_agent"}}
	s.sessions["reminder-session"] = "reminder@example.test"
	s.sessionTimes["reminder-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.roles["reminder@example.test"] = map[string]bool{"system.reminders.write": true}
	s.reminders = []map[string]string{{"id": "retained-pg-reminder", "uid": "retained-calendar-uid", "status": "scheduled"}}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	first := s.data.Records["reminder/retained-pg-reminder"]
	r := httptest.NewRequest("PATCH", "/api/v1/system/reminders/retained-pg-reminder", strings.NewReader(`{"status":"completed"}`))
	r.Header.Set("Content-Type", "application/json")
	r.Header.Set("If-Match", `"1"`)
	r.Header.Set("X-CSRF-Token", dataCSRFToken("reminder-session"))
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "reminder-session"})
	w := httptest.NewRecorder()
	transactionalRequests(s, dataGateway(s, productRoutes(s, mux))).ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatal("authorized non-administrator reminder writer failed", w.Code, w.Body.String())
	}
	committed := s.data.Records["reminder/retained-pg-reminder"]
	var storedVersion int
	var storedStatus string
	if err := db.QueryRow(`SELECT version, fields #>> '{values,status}' FROM data_records WHERE model='reminder' AND id=$1`, first.ID).Scan(&storedVersion, &storedStatus); err != nil || storedVersion != 2 || storedStatus != "completed" {
		t.Fatalf("DAL table disagrees with acknowledged reminder version: version=%d status=%q err=%v", storedVersion, storedStatus, err)
	}
	var events int
	if err := db.QueryRow(`SELECT count(*) FROM data_events WHERE payload->>'resource_id'=$1 AND payload->>'change_kind'='UPDATED'`, first.ID).Scan(&events); err != nil || events != 1 {
		t.Fatalf("acknowledged reminder update lacks its durable event: count=%d err=%v", events, err)
	}
	// Earlier DATA versions could commit the canonical representation while
	// leaving the typed table behind. Startup must repair that without a new event.
	if _, err := db.Exec(`UPDATE data_records SET version=1, fields=jsonb_set(fields,'{values,status}','"scheduled"') WHERE model='reminder' AND id=$1`, first.ID); err != nil {
		t.Fatal(err)
	}
	restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	retained := restarted.data.Records["reminder/retained-pg-reminder"]
	if !restarted.ready.Load() || retained.ID != first.ID || retained.Version != 2 || retained.CreatedAt != first.CreatedAt || retained.UpdatedAt != committed.UpdatedAt || len(restarted.reminders) != 1 || restarted.reminders[0]["status"] != "completed" || restarted.reminders[0]["uid"] != "retained-calendar-uid" {
		t.Fatal("PostgreSQL restart changed reminder identity or version", retained)
	}
	if err := db.QueryRow(`SELECT version, fields #>> '{values,status}' FROM data_records WHERE model='reminder' AND id=$1`, first.ID).Scan(&storedVersion, &storedStatus); err != nil || storedVersion != 2 || storedStatus != "completed" {
		t.Fatalf("startup did not reconcile the typed table: version=%d status=%q err=%v", storedVersion, storedStatus, err)
	}
	if err := db.QueryRow(`SELECT count(*) FROM data_events WHERE payload->>'resource_id'=$1 AND payload->>'change_kind'='UPDATED'`, first.ID).Scan(&events); err != nil || events != 1 {
		t.Fatalf("startup reconciliation duplicated the update event: count=%d err=%v", events, err)
	}
}
