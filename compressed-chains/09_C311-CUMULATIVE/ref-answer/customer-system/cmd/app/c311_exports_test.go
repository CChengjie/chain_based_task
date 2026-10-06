package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

func TestC311SignedScopedExportKeepsLiveAuthorityAndCursor(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["city-manager"] = user{ID: "city-manager-id", Active: true, ActorType: "staff", Department: "STREETS", DepartmentCodes: []string{"STREETS"}, DistrictCodes: []string{"D1"}}
	s.roles["city-manager"] = map[string]bool{"department_manager": true}
	s.integrationClients["city-export"] = integrationClient{ID: "city-export", Active: true, Scopes: []string{"crm.export"}}
	s.values["rpt.integration.scope.city-export"] = "city-manager"
	s.namespaces["city-export-ns"] = cmpNamespace{ID: "city-export-ns", Slug: "city311-domain", Enabled: true}
	s.modules["city-export-module"] = cmpModule{ID: "city-export-module", NamespaceID: "city-export-ns", Handle: "service_requests"}
	s.records["city-export-module"] = map[string]cmpRecord{}
	for _, id := range []string{"city-export-a", "city-export-b", "city-export-foreign"} {
		department := "STREETS"
		if id == "city-export-foreign" {
			department = "SANITATION"
		}
		s.records["city-export-module"][id] = cmpRecord{ID: id, ModuleID: "city-export-module", NamespaceID: "city-export-ns", UpdatedAt: "2026-01-01T00:00:00Z", Values: map[string]any{"status": "SUBMITTED", "department_code": department, "district_code": "D1", "requester_email": "do-not-export@example.test"}}
	}
	mux := http.NewServeMux()
	registerDATARequiredExports(s, mux)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city-export", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	call := func(path, bearer string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("GET", path, nil)
		if bearer != "" {
			r.Header.Set("Authorization", "Bearer "+bearer)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	w := call("/api/v1/export/service-requests?page_size=1", token)
	if w.Code != 200 || strings.Contains(w.Body.String(), "foreign") || strings.Contains(w.Body.String(), "do-not-export") {
		t.Fatalf("scope %d %s", w.Code, w.Body.String())
	}
	var first struct {
		Next string `json:"next_page_token"`
	}
	json.Unmarshal(w.Body.Bytes(), &first)
	if first.Next == "" {
		t.Fatal("missing continuation")
	}
	w = call("/api/v1/export/service-requests?page_size=1&page_token="+url.QueryEscape(first.Next), token)
	if w.Code != 200 || !strings.Contains(w.Body.String(), "city-export-b") {
		t.Fatalf("stable continuation %d %s", w.Code, w.Body.String())
	}
	u := s.users["city-manager"]
	u.Department = "SANITATION"
	u.DepartmentCodes = []string{"SANITATION"}
	s.users["city-manager"] = u
	if stale := call("/api/v1/export/service-requests?page_size=1&page_token="+url.QueryEscape(first.Next), token); stale.Code != 400 {
		t.Fatalf("stale scope token %d", stale.Code)
	}
	w = call("/api/v1/export/service-requests", token)
	if w.Code != 200 || !strings.Contains(w.Body.String(), "city-export-foreign") || strings.Contains(w.Body.String(), "city-export-a") {
		t.Fatalf("live authority %d %s", w.Code, w.Body.String())
	}
	if invalid := call("/api/v1/export/service-requests?filter=internal_note:eq:x", token); invalid.Code != 422 {
		t.Fatalf("unknown private filter %d", invalid.Code)
	}
	if anonymous := call("/api/v1/export/service-requests", ""); anonymous.Code != 401 {
		t.Fatalf("anonymous %d", anonymous.Code)
	}
}
