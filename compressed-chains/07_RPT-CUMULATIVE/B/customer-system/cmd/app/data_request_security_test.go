package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATARequestSecurityBeforeHandlers(t *testing.T) {
	t.Setenv("SESSION_SECRET", "test-secret")
	t.Setenv("APP_BASE_URL", "https://crm.example.test/app")
	s := sysTestState(t)
	s.ensureState()
	s.users["staff@test"] = user{Email: "staff@test", Active: true, ActorType: "staff"}
	now := time.Now()
	for _, token := range []string{"one", "two", "expired"} {
		s.sessions[token] = "staff@test"
		s.sessionTimes[token] = sessionLifetime{CreatedAt: now, LastUsed: now}
	}
	s.sessionTimes["expired"] = sessionLifetime{CreatedAt: now.Add(-9 * time.Hour), LastUsed: now}
	invoked := 0
	handler := dataRequestSecurity(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { invoked++; w.WriteHeader(204) }))
	call := func(method, path, session, csrf, origin, bearer string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, nil)
		if session != "" {
			r.Header.Set("X-Session", session)
		}
		if csrf != "" {
			r.Header.Set("X-CSRF-Token", csrf)
		}
		if origin != "" {
			r.Header.Set("Origin", origin)
		}
		if bearer != "" {
			r.Header.Set("Authorization", "Bearer "+bearer)
		}
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	for _, root := range []string{"/api/v1/admin/integration-clients/office/revoke", "/api/v1/admin/workflows", "/api/compose/record", "/api/gateway/routes"} {
		for _, method := range []string{"POST", "PUT", "PATCH", "DELETE"} {
			before := invoked
			w := call(method, root, "one", "", "", "")
			if w.Code != 401 || invoked != before {
				t.Errorf("unprotected %s %s %d", method, root, w.Code)
			}
			var p map[string]any
			json.Unmarshal(w.Body.Bytes(), &p)
			if p["error"] != "UNAUTHENTICATED" {
				t.Errorf("wrong error %s", w.Body)
			}
		}
	}
	for _, tc := range []struct{ session, csrf string }{{"one", "junk"}, {"two", sessionCSRF("one")}, {"expired", sessionCSRF("expired")}, {"gone", sessionCSRF("gone")}} {
		before := invoked
		if w := call("POST", "/api/v1/admin/workflows", tc.session, tc.csrf, "", ""); w.Code != 401 || invoked != before {
			t.Errorf("bad token accepted: %v", tc)
		}
	}
	if w := call("POST", "/api/v1/admin/workflows", "one", sessionCSRF("one"), "", ""); w.Code != 204 {
		t.Errorf("valid token rejected %d", w.Code)
	}
	for _, tc := range []struct{ method, path, bearer string }{{"GET", "/api/v1/admin/workflows", ""}, {"POST", "/api/v1/export/accounts", "valid-bearer"}, {"POST", "/api/v1/auth/saml/acs", ""}, {"POST", "/api/v1/auth/oidc/callback", ""}, {"POST", "/api/v1/public-operation", ""}} {
		if w := call(tc.method, tc.path, "", "", "", tc.bearer); w.Code != 204 {
			t.Errorf("exemption rejected %v", tc)
		}
	}
	for _, origin := range []string{"", "https://attacker.test", "https://crm.example.test/app"} {
		before := invoked
		if w := call("POST", "/api/v1/auth/login", "", "", origin, ""); w.Code != 403 || invoked != before {
			t.Errorf("bad origin accepted %q", origin)
		}
	}
	if w := call("POST", "/api/v1/auth/login", "", "", "https://crm.example.test", ""); w.Code != 204 {
		t.Error("valid origin rejected")
	}
	// Invalid Bearer alongside a real cookie cannot bypass session CSRF.
	before := invoked
	if w := call("POST", "/api/v1/admin/workflows", "one", "", "", "invalid"); w.Code != 401 || invoked != before {
		t.Error("bearer header bypassed cookie protection")
	}
}

func TestDATACSRFNegativeCannotRevokeIntegrationClient(t *testing.T) {
	t.Setenv("SESSION_SECRET", "isolated-secret")
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@test"] = user{Email: "admin@test", Active: true, ActorType: "platform_administrator"}
	s.sessions["session"] = "admin@test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerDATAClients(s, mux)
	registerSYSSession(s, mux)
	handler := dataRequestSecurity(s, mux)
	call := func(method, path, csrf string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, nil)
		r.Header.Set("X-Session", "session")
		if csrf != "" {
			r.Header.Set("X-CSRF-Token", csrf)
		}
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/admin/integration-clients/city311-records-office/revoke"
	for _, method := range []string{"POST", "PUT", "PATCH", "DELETE"} {
		if w := call(method, path, ""); w.Code != 401 {
			t.Errorf("CSRF absence %s %d", method, w.Code)
		}
	}
	if active, _ := s.lookupIntegrationClient("city311-records-office"); !active || len(s.audit) != 0 {
		t.Fatal("CSRF negative changed client/audit state")
	}
	projection := call("GET", "/api/v1/session", "")
	var payload map[string]any
	json.Unmarshal(projection.Body.Bytes(), &payload)
	token, _ := payload["csrf_token"].(string)
	if token == "" {
		t.Fatal("genuine CSRF projection absent")
	}
	if w := call("POST", path, token); w.Code != 200 {
		t.Fatalf("valid projected CSRF %d %s", w.Code, w.Body)
	}
	if active, _ := s.lookupIntegrationClient("city311-records-office"); active || len(s.audit) != 1 {
		t.Fatal("valid CSRF did not reach mutation handler")
	}
}
