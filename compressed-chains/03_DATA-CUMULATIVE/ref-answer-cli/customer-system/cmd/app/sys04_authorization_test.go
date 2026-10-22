package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYS04RequiresServerHeldAuthority(t *testing.T) {
	s := sysTestState(t)
	s.users["agent@example.test"] = user{ID: "agent-id", Email: "agent@example.test", Active: true, ActorType: "staff", Roles: []string{"service_agent"}}
	s.sessions["agent-token"] = "agent@example.test"
	s.sessionTimes["agent-token"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYS04(s, mux)
	cases := []struct {
		method, path, body string
	}{
		{http.MethodPost, "/api/v1/system/queues/enqueue", `{"payload":"private-body"}`},
		{http.MethodPost, "/api/v1/system/reminders", `{"due_at":"2030-01-01T00:00:00Z"}`},
		{http.MethodGet, "/api/v1/system/reminders", ""},
		{http.MethodPatch, "/api/v1/system/reminders/one", `{"status":"completed"}`},
		{http.MethodPost, "/api/v1/system/calendar/import", "UID:one\nSUMMARY:Private\n"},
		{http.MethodGet, "/api/v1/system/calendar/export", ""},
		{http.MethodGet, "/api/v1/system/actionlog", ""},
		{http.MethodPost, "/api/v1/system/smtp/check", ""},
	}
	call := func(tc struct{ method, path, body string }, token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(tc.method, tc.path, strings.NewReader(tc.body))
		r.Header.Set("X-Actor", "platform-admin")
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, tc := range cases {
		if w := call(tc, ""); w.Code != http.StatusUnauthorized || !strings.Contains(w.Body.String(), "UNAUTHENTICATED") {
			t.Fatalf("spoofed %s %s: %d %s", tc.method, tc.path, w.Code, w.Body.String())
		}
		if w := call(tc, "agent-token"); w.Code != http.StatusForbidden || !strings.Contains(w.Body.String(), "FORBIDDEN") {
			t.Fatalf("unprivileged %s %s: %d %s", tc.method, tc.path, w.Code, w.Body.String())
		}
	}
	if len(s.queues) != 0 || len(s.reminders) != 0 || len(s.audit) != 0 {
		t.Fatalf("denied requests changed state: queues=%d reminders=%d audit=%d", len(s.queues), len(s.reminders), len(s.audit))
	}
	s.roles["agent@example.test"] = map[string]bool{"system.queues.write": true, "system.reminders.write": true, "system.reminders.read": true, "system.calendar.write": true, "system.calendar.read": true, "system.audit.read": true}
	if w := call(cases[0], "agent-token"); w.Code != http.StatusCreated {
		t.Fatalf("authorized queue: %d %s", w.Code, w.Body.String())
	}
	if len(s.queues) != 1 || len(s.audit) != 1 || s.audit[0].Actor != "agent-id" || strings.Contains(s.audit[0].Metadata["payload"], "private-body") {
		t.Fatalf("unsafe queue audit: %+v", s.audit)
	}
	if w := call(cases[1], "agent-token"); w.Code != http.StatusCreated || s.reminders[0]["recipient"] != "agent@example.test" {
		t.Fatalf("authorized reminder: %d %s reminders=%v", w.Code, w.Body.String(), s.reminders)
	}
}
