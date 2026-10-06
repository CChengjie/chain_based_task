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

func TestRPTIntegrationRegisteredLiveScopeFiltersContinuation(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["admin"] = user{ID: "admin-id", Active: true}
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	s.users["manager"] = user{ID: "manager-id", Active: true, Department: "one", ActorType: "staff", PreferredLanguage: "EN"}
	s.roles["manager"] = map[string]bool{"department_manager": true}
	s.users["own"] = user{ID: "own-id", Active: true, Department: "one", ActorType: "staff", PreferredLanguage: "VI"}
	s.users["foreign"] = user{ID: "foreign-id", Active: true, Department: "two", ActorType: "staff", PreferredLanguage: "ES"}
	s.sessions["admin-session"] = "admin"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.saveLocked()
	m := http.NewServeMux()
	registerDATAClients(s, m)
	registerDATARequiredExports(s, m)
	call := func(method, path, body, auth string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		if auth == "admin-session" {
			r.Header.Set("X-Session", auth)
		} else {
			r.Header.Set("Authorization", "Bearer "+auth)
		}
		w := httptest.NewRecorder()
		m.ServeHTTP(w, r)
		return w
	}
	w := call("POST", "/api/v1/admin/integration-clients", `{"client_id":"actual-signed-client","granted_scopes":["crm.export"],"scope_account_id":"manager-id"}`, "admin-session")
	if w.Code != 201 {
		t.Fatalf("registry %d %s", w.Code, w.Body.String())
	}
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "actual-signed-client", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	w = call("GET", "/api/v1/export/accounts?page_size=100", "", token)
	if w.Code != 200 || strings.Contains(w.Body.String(), "foreign-id") || !strings.Contains(w.Body.String(), "own-id") {
		t.Fatalf("scope %d %s", w.Code, w.Body.String())
	}
	w = call("GET", "/api/v1/export/accounts?filter=preferred_language:eq:VI", "", token)
	if w.Code != 200 || strings.Contains(w.Body.String(), "manager-id") || !strings.Contains(w.Body.String(), "own-id") {
		t.Fatalf("filter %d %s", w.Code, w.Body.String())
	}
	w = call("GET", "/api/v1/export/accounts?filter=undefined:eq:canary", "", token)
	if w.Code != 422 || !strings.Contains(w.Body.String(), "INVALID_FILTER") {
		t.Fatal("unknown filter accepted")
	}
	w = call("GET", "/api/v1/export/accounts?page_size=1", "", token)
	var first struct {
		Next string `json:"next_page_token"`
	}
	json.Unmarshal(w.Body.Bytes(), &first)
	if w.Code != 200 || first.Next == "" {
		t.Fatal("cursor not produced")
	}
	u := s.users["manager"]
	u.Department = "two"
	s.users["manager"] = u
	s.saveLocked()
	w = call("GET", "/api/v1/export/accounts?page_size=1&page_token="+url.QueryEscape(first.Next), "", token)
	if w.Code != 400 {
		t.Fatalf("stale authority cursor %d %s", w.Code, w.Body.String())
	}
	w = call("GET", "/api/v1/export/accounts?page_size=100", "", token)
	if w.Code != 200 || strings.Contains(w.Body.String(), "own-id") || !strings.Contains(w.Body.String(), "foreign-id") {
		t.Fatal("new request ignored live scope")
	}
	delete(s.roles["manager"], "department_manager")
	w = call("GET", "/api/v1/export/accounts", "", token)
	if w.Code != 403 {
		t.Fatal("role loss ignored")
	}
}
