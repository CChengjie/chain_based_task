package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestC311AcceptedReportReadsComposeAndCurrentScope(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["report-admin"] = user{ID: "report-admin", Active: true, ActorType: "platform_administrator"}
	s.roles["report-admin"] = map[string]bool{"platform_administrator": true}
	s.sessions["report-admin-session"] = "report-admin"
	s.sessionTimes["report-admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.namespaces["city-report-ns"] = cmpNamespace{ID: "city-report-ns", Slug: "city311-domain", Enabled: true}
	s.modules["city-report-module"] = cmpModule{ID: "city-report-module", NamespaceID: "city-report-ns", Handle: "service_requests"}
	s.records["city-report-module"] = map[string]cmpRecord{"city-report-record": {ID: "city-report-record", NamespaceID: "city-report-ns", ModuleID: "city-report-module", Version: 1, Values: map[string]any{"request_number": "SR-2026-00041", "status": "SUBMITTED", "summary": "Road repair", "requester_email": "private@example.test", "internal_note": "Never include in report"}}}
	mux := http.NewServeMux()
	registerRPTContract(s, mux)
	call := func(method, path, body string, authenticated bool) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		if authenticated {
			r.Header.Set("X-Session", "report-admin-session")
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	w := call("POST", "/api/v1/staff/reports", `{"entity":"service-requests","columns":["request_id","request_number","status","summary"],"sort":["request_number"]}`, true)
	if w.Code != 201 {
		t.Fatalf("create %d %s", w.Code, w.Body.String())
	}
	var definition rptDefinition
	if err := json.Unmarshal(w.Body.Bytes(), &definition); err != nil {
		t.Fatal(err)
	}
	path := "/api/v1/staff/reports/" + definition.ID + "/run"
	w = call("GET", path, "", true)
	if w.Code != 200 || !strings.Contains(w.Body.String(), "SR-2026-00041") || strings.Contains(w.Body.String(), "private@example.test") || strings.Contains(w.Body.String(), "Never include") {
		t.Fatalf("scoped projection %d %s", w.Code, w.Body.String())
	}
	record := s.records["city-report-module"]["city-report-record"]
	record.Values["status"] = "TRIAGED"
	s.records["city-report-module"][record.ID] = record
	w = call("GET", path, "", true)
	if w.Code != 200 || !strings.Contains(w.Body.String(), "TRIAGED") || strings.Contains(w.Body.String(), "SUBMITTED") {
		t.Fatalf("canonical update %s", w.Body.String())
	}
	w = call("GET", "/api/v1/staff/reports/"+definition.ID+"/csv", "", true)
	if w.Code != 200 || !strings.Contains(w.Body.String(), "TRIAGED") {
		t.Fatalf("CSV %d %s", w.Code, w.Body.String())
	}
	s.roles["report-admin"] = map[string]bool{}
	u := s.users["report-admin"]
	u.ActorType = "staff"
	s.users["report-admin"] = u
	if denied := call("GET", path, "", true); denied.Code != 403 {
		t.Fatalf("revoked authority %d", denied.Code)
	}
	if denied := call("GET", path, "", false); denied.Code != 401 {
		t.Fatalf("anonymous %d", denied.Code)
	}
}
