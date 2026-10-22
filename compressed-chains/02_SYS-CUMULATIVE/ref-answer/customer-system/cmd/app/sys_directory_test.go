package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestMembershipAndScope(t *testing.T) {
	s := sysTestState(t)
	s.users["agent"] = user{Active: true, Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}}
	s.users["manager"] = user{Active: true, Roles: []string{"department_manager"}, Departments: []string{"STREETS"}}
	s.users["admin"] = user{Active: true, Roles: []string{"platform_administrator"}}
	if s.inScope("agent", []string{"STREETS"}, []string{"SOUTH"}) || s.inScope("manager", []string{"SANITATION"}, nil) {
		t.Fatal("scope escape")
	}
	if !s.inScope("manager", []string{"STREETS"}, []string{"SOUTH"}) || !s.inScope("admin", nil, nil) {
		t.Fatal("valid scope denied")
	}
	s.users["designer"] = user{Active: true, Roles: []string{"workflow_designer"}}
	if len(s.capabilities("designer")) != 0 {
		t.Fatal("designer got staff authority")
	}
}
func TestAuthorizationChangesApplyToExistingSession(t *testing.T) {
	s := sysTestState(t)
	s.users["a"] = user{ID: "admin-id", Email: "a", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}, Departments: []string{"GENERAL_SERVICES"}}
	s.users["b"] = user{ID: "target-id", Email: "b", ActorType: "staff", Active: true, Roles: []string{"service_agent"}, Departments: []string{"STREETS"}}
	s.sessions["admin"] = "a"
	s.sessions["target"] = "b"
	now := time.Now()
	s.sessionTimes["admin"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	s.sessionTimes["target"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	mux := http.NewServeMux()
	registerSYSAdministration(s, mux)
	r := httptest.NewRequest("PATCH", "/api/v1/admin/accounts/target-id", strings.NewReader(`{"active":false}`))
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "admin"})
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	q := httptest.NewRequest("GET", "/", nil)
	q.AddCookie(&http.Cookie{Name: "city311_session", Value: "target"})
	if actorFrom(q, s) != "" {
		t.Fatal("deactivated session still accepted")
	}
}
func TestAuditCursorDoesNotAcceptCallerOffset(t *testing.T) {
	cursor := auditCursor(100)
	n, ok := readAuditCursor(cursor)
	if !ok || n != 100 {
		t.Fatal("cursor roundtrip")
	}
	if _, ok = readAuditCursor("100"); ok {
		t.Fatal("accepted unsigned cursor")
	}
}

func TestContactExportRespectsDepartmentAuthority(t *testing.T) {
	s := sysTestState(t)
	s.users["manager"] = user{ID: "manager-id", Active: true, ActorType: "staff", Roles: []string{"department_manager"}, Departments: []string{"STREETS"}}
	s.users["admin"] = user{ID: "admin-id", Active: true, ActorType: "staff", Roles: []string{"platform_administrator"}}
	s.users["in"] = user{Email: "in@example.test", ActorType: "constituent", Departments: []string{"STREETS"}}
	s.users["out"] = user{Email: "out@example.test", ActorType: "constituent", Departments: []string{"SANITATION"}}
	s.users["unscoped"] = user{Email: "unscoped@example.test", ActorType: "constituent"}
	s.users["optout"] = user{Email: "optout@example.test", ActorType: "constituent", Departments: []string{"STREETS"}, EmailOptOut: true}
	mux := http.NewServeMux()
	registerSYSAudit(s, mux)
	for _, actor := range []string{"manager", "admin"} {
		s.sessions[actor] = actor
		s.sessionTimes[actor] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
		r := httptest.NewRequest("POST", "/api/v1/staff/contact-email-export", nil)
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: actor})
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		body := w.Body.String()
		if w.Code != 200 || !strings.Contains(body, "in@example.test") || strings.Contains(body, "optout@example.test") {
			t.Fatalf("%s contact export omitted eligible account or included opted-out account: %d", actor, w.Code)
		}
		if actor == "manager" && (strings.Contains(body, "out@example.test") || strings.Contains(body, "unscoped@example.test")) {
			t.Fatal("department manager exported accounts outside department scope")
		}
		if actor == "admin" && (!strings.Contains(body, "out@example.test") || !strings.Contains(body, "unscoped@example.test")) {
			t.Fatal("administrator cannot export deployment-wide eligible contacts")
		}
	}
}
