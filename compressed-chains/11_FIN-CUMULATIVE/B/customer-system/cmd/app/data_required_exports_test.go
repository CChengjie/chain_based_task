package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strconv"
	"testing"
	"time"
)

func TestDATARequiredExportsSnapshotAndFields(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "1")
	s := &state{
		dataPath: t.TempDir(), users: map[string]user{
			"a@test.invalid": {ID: "a", Email: "a@test.invalid", ActorType: "constituent", CreatedAt: "2026-09-20T00:00:00Z", Active: true},
			"b@test.invalid": {ID: "b", Email: "b@test.invalid", ActorType: "constituent", CreatedAt: "2026-09-21T00:00:00Z", Active: true},
		},
		roles: map[string]map[string]bool{}, integrationClients: map[string]integrationClient{"city311-records-office": {ID: "city311-records-office", Scopes: []string{"crm.export"}, Active: true}},
	}
	mux := http.NewServeMux()
	registerDATARequiredExports(s, mux)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city311-records-office", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	call := func(path, auth string) *httptest.ResponseRecorder {
		t.Helper()
		r := httptest.NewRequest(http.MethodGet, path, nil)
		if auth != "" {
			r.Header.Set("Authorization", "Bearer "+auth)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	decode := func(w *httptest.ResponseRecorder) map[string]any {
		t.Helper()
		var body map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil {
			t.Fatal(err)
		}
		return body
	}
	first := call("/api/v1/export/accounts", token)
	if first.Code != 200 {
		t.Fatalf("first page: %d %s", first.Code, first.Body.String())
	}
	firstBody := decode(first)
	items := firstBody["items"].([]any)
	if len(items) != 1 || items[0].(map[string]any)["account_id"] != "a" {
		t.Fatalf("first page: %v", firstBody)
	}
	account := items[0].(map[string]any)
	if len(account) != 14 || account["password_hash"] != nil || account["district_codes"] == nil {
		t.Fatalf("account field set: %v", account)
	}
	pageToken := firstBody["next_page_token"].(string)
	s.mu.Lock()
	s.users["c@test.invalid"] = user{ID: "c", Email: "c@test.invalid", CreatedAt: "2026-09-22T00:00:00Z"}
	s.mu.Unlock()
	second := call("/api/v1/export/accounts?page_token="+url.QueryEscape(pageToken), token)
	secondBody := decode(second)
	if second.Code != 200 || secondBody["next_page_token"] != nil || secondBody["items"].([]any)[0].(map[string]any)["account_id"] != "b" {
		t.Fatalf("snapshot continuation: %d %v", second.Code, secondBody)
	}
	if len(s.audit) != 2 || s.audit[0].Metadata["row_count"] != "1" || s.audit[1].Metadata["row_count"] != "1" {
		t.Fatalf("export audit: %+v", s.audit)
	}
	if w := call("/api/v1/export/accounts?updated_since=bad", token); w.Code != 422 || decode(w)["error"] != "INVALID_FILTER" {
		t.Fatalf("invalid instant: %d %s", w.Code, w.Body.String())
	}
	if w := call("/api/v1/export/accounts?page_token="+url.QueryEscape(pageToken)+"&updated_since=2026-09-20T00:00:00Z", token); w.Code != 400 {
		t.Fatalf("token must bind filter: %d %s", w.Code, w.Body.String())
	}
	if w := call("/api/v1/export/unknown", token); w.Code != 404 {
		t.Fatalf("unknown export: %d", w.Code)
	}
	if w := call("/api/v1/export/accounts", ""); w.Code != 401 {
		t.Fatalf("missing bearer: %d", w.Code)
	}
	s.mu.Lock()
	entry := s.integrationClients["city311-records-office"]
	entry.Active = false
	s.integrationClients["city311-records-office"] = entry
	s.mu.Unlock()
	if w := call("/api/v1/export/accounts", token); w.Code != 401 {
		t.Fatalf("revoked client: %d", w.Code)
	}
}

func TestDATARequiredAuditExportFiltersAndRate(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	s := &state{dataPath: t.TempDir(), users: map[string]user{}, roles: map[string]map[string]bool{}, audit: []auditEvent{{Actor: "", Object: "object-1", Action: "created", Time: "2026-09-20T00:00:00Z"}}, integrationClients: map[string]integrationClient{"city311-records-office": {ID: "city311-records-office", Scopes: []string{"crm.export"}, Active: true}}}
	mux := http.NewServeMux()
	registerDATARequiredExports(s, mux)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city311-records-office", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	call := func(path string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, path, nil)
		r.Header.Set("Authorization", "Bearer "+token)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	w := call("/api/v1/export/audit-events?updated_since=2026-09-20T00:00:00Z")
	if w.Code != 200 {
		t.Fatalf("audit export: %d %s", w.Code, w.Body.String())
	}
	var response struct {
		Items []map[string]any `json:"items"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &response); err != nil || len(response.Items) != 1 || len(response.Items[0]) != 11 || response.Items[0]["event_id"] != "AE-000000000001" {
		t.Fatalf("audit fields: %v %s", err, w.Body.String())
	}
	for i := 1; i < 60; i++ {
		if w := call("/api/v1/export/accounts"); w.Code != 200 {
			t.Fatalf("request %d: %d", i+1, w.Code)
		}
	}
	if w := call("/api/v1/export/accounts"); w.Code != 429 {
		t.Fatalf("request 61: %d", w.Code)
	} else {
		var body map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body["error"] != "RATE_LIMITED" {
			t.Fatalf("rate limit error: %v %s", err, w.Body.String())
		}
		retryAfter, err := strconv.Atoi(w.Header().Get("Retry-After"))
		if err != nil || retryAfter < 1 || retryAfter > 60 {
			t.Fatalf("Retry-After must be whole seconds in the rolling window: %q", w.Header().Get("Retry-After"))
		}
	}
}

func TestC311ExportEntityCannotBypassSignedBearerBoundary(t *testing.T) {
	// City311 annex 3.14 supersedes the DATA two-entity inventory. Register both
	// handlers and verify the newly supported entity cannot bypass bearer auth.
	s := &state{serviceRequests: map[string]serviceRequest{"SR-000001": {ID: "SR-000001"}}}
	mux := http.NewServeMux()
	registerDATA(s, mux)
	registerDATARequiredExports(s, mux)
	r := httptest.NewRequest(http.MethodGet, "/api/v1/export/service-requests", nil)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != http.StatusUnauthorized {
		t.Fatalf("City export must require signed bearer: %d %s", w.Code, w.Body.String())
	}
	var body map[string]any
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body["error"] != "UNAUTHENTICATED" {
		t.Fatalf("authenticated export boundary: %v %s", err, w.Body.String())
	}
}
