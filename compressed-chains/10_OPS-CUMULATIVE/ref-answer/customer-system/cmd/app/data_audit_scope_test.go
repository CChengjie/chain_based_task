package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATAAuditRoleDepartmentDistrictScope(t *testing.T) {
	s := &state{users: map[string]user{"agent": {ActorType: "staff", DepartmentCodes: []string{"A", "B"}, DistrictCodes: []string{"D1"}}, "manager": {ActorType: "staff", DepartmentCodes: []string{"A", "B"}}, "admin": {ActorType: "platform_administrator"}}, roles: map[string]map[string]bool{"agent": {"service_agent": true}, "manager": {"department_manager": true}}}
	event := func(actor, department, district string) auditEvent {
		return auditEvent{Actor: actor, Metadata: map[string]string{"department_code": department, "district_code": district}}
	}
	for _, tc := range []struct {
		actor   string
		event   auditEvent
		visible bool
	}{
		{"agent", event("other", "A", "D1"), true}, {"agent", event("other", "B", "D1"), true},
		{"agent", event("other", "A", "D2"), false}, {"agent", event("other", "C", "D1"), false},
		{"agent", event("other", "A", ""), false}, {"agent", event("other", "", ""), false},
		{"agent", event("agent", "", ""), true}, {"agent", event("agent", "C", "D1"), false},
		{"manager", event("other", "A", "D2"), true}, {"manager", event("other", "B", ""), true}, {"manager", event("other", "C", "D1"), false},
		{"admin", event("other", "", ""), true},
	} {
		if got := dataAuditVisibleLocked(s, tc.actor, tc.event); got != tc.visible {
			t.Fatalf("%s %+v: got %t want %t", tc.actor, tc.event, got, tc.visible)
		}
	}
}

func TestDATAAuditScopeChangeInvalidatesContinuation(t *testing.T) {
	now := time.Now()
	s := &state{dataPath: t.TempDir(), users: map[string]user{"agent": {Active: true, ActorType: "staff", DepartmentCodes: []string{"A"}, DistrictCodes: []string{"D1"}}}, sessions: map[string]string{"session": "agent"}, sessionTimes: map[string]sessionLifetime{"session": {CreatedAt: now, LastUsed: now}}, roles: map[string]map[string]bool{"agent": {"service_agent": true}}, integrationClients: map[string]integrationClient{}, audit: []auditEvent{{Actor: "other", Time: "2026-09-20T00:00:00Z", Metadata: map[string]string{"department_code": "A", "district_code": "D1"}}, {Actor: "other", Time: "2026-09-20T00:00:01Z", Metadata: map[string]string{"department_code": "A", "district_code": "D1"}}}}
	mux := http.NewServeMux()
	registerDATAAuditList(s, mux)
	run := func(query string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("GET", "/api/v1/staff/audit-events"+query, nil)
		r.Header.Set("X-Session", "session")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	first := run("?page_size=1")
	if first.Code != 200 {
		t.Fatal(first.Body.String())
	}
	var response map[string]any
	_ = json.Unmarshal(first.Body.Bytes(), &response)
	token := response["next_page_token"].(string)
	account := s.users["agent"]
	account.DistrictCodes = []string{"D2"}
	s.users["agent"] = account
	next := run("?page_size=1&page_token=" + token)
	if next.Code != 400 {
		t.Fatalf("stale scope token accepted: %d %s", next.Code, next.Body.String())
	}
	fresh := run("")
	if fresh.Code != 200 {
		t.Fatal(fresh.Code)
	}
	_ = json.Unmarshal(fresh.Body.Bytes(), &response)
	if len(response["items"].([]any)) != 0 {
		t.Fatal("scope change did not affect next auth check")
	}
}
