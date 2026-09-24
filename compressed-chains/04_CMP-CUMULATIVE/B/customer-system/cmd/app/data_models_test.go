package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATAModelCatalogAuthorizationAndFields(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@example.test"] = user{Email: "admin@example.test", ActorType: "platform_administrator", Active: true}
	s.users["resident@example.test"] = user{Email: "resident@example.test", ActorType: "constituent", Active: true}
	for token, actor := range map[string]string{"admin-session": "admin@example.test", "resident-session": "resident@example.test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerDATAModels(s, mux)
	call := func(method, token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/api/gateway/models", nil)
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, tc := range []struct {
		token, errorCode string
		status           int
	}{
		{"", "UNAUTHENTICATED", http.StatusUnauthorized},
		{"resident-session", "FORBIDDEN", http.StatusForbidden},
	} {
		w := call(http.MethodGet, tc.token)
		var body struct {
			Error string `json:"error"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != tc.status || body.Error != tc.errorCode {
			t.Fatalf("token=%q: status=%d body=%s err=%v", tc.token, w.Code, w.Body.String(), err)
		}
	}
	w := call(http.MethodGet, "admin-session")
	if w.Code != http.StatusOK {
		t.Fatalf("admin: status=%d body=%s", w.Code, w.Body.String())
	}
	var body struct {
		Models []dataModel `json:"models"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil {
		t.Fatal(err)
	}
	want := map[string]bool{
		"account": true, "audit_event": true, "publication": true, "integration": true,
		"integration_client": true, "mail_delivery": true, "attachment": true,
		"operation": true, "sink_message": true, "domain_event": true,
	}
	allowedTypes := map[string]bool{"TEXT": true, "INTEGER": true, "DECIMAL": true, "BOOLEAN": true, "DATE": true, "DATETIME": true, "REFERENCE": true, "JSON": true}
	if len(body.Models) != len(want) {
		t.Fatalf("model count=%d, want %d", len(body.Models), len(want))
	}
	for _, model := range body.Models {
		if !want[model.Key] || len(model.Fields) == 0 {
			t.Fatalf("unexpected or empty model: %+v", model)
		}
		delete(want, model.Key)
		for _, field := range model.Fields {
			if field.Name == "" || !allowedTypes[field.Type] {
				t.Fatalf("invalid field: %+v", field)
			}
		}
	}
	if len(want) != 0 {
		t.Fatalf("missing models: %v", want)
	}
	if w := call(http.MethodPost, "admin-session"); w.Code != http.StatusMethodNotAllowed {
		t.Fatalf("POST status=%d body=%s", w.Code, w.Body.String())
	}
}
