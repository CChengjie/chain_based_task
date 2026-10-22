package main

import (
	"encoding/csv"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestAuditExportScopeAndCSV(t *testing.T) {
	s := sysTestState(t)
	s.users["m"] = user{ID: "manager", Email: "m", ActorType: "staff", Active: true, Roles: []string{"department_manager"}, Departments: []string{"STREETS"}}
	s.sessions["session"] = "m"
	now := time.Now()
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	s.audit = []auditEvent{{ID: "b", Time: "2026-01-01T00:00:00Z", Departments: []string{"SANITATION"}}, {ID: "a", Time: "2026-01-01T00:00:00Z", Departments: []string{"STREETS"}, Before: map[string]any{"z": 1, "a": "comma, newline\n"}}}
	mux := http.NewServeMux()
	registerSYSAudit(s, mux)
	r := httptest.NewRequest(http.MethodPost, "/api/v1/staff/audit-events/export", nil)
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session"})
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	rows, err := csv.NewReader(strings.NewReader(w.Body.String())).ReadAll()
	if err != nil || len(rows) != 2 || len(rows[0]) != 11 || rows[1][0] != "a" {
		t.Fatal(rows, err)
	}
	if !strings.HasSuffix(w.Body.String(), "\r\n") {
		t.Fatal("missing CRLF")
	}
	if rows[1][8] != `{"a":"comma, newline\n","z":1}` {
		t.Fatal(rows[1][8])
	}
}
func TestAuditOmitsSecrets(t *testing.T) {
	s := sysTestState(t)
	s.recordLocked("", "object", "account.changed", map[string]string{"password": "do-not-record", "token": "do-not-record", "body": "do-not-record", "display_name": "new"})
	b, _ := json.Marshal(s.audit)
	if strings.Contains(string(b), "do-not-record") {
		t.Fatal("secret reached audit")
	}
}
