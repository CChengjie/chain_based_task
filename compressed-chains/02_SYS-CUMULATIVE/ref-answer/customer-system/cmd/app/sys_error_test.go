package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYSAPIErrorsRetainFoundationEnvelope(t *testing.T) {
	s := sysTestState(t)
	s.users["reader"] = user{ID: "reader-id", Active: true, ActorType: "staff", Roles: []string{"workflow_designer"}, Departments: []string{"STREETS"}}
	s.sessions["reader-session"] = "reader"
	s.sessionTimes["reader-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	for _, test := range []struct {
		method, path, body, session string
		status                      int
	}{
		{"GET", "/api/v1/account/profile", "", "", 401},
		{"POST", "/api/v1/account/password", `{}`, "", 401},
		{"POST", "/api/v1/account/login-identifier", `{}`, "", 401},
		{"POST", "/api/v1/session", `{"login_identifier":"missing","password":"wrong"}`, "", 401},
		{"DELETE", "/api/v1/session", "", "", 401},
		{"GET", "/api/v1/admin/identity", "", "reader-session", 403},
		{"GET", "/api/v1/staff/audit-events", "", "reader-session", 403},
		{"POST", "/api/v1/auth/password-reset/confirm", `{"token":"unknown","new_password":"Valid-Password-123"}`, "", 422},
		{"POST", "/api/v1/system/attachments", `{}`, "", 422},
		{"PATCH", "/api/v1/preferences/language", `{"language":"invalid"}`, "", 422},
		{"GET", "/api/v1/does-not-exist", "", "", 404},
		{"PUT", "/api/v1/account/profile", `{}`, "", 405},
	} {
		t.Run(test.method+" "+test.path, func(t *testing.T) {
			r := httptest.NewRequest(test.method, test.path, strings.NewReader(test.body))
			if test.session != "" {
				r.AddCookie(&http.Cookie{Name: "city311_session", Value: test.session})
			}
			w := httptest.NewRecorder()
			mux.ServeHTTP(w, r)
			if w.Code != test.status {
				t.Fatalf("status=%d want=%d", w.Code, test.status)
			}
			var body map[string]any
			if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil {
				t.Fatal(err)
			}
			if _, ok := body["error"].(string); !ok {
				t.Fatal("error must be a string")
			}
			if _, ok := body["message"].(string); !ok {
				t.Fatal("message must be a string")
			}
			if _, ok := body["retryable"].(bool); !ok {
				t.Fatal("retryable must be a boolean")
			}
		})
	}
}
