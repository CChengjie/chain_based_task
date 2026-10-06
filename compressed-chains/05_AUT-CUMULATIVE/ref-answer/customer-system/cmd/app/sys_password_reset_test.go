package main

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

func TestSYSPasswordResetLifecycle(t *testing.T) {
	t.Setenv("TEST_MODE", "1")
	t.Setenv("APP_BASE_URL", "https://city.example")
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["owner@example.test"] = user{Email: "owner@example.test", PasswordHash: hash, Active: true}
	s.users["inactive@example.test"] = user{Email: "inactive@example.test", Active: false}
	s.sessions["session"] = "owner@example.test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	var sent []string
	s.sendMail = func(to, subject, body string) error {
		if to != "owner@example.test" {
			t.Fatalf("mail to unexpected account: %s", to)
		}
		sent = append(sent, subject+"|"+body)
		return nil
	}
	mux := http.NewServeMux()
	registerSYS02(s, mux)
	call := func(path, body string) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodPost, path, strings.NewReader(body)))
		return w
	}
	request := "/api/v1/auth/password-reset/request"
	confirm := "/api/v1/auth/password-reset/confirm"
	for _, email := range []string{"missing@example.test", "inactive@example.test", "owner@example.test"} {
		w := call(request, `{"email":"`+email+`"}`)
		if w.Code != http.StatusAccepted || w.Body.String() != "{\"status\":\"sent\"}\n" || strings.Contains(w.Body.String(), "token") {
			t.Fatalf("enumerating reset response: %d %s", w.Code, w.Body.String())
		}
	}
	if len(sent) != 1 {
		t.Fatalf("expected one message, got %d", len(sent))
	}
	token := sysTestResetToken(t, sent[0])
	if len(token) != 64 || s.resetTokens[token].Email != "" || s.resetTokens[resetTokenDigest(token)].Email != "owner@example.test" {
		t.Fatal("reset token is predictable, absent, or stored in plaintext")
	}
	if w := call(confirm, `{"token":"unknown","new_password":"Bb2!newValidPassword"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "INVALID_RESET_TOKEN") {
		t.Fatalf("unknown token: %d %s", w.Code, w.Body.String())
	}
	if w := call("/api/v1/auth/password/reset/request", `{"email":"owner@example.test"}`); w.Code != 202 || len(sent) != 2 {
		t.Fatalf("legacy path did not use same issuance: %d", w.Code)
	}
	if w := call(confirm, `{"token":"`+token+`","new_password":"Bb2!newValidPassword"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "INVALID_RESET_TOKEN") {
		t.Fatalf("earlier token remained usable: %d %s", w.Code, w.Body.String())
	}
	latest := sysTestResetToken(t, sent[1])
	reset := s.resetTokens[resetTokenDigest(latest)]
	reset.ExpiresAt = time.Now().Add(-time.Second)
	s.resetTokens[resetTokenDigest(latest)] = reset
	if w := call(confirm, `{"token":"`+latest+`","new_password":"Bb2!newValidPassword"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "EXPIRED_RESET_TOKEN") {
		t.Fatalf("expired token remained usable: %d %s", w.Code, w.Body.String())
	}
	call(request, `{"email":"owner@example.test"}`)
	latest = sysTestResetToken(t, sent[2])
	if w := call("/api/v1/auth/password/reset/confirm", `{"token":"`+latest+`","new_password":"Bb2!newValidPassword"}`); w.Code != 200 {
		t.Fatalf("valid reset failed: %d %s", w.Code, w.Body.String())
	}
	if s.sessions["session"] != "" || !passwordMatches(s.users["owner@example.test"], "Bb2!newValidPassword") || passwordMatches(s.users["owner@example.test"], "Aa1!validPassword") {
		t.Fatal("reset did not revoke sessions or replace password")
	}
	if len(sent) != 4 || strings.Contains(sent[3], latest) {
		t.Fatalf("security notification missing or leaked token: %v", sent)
	}
	if w := call(confirm, `{"token":"`+latest+`","new_password":"Cc3!nextValidPassword"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "INVALID_RESET_TOKEN") {
		t.Fatalf("used token remained usable: %d %s", w.Code, w.Body.String())
	}
}

func TestSYSFailedResetDeliveryLeavesNoUsableToken(t *testing.T) {
	s := sysTestState(t)
	s.users["owner@example.test"] = user{Email: "owner@example.test", Active: true}
	s.sendMail = func(_, _, _ string) error { return errors.New("unavailable") }
	mux := http.NewServeMux()
	registerSYS02(s, mux)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest(http.MethodPost, "/api/v1/auth/password-reset/request", strings.NewReader(`{"email":"owner@example.test"}`)))
	if w.Code != 202 || len(s.resetTokens) != 0 || strings.Contains(w.Body.String(), "unavailable") {
		t.Fatalf("failed delivery exposed state: %d %s tokens=%v", w.Code, w.Body.String(), s.resetTokens)
	}
}

func sysTestResetToken(t *testing.T, message string) string {
	t.Helper()
	fields := strings.Fields(message)
	link, err := url.Parse(fields[len(fields)-1])
	if err != nil || link.Scheme != "https" || link.Host != "city.example" || link.Path != "/auth/password-reset" {
		t.Fatal("reset link is absent or has wrong supplied origin")
	}
	return link.Query().Get("token")
}
