package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestCanonicalCredentialLifecycle(t *testing.T) {
	s := sysTestState(t)
	var notices []string
	s.sendMail = func(to, subject, body string) error {
		if to != "owner@example.test" {
			t.Fatalf("unexpected notification recipient: %s", to)
		}
		notices = append(notices, subject+"|"+body)
		return nil
	}
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["owner@example.test"] = user{Email: "owner@example.test", LoginIdentifier: "owner", PasswordHash: hash, Active: true}
	s.users["other@example.test"] = user{Email: "other@example.test", LoginIdentifier: "taken", Active: true}
	for _, token := range []string{"first", "second"} {
		s.sessions[token] = "owner@example.test"
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerSYSCredentials(s, mux)
	call := func(path, token, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodPost, path, strings.NewReader(body))
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	identifierPath := "/api/v1/account/login-identifier"
	if w := call(identifierPath, "", `{"login_identifier":"new-owner","current_password":"Aa1!validPassword"}`); w.Code != 401 {
		t.Fatalf("unauthenticated identifier change: %d", w.Code)
	}
	if w := call(identifierPath, "first", `{"login_identifier":"taken","current_password":"Aa1!validPassword"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "DUPLICATE") {
		t.Fatalf("duplicate identifier: %d %s", w.Code, w.Body.String())
	}
	if s.users["owner@example.test"].LoginIdentifier != "owner" || len(s.sessions) != 2 {
		t.Fatal("duplicate identifier changed account or sessions")
	}
	if w := call(identifierPath, "first", `{"login_identifier":"NEW-OWNER","current_password":"wrong"}`); w.Code != 422 || len(s.sessions) != 2 {
		t.Fatalf("wrong current password: %d", w.Code)
	}
	if w := call(identifierPath, "first", `{"login_identifier":"NEW-OWNER","current_password":"Aa1!validPassword"}`); w.Code != 200 || s.users["owner@example.test"].LoginIdentifier != "new-owner" || s.sessions["first"] == "" || s.sessions["second"] != "" {
		t.Fatalf("identifier update/session revocation: %d %s", w.Code, w.Body.String())
	}
	if len(notices) != 1 || !strings.Contains(notices[0], readCatalogue().Mail["account.login_identifier.changed"]["EN"]["subject"]) || strings.Contains(notices[0], "Aa1!validPassword") {
		t.Fatalf("identifier notification: %v", notices)
	}
	s.sessions["third"] = "owner@example.test"
	s.sessionTimes["third"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	passwordPath := "/api/v1/account/password"
	if w := call(passwordPath, "first", `{"current_password":"Aa1!validPassword","new_password":"short"}`); w.Code != 422 || !strings.Contains(w.Body.String(), "TOO_SHORT") || len(s.sessions) != 2 {
		t.Fatalf("invalid new password: %d %s", w.Code, w.Body.String())
	}
	if w := call(passwordPath, "first", `{"current_password":"Aa1!validPassword","new_password":"Bb2!newValidPassword"}`); w.Code != 200 || s.sessions["first"] == "" || s.sessions["third"] != "" {
		t.Fatalf("password update/session revocation: %d %s", w.Code, w.Body.String())
	}
	if passwordMatches(s.users["owner@example.test"], "Aa1!validPassword") || !passwordMatches(s.users["owner@example.test"], "Bb2!newValidPassword") {
		t.Fatal("superseded password remains usable")
	}
}
