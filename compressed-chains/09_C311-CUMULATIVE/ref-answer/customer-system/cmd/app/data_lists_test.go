package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATADeclaredListQueryContract(t *testing.T) {
	spec := dataListSpec{Fields: map[string]string{"client_id": "string", "active": "boolean"}, Sortable: map[string]bool{"client_id": true}, DefaultSort: "client_id", ID: "client_id"}
	rows := []map[string]any{{"client_id": "b", "active": true}, {"client_id": "a", "active": false}, {"client_id": "x,y", "active": true}}
	run := func(query string) (int, map[string]any) {
		r := httptest.NewRequest("GET", "/list"+query, nil)
		r.Header.Set("X-Session", "owner")
		w := httptest.NewRecorder()
		dataListResponse(w, r, rows, spec)
		var got map[string]any
		_ = json.Unmarshal(w.Body.Bytes(), &got)
		return w.Code, got
	}
	for _, tc := range []struct {
		q      string
		status int
		code   string
	}{{"?page_size=0", 422, "VALIDATION_ERROR"}, {"?page_size=101", 422, "VALIDATION_ERROR"}, {"?page_size=1.5", 422, "VALIDATION_ERROR"}, {"?page_token=unknown", 400, "INVALID_PAGE_TOKEN"}, {"?filter=active:eq:maybe", 422, "INVALID_FILTER"}, {"?filter=client_id:gt:z", 422, "INVALID_FILTER"}, {"?filter=unknown:eq:z", 422, "INVALID_FILTER"}, {"?sort=a,b,c,d", 422, "INVALID_FILTER"}, {"?sort=active", 422, "INVALID_FILTER"}} {
		status, got := run(tc.q)
		if status != tc.status || got["error"] != tc.code {
			t.Fatalf("%s: %d %+v", tc.q, status, got)
		}
	}
	status, got := run("?filter=active:eq:false")
	if status != 200 || len(got["items"].([]any)) != 1 || got["applied_filters"].([]any)[0].(map[string]any)["value"] != false {
		t.Fatalf("boolean filter: %d %+v", status, got)
	}
	status, got = run("?filter=client_id:eq:x%5C,y")
	if status != 200 || len(got["items"].([]any)) != 1 {
		t.Fatalf("escaped comma: %d %+v", status, got)
	}
	status, got = run("?filter=client_id:eq:none")
	if status != 200 || got["total_count"] != float64(0) || got["next_page_token"] != nil {
		t.Fatalf("empty: %d %+v", status, got)
	}
}

func TestDATAListContinuationSnapshotAndCallerBinding(t *testing.T) {
	spec := dataListSpec{Fields: map[string]string{"id": "string"}, Sortable: map[string]bool{"id": true}, DefaultSort: "id", ID: "id"}
	rows := []map[string]any{{"id": "c"}, {"id": "a"}, {"id": "b"}}
	run := func(query, session string) (int, map[string]any) {
		r := httptest.NewRequest("GET", "/list"+query, nil)
		r.Header.Set("X-Session", session)
		w := httptest.NewRecorder()
		dataListResponse(w, r, rows, spec)
		var got map[string]any
		_ = json.Unmarshal(w.Body.Bytes(), &got)
		return w.Code, got
	}
	_, first := run("?page_size=1", "owner")
	token := first["next_page_token"].(string)
	if first["items"].([]any)[0].(map[string]any)["id"] != "a" {
		t.Fatal(first)
	}
	rows = append(rows, map[string]any{"id": "aa"})
	status, second := run("?page_size=1&page_token="+token, "owner")
	if status != 200 || second["items"].([]any)[0].(map[string]any)["id"] != "b" {
		t.Fatalf("snapshot: %d %+v", status, second)
	}
	for _, tc := range []struct{ q, session string }{{"?page_size=1&page_token=" + token, "other"}, {"?page_size=2&page_token=" + token, "owner"}, {"?page_size=1&filter=id:eq:b&page_token=" + token, "owner"}} {
		if status, _ := run(tc.q, tc.session); status != 400 {
			t.Fatalf("unbound token accepted: %+v", tc)
		}
	}
}

func TestDATAAuditReadScopeAndNoMutation(t *testing.T) {
	now := time.Now()
	s := &state{dataPath: t.TempDir(), sessions: map[string]string{"admin": "admin", "agent": "agent", "resident": "resident"}, sessionTimes: map[string]sessionLifetime{}, users: map[string]user{"admin": {Active: true, ActorType: "platform_administrator"}, "agent": {Active: true, ActorType: "staff", Department: "PW"}, "resident": {Active: true, ActorType: "constituent"}}, roles: map[string]map[string]bool{"agent": {"service_agent": true}}, audit: []auditEvent{{Actor: "agent", Object: "own", Action: "changed", Time: "2026-09-20T00:00:00Z"}, {Actor: "other", Object: "outside", Action: "changed", Time: "2026-09-20T00:00:01Z"}}, integrationClients: map[string]integrationClient{}}
	for _, session := range []string{"admin", "agent", "resident"} {
		s.sessionTimes[session] = sessionLifetime{CreatedAt: now, LastUsed: now}
	}
	mux := http.NewServeMux()
	registerDATAAuditList(s, mux)
	for _, tc := range []struct {
		session       string
		status, count int
	}{{"", 401, 0}, {"resident", 403, 0}, {"agent", 200, 1}, {"admin", 200, 2}} {
		r := httptest.NewRequest("GET", "/api/v1/staff/audit-events", nil)
		r.Header.Set("X-Session", tc.session)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != tc.status {
			t.Fatalf("%s: %d %s", tc.session, w.Code, w.Body.String())
		}
		if tc.status == 200 {
			var got map[string]any
			_ = json.Unmarshal(w.Body.Bytes(), &got)
			if len(got["items"].([]any)) != tc.count {
				t.Fatal(got)
			}
		}
	}
	if len(s.audit) != 2 {
		t.Fatal("audit read mutated append-only audit history")
	}
}
