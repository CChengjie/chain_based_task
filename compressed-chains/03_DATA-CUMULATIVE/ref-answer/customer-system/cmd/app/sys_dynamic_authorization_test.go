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

func dynamicAuthorizationCall(mux http.Handler, method, path, body, token string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: token})
	r.Header.Set("Idempotency-Key", "scope-regression-message")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	return w
}

func dynamicAuthorizationSession(s *state, key string, account user) {
	s.users[key] = account
	s.sessions[key] = key
	s.sessionTimes[key] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
}

func TestSYSMailDirectReadUsesCurrentRoleAndRecordScope(t *testing.T) {
	t.Setenv("MAIL_SENDER", "city@example.test")
	s := sysTestState(t)
	dynamicAuthorizationSession(s, "sender", user{ID: "sender-id", Email: "sender", Active: true, ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}})
	dynamicAuthorizationSession(s, "admin", user{ID: "admin-id", Email: "admin", Active: true, ActorType: "staff", Roles: []string{"platform_administrator"}, Departments: []string{"GENERAL_SERVICES"}})
	mux := http.NewServeMux()
	registerSYSMail(s, mux)
	registerSYSAdministration(s, mux)
	sent := dynamicAuthorizationCall(mux, "POST", "/api/v1/staff/mail", `{"recipients":["private-recipient@example.test"],"subject":"Department mail","text_body":"Department body"}`, "sender")
	if sent.Code != http.StatusAccepted {
		t.Fatalf("send failed: %d %s", sent.Code, sent.Body.String())
	}
	var item map[string]string
	if err := json.Unmarshal(sent.Body.Bytes(), &item); err != nil {
		t.Fatal(err)
	}
	path := "/api/v1/staff/mail/" + item["delivery_id"]
	for _, tc := range []struct {
		name, department, district string
		roles                      []string
		status                     int
	}{
		{"same-scope", "STREETS", "NORTH", []string{"service_agent"}, 200},
		{"other-department", "SANITATION", "NORTH", []string{"service_agent"}, 403},
		{"other-district", "STREETS", "SOUTH", []string{"service_agent"}, 403},
		{"supervisor", "STREETS", "NORTH", []string{"supervisor"}, 200},
		{"supervisor-other-district", "STREETS", "SOUTH", []string{"supervisor"}, 403},
		{"manager-department-wide", "STREETS", "SOUTH", []string{"department_manager"}, 200},
		{"manager-other-department", "SANITATION", "NORTH", []string{"department_manager"}, 403},
		{"administrator", "GENERAL_SERVICES", "SOUTH", []string{"platform_administrator"}, 200},
		{"designer", "STREETS", "NORTH", []string{"workflow_designer"}, 403},
		{"designer-and-agent", "STREETS", "NORTH", []string{"workflow_designer", "service_agent"}, 200},
		{"designer-and-agent-outside-scope", "STREETS", "SOUTH", []string{"workflow_designer", "service_agent"}, 403},
	} {
		t.Run(tc.name, func(t *testing.T) {
			dynamicAuthorizationSession(s, "reader", user{ID: "reader-id", Email: "reader", Active: true, ActorType: "staff", Roles: tc.roles, Departments: []string{tc.department}, Districts: []string{tc.district}})
			got := dynamicAuthorizationCall(mux, "GET", path, "", "reader")
			if got.Code != tc.status {
				t.Errorf("mail read status=%d want=%d body=%s", got.Code, tc.status, got.Body.String())
			}
			if tc.status == 403 && strings.Contains(got.Body.String(), "private-recipient") {
				t.Error("denied read disclosed recipient")
			}
		})
	}
	dynamicAuthorizationSession(s, "reader", user{ID: "reader-id", Email: "reader", Active: true, ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}})
	for _, tc := range []struct {
		body   string
		status int
	}{
		{`{"district_codes":["SOUTH"]}`, 403},
		{`{"district_codes":["NORTH"]}`, 200},
		{`{"department_codes":["SANITATION"]}`, 403},
		{`{"department_codes":["STREETS"],"roles":["workflow_designer"]}`, 403},
		{`{"roles":["workflow_designer","service_agent"]}`, 200},
		{`{"active":false}`, 401},
	} {
		changed := dynamicAuthorizationCall(mux, "PATCH", "/api/v1/admin/accounts/reader-id", tc.body, "admin")
		if changed.Code != 200 {
			t.Fatalf("membership change: %d %s", changed.Code, changed.Body.String())
		}
		if got := dynamicAuthorizationCall(mux, "GET", path, "", "reader"); got.Code != tc.status {
			t.Errorf("existing-session mail read after %s: status=%d want=%d", tc.body, got.Code, tc.status)
		}
	}
	// Delivery scope belongs to the stored record, not the sender's later membership.
	changed := dynamicAuthorizationCall(mux, "PATCH", "/api/v1/admin/accounts/sender-id", `{"department_codes":["SANITATION"]}`, "admin")
	if changed.Code != 200 {
		t.Fatalf("sender membership change: %d", changed.Code)
	}
	if got := dynamicAuthorizationCall(mux, "GET", path, "", "sender"); got.Code != 403 {
		t.Errorf("historical record followed sender to another department: %d", got.Code)
	}
	if got := dynamicAuthorizationCall(mux, "GET", path, "", "admin"); got.Code != 200 {
		t.Errorf("administrator lost deployment-wide read: %d", got.Code)
	}
	// A missing provenance event never turns an unknown record into global scope.
	dynamicAuthorizationSession(s, "in-scope", user{ID: "in-scope-id", Email: "in-scope", Active: true, Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}})
	if got := dynamicAuthorizationCall(mux, "GET", path, "", "in-scope"); got.Code != 200 {
		t.Fatalf("in-scope reader with provenance: %d", got.Code)
	}
	s.audit = nil
	if got := dynamicAuthorizationCall(mux, "GET", path, "", "in-scope"); got.Code != 403 {
		t.Errorf("record without scope evidence was allowed: %d", got.Code)
	}
}

func TestSYSMailScopeAndAuditCommitTogether(t *testing.T) {
	t.Setenv("MAIL_SENDER", "city@example.test")
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	dynamicAuthorizationSession(s, "sender", user{ID: "sender-id", Email: "sender", Active: true, ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}})
	dynamicAuthorizationSession(s, "other", user{ID: "other-id", Email: "other", Active: true, ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"SANITATION"}, Districts: []string{"SOUTH"}})
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	mux := http.NewServeMux()
	registerSYSMail(s, mux)
	body := `{"recipients":["private-recipient@example.test"],"subject":"Stored mail","text_body":"Stored body"}`
	sent := dynamicAuthorizationCall(transactionalRequests(s, mux), "POST", "/api/v1/staff/mail", body, "sender")
	if sent.Code != 202 {
		t.Fatalf("transactional send: %d %s", sent.Code, sent.Body.String())
	}
	var item map[string]string
	_ = json.Unmarshal(sent.Body.Bytes(), &item)
	var recordCount, eventCount int
	if err := db.QueryRow(`SELECT count(*) FROM sys_records WHERE id=$1`, "mail/"+item["delivery_id"]).Scan(&recordCount); err != nil {
		t.Fatal(err)
	}
	if err := db.QueryRow(`SELECT count(*) FROM sys_audit WHERE payload->>'entity_id'=$1 AND payload->>'event_type'='mail.created'`, item["delivery_id"]).Scan(&eventCount); err != nil {
		t.Fatal(err)
	}
	if recordCount != 1 || eventCount != 1 {
		t.Fatalf("delivery and scope event: %d/%d", recordCount, eventCount)
	}
	restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	if !restarted.ready.Load() {
		t.Fatal(restarted.dbErr)
	}
	restartedMux := http.NewServeMux()
	registerSYSMail(restarted, restartedMux)
	handler := transactionalRequests(restarted, restartedMux)
	for _, tc := range []struct {
		actor  string
		status int
	}{{"sender", 200}, {"other", 403}} {
		got := dynamicAuthorizationCall(handler, "GET", "/api/v1/staff/mail/"+item["delivery_id"], "", tc.actor)
		if got.Code != tc.status {
			t.Errorf("after database reload actor=%s status=%d want=%d", tc.actor, got.Code, tc.status)
		}
	}
	if _, err := db.Exec(`ALTER TABLE sys_audit ADD CONSTRAINT reject_new_mail_scope CHECK(payload->>'event_type' <> 'mail.created' OR payload->>'entity_id' = '` + item["delivery_id"] + `')`); err != nil {
		t.Fatal(err)
	}
	request := httptest.NewRequest("POST", "/api/v1/staff/mail", strings.NewReader(body))
	request.AddCookie(&http.Cookie{Name: "city311_session", Value: "sender"})
	request.Header.Set("Idempotency-Key", "rejected-scope-event")
	failed := httptest.NewRecorder()
	handler.ServeHTTP(failed, request)
	if failed.Code != 503 || strings.Contains(failed.Body.String(), "delivery_id") {
		t.Fatalf("audit failure released accepted delivery: %d %s", failed.Code, failed.Body.String())
	}
	if err := db.QueryRow(`SELECT count(*) FROM sys_records WHERE id LIKE 'mail/%'`).Scan(&recordCount); err != nil {
		t.Fatal(err)
	}
	if recordCount != 1 || restarted.values["mail-key/"+resetTokenDigest("rejected-scope-event")] != "" {
		t.Fatal("failed scope event left a partial delivery")
	}
}

func TestSYSLegacySCIMAuthorizationOutcomes(t *testing.T) {
	s := sysTestState(t)
	mux := http.NewServeMux()
	registerSYS02(s, mux)
	for _, tc := range []struct {
		role   string
		status int
	}{
		{"", 401}, {"constituent", 403}, {"service_agent", 403},
		{"workflow_designer", 403}, {"platform_administrator", 200},
	} {
		if tc.role != "" {
			dynamicAuthorizationSession(s, tc.role, user{ID: tc.role, Active: true, Roles: []string{tc.role}})
		}
		got := dynamicAuthorizationCall(mux, "GET", "/api/v1/scim/v2/Users", "", tc.role)
		if got.Code != tc.status {
			t.Errorf("role=%s status=%d want=%d body=%s", tc.role, got.Code, tc.status, got.Body.String())
		}
		if tc.status == 403 && !strings.Contains(got.Body.String(), "FORBIDDEN") {
			t.Error("authenticated denial did not identify FORBIDDEN")
		}
	}
}
