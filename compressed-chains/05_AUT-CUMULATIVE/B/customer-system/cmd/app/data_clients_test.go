package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATAIntegrationClientRevocation(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@example.test"] = user{Email: "admin@example.test", ActorType: "platform_administrator", Active: true}
	s.users["resident@example.test"] = user{Email: "resident@example.test", ActorType: "constituent", Active: true}
	for token, actor := range map[string]string{"admin-session": "admin@example.test", "resident-session": "resident@example.test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerDATAClients(s, mux)
	call := func(method, path, token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, nil)
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/admin/integration-clients/city311-records-office/revoke"
	if w := call(http.MethodPost, path, ""); w.Code != http.StatusUnauthorized {
		t.Fatalf("anonymous revocation: %d %s", w.Code, w.Body.String())
	}
	if w := call(http.MethodPost, path, "resident-session"); w.Code != http.StatusForbidden {
		t.Fatalf("resident revocation: %d %s", w.Code, w.Body.String())
	}
	if active, grants := s.lookupIntegrationClient("city311-records-office"); !active || len(grants) != 1 || grants[0] != "crm.export" {
		t.Fatalf("initial client: active=%v grants=%v", active, grants)
	}
	if w := call(http.MethodPost, path, "admin-session"); w.Code != http.StatusOK {
		t.Fatalf("admin revocation: %d %s", w.Code, w.Body.String())
	}
	if active, _ := s.lookupIntegrationClient("city311-records-office"); active {
		t.Fatal("revoked client remains active")
	}
	if w := call(http.MethodPost, "/api/v1/admin/integration-clients/city311-records-office/reinstate", "admin-session"); w.Code != http.StatusOK {
		t.Fatalf("reinstate: %d %s", w.Code, w.Body.String())
	}
	if active, _ := s.lookupIntegrationClient("city311-records-office"); !active || len(s.audit) != 2 || s.audit[0].Actor != "admin@example.test" {
		t.Fatalf("client/audit state: active=%v audit=%+v", active, s.audit)
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	if active, grants := reloaded.lookupIntegrationClient("city311-records-office"); !active || len(grants) != 1 {
		t.Fatalf("registry lost after restart: active=%v grants=%v", active, grants)
	}
}
