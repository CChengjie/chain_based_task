package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATAAdministratorCanReadDeclaredModels(t *testing.T) {
	s := sysTestState(t)
	s.users["admin@example.test"] = user{ID: "opaque-admin", Email: "admin@example.test", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}}
	s.sessions["admin-session"] = "admin@example.test"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	r := httptest.NewRequest("GET", "/api/gateway/models", nil)
	r.Header.Set("X-Session", "admin-session")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatalf("staff administrator must reach model registry: %d %s", w.Code, w.Body.String())
	}
	var result struct {
		Models []struct {
			Key string `json:"key"`
		} `json:"models"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil {
		t.Fatal(err)
	}
	keys := map[string]bool{}
	for _, model := range result.Models {
		if keys[model.Key] {
			t.Fatal("duplicate model", model.Key)
		}
		keys[model.Key] = true
	}
	for _, key := range []string{"account", "audit_event", "publication", "integration", "integration_client", "mail_delivery", "attachment", "operation", "sink_message", "domain_event", "reminder", "queue"} {
		if !keys[key] {
			t.Fatal("missing model", key)
		}
	}
}

func TestDATAAccountProjectionHasVersion(t *testing.T) {
	profile := profileProjection(user{ID: "opaque-account", Email: "resident@example.test", ActorType: "constituent", Active: true})
	if version, ok := profile["version"].(int); !ok || version < 1 {
		t.Fatalf("mutable account lacks positive version: %v", profile)
	}
}
