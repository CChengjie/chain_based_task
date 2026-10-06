package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func sysTestState(t *testing.T) *state {
	t.Helper()
	return &state{dataPath: t.TempDir(), values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, sessionTimes: map[string]sessionLifetime{}, users: map[string]user{}, resetTokens: map[string]resetToken{}, attachments: map[string]attachment{}}
}

func sysCall(mux *http.ServeMux, method, path, body string) *httptest.ResponseRecorder {
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest(method, path, bytes.NewBufferString(body)))
	return w
}

func TestRegistrationValidatesAndHashesPassword(t *testing.T) {
	s := sysTestState(t)
	mux := http.NewServeMux()
	registerSYSAccounts(s, mux)
	for _, tc := range []struct{ body, field, code string }{
		{`{"login_identifier":"resident","display_name":"Resident","password":"Aa1!validPassword"}`, "/email", "REQUIRED"},
		{`{"email":[],"login_identifier":"resident","display_name":"Resident","password":"Aa1!validPassword"}`, "/email", "INVALID_FORMAT"},
		{`{"email":"resident@example.test","login_identifier":"bad identifier","display_name":"Resident","password":"Aa1!validPassword"}`, "/login_identifier", "INVALID_FORMAT"},
		{`{"email":"resident@example.test","login_identifier":"resident","display_name":"Resident","password":"Aa1!short"}`, "/password", "TOO_SHORT"},
		{`{"email":"resident@example.test","login_identifier":"resident","display_name":"Resident","password":"abcdefghijkl"}`, "/password", "INVALID_VALUE"},
	} {
		w := sysCall(mux, http.MethodPost, "/api/v1/accounts", tc.body)
		var result struct {
			Error  string                         `json:"error"`
			Errors []struct{ Field, Code string } `json:"errors"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil || w.Code != 422 || result.Error != "VALIDATION_ERROR" || len(result.Errors) != 1 || result.Errors[0].Field != tc.field || result.Errors[0].Code != tc.code {
			t.Fatalf("status=%d body=%s err=%v", w.Code, w.Body.String(), err)
		}
	}
	body := `{"email":"resident@example.test","login_identifier":"Resident","display_name":"Resident","password":"Aa1!validPassword"}`
	if w := sysCall(mux, http.MethodPost, "/api/v1/accounts", body); w.Code != 202 {
		t.Fatalf("registration: %d %s", w.Code, w.Body.String())
	}
	stored := s.users["resident@example.test"]
	if stored.Password != "" || stored.PasswordHash == "" || stored.PasswordHash == "Aa1!validPassword" || stored.LoginIdentifier != "resident" || !passwordMatches(stored, "Aa1!validPassword") || passwordMatches(stored, "wrong") {
		t.Fatalf("invalid stored account: %+v", stored)
	}
	if w := sysCall(mux, http.MethodPost, "/api/v1/accounts", body); w.Code != 202 || len(s.users) != 1 {
		t.Fatalf("duplicate registration: %d %s", w.Code, w.Body.String())
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	if !passwordMatches(reloaded.users["resident@example.test"], "Aa1!validPassword") {
		t.Fatal("registration did not survive restart")
	}
}

func TestLanguagePreferenceUpdatesOnlyValidSession(t *testing.T) {
	s := sysTestState(t)
	s.users["resident@example.test"] = user{Email: "resident@example.test", PreferredLanguage: "EN", Active: true}
	s.sessions["session"] = "resident@example.test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYSAccounts(s, mux)
	r := httptest.NewRequest(http.MethodPatch, "/api/v1/preferences/language", bytes.NewBufferString(`{"language":"ES"}`))
	r.Header.Set("X-Session", "session")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 200 || s.users["resident@example.test"].PreferredLanguage != "ES" || len(w.Result().Cookies()) != 1 {
		t.Fatalf("valid preference: %d %s", w.Code, w.Body.String())
	}
	cookie := w.Result().Cookies()[0]
	if cookie.Name != "city311_language" || cookie.Value != "ES" || cookie.Path != "/" || !cookie.HttpOnly || cookie.SameSite != http.SameSiteLaxMode || cookie.MaxAge != 0 {
		t.Fatalf("invalid cookie: %+v", cookie)
	}
	r = httptest.NewRequest(http.MethodPatch, "/api/v1/preferences/language", bytes.NewBufferString(`{"language":"DE"}`))
	r.Header.Set("X-Session", "session")
	w = httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 422 || s.users["resident@example.test"].PreferredLanguage != "ES" || len(w.Result().Cookies()) != 0 {
		t.Fatalf("invalid preference changed state: %d %s", w.Code, w.Body.String())
	}
}
