package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestAccountCredentialAuditUsesStablePublicIdentityWithoutSecrets(t *testing.T) {
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["owner@example.test"] = user{ID: "opaque-account-id", Email: "owner@example.test", LoginIdentifier: "old-name", PasswordHash: hash, Active: true}
	s.sessions["session"] = "owner@example.test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.sendMail = func(string, string, string) error { return nil }
	mux := http.NewServeMux()
	registerSYSCredentials(s, mux)
	for _, tc := range []struct{ path, body, field string }{
		{"/api/v1/account/password", `{"current_password":"Aa1!validPassword","new_password":"Bb2!newValidPassword"}`, "password"},
		{"/api/v1/account/login-identifier", `{"current_password":"Bb2!newValidPassword","login_identifier":"new-name"}`, "login_identifier"},
	} {
		r := httptest.NewRequest("POST", tc.path, strings.NewReader(tc.body))
		r.Header.Set("X-Session", "session")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != 200 {
			t.Fatal(w.Code, w.Body.String())
		}
		event := s.audit[len(s.audit)-1]
		if event.Object != "opaque-account-id" || event.Actor != "owner@example.test" {
			t.Fatal("unstable public account audit identity")
		}
		before, after := sysExportSafeValues(event.Metadata["before_values"]), sysExportSafeValues(event.Metadata["after_values"])
		if before[tc.field] == nil || after[tc.field] == nil {
			t.Fatal("changed field absent")
		}
		joined := event.Metadata["before_values"] + event.Metadata["after_values"]
		if strings.Contains(joined, "Aa1!validPassword") || strings.Contains(joined, "Bb2!newValidPassword") || strings.Contains(joined, hash) {
			t.Fatal("credential persisted in audit")
		}
		if tc.field == "login_identifier" && (before[tc.field] != "old-name" || after[tc.field] != "new-name") {
			t.Fatal("incorrect actual field change")
		}
	}
}

func TestAuditSanitizerOnlyRetainsLiteralRedactedPasswordMarker(t *testing.T) {
	for _, raw := range []string{`{"password":"plain-secret"}`, `{"password":{"value":"secret"}}`, `{"password":["secret"]}`, `{"password_hash":"hash-secret"}`, `{"nested":{"password":"plain-secret"}}`} {
		safe := sysExportSafeValues(raw)
		if safe["password"] != nil || safe["password_hash"] != nil {
			t.Fatal("secret retained", safe)
		}
	}
	if sysExportSafeValues(`{"password":"[REDACTED]"}`)["password"] != "[REDACTED]" {
		t.Fatal("redaction marker lost")
	}
}
