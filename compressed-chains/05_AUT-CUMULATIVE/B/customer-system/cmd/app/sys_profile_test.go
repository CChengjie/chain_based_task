package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYSProfileReadAndEditableFields(t *testing.T) {
	s := sysTestState(t)
	s.users["resident@example.test"] = user{ID: "resident-1", Email: "resident@example.test", LoginIdentifier: "resident", DisplayName: "Original", PreferredLanguage: "EN", ActorType: "constituent", ContactCategory: "RESIDENT", Active: true}
	s.sessions["valid"] = "resident@example.test"
	s.sessionTimes["valid"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYSProfile(s, mux)
	call := func(method, token, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/api/v1/account/profile", strings.NewReader(body))
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, method := range []string{http.MethodGet, http.MethodPatch} {
		if w := call(method, "", `{}`); w.Code != http.StatusUnauthorized {
			t.Fatalf("missing session for %s: %d %s", method, w.Code, w.Body.String())
		}
	}
	if w := call(http.MethodGet, "valid", ""); w.Code != http.StatusOK || !strings.Contains(w.Body.String(), `"contact_category":"RESIDENT"`) || !strings.Contains(w.Body.String(), `"login_identifier":"resident"`) {
		t.Fatalf("profile read: %d %s", w.Code, w.Body.String())
	}
	for _, body := range []string{
		`{"login_identifier":"hijacked"}`, `{"email":"other@example.test"}`,
		`{"preferred_language":"DE"}`, `{"contact_category":"UNKNOWN"}`,
		`{"email_opt_out":"yes"}`, `{"display_name":"Changed","email":"other@example.test"}`,
	} {
		if w := call(http.MethodPatch, "valid", body); w.Code != http.StatusUnprocessableEntity {
			t.Fatalf("invalid update %s: %d %s", body, w.Code, w.Body.String())
		}
		if account := s.users["resident@example.test"]; account.DisplayName != "Original" || account.LoginIdentifier != "resident" || account.Email != "resident@example.test" {
			t.Fatalf("invalid update changed account: %+v", account)
		}
	}
	if w := call(http.MethodPatch, "valid", `{"display_name":"Updated","preferred_language":"VI","contact_category":"BUSINESS","email_opt_out":true}`); w.Code != http.StatusOK {
		t.Fatalf("valid update: %d %s", w.Code, w.Body.String())
	}
	if account := s.users["resident@example.test"]; account.DisplayName != "Updated" || account.PreferredLanguage != "VI" || account.ContactCategory != "BUSINESS" || !account.EmailOptOut || account.LoginIdentifier != "resident" {
		t.Fatalf("updated account: %+v", account)
	}
	if w := call(http.MethodPatch, "valid", `{"display_name":"Again"}`); w.Code != http.StatusOK || s.users["resident@example.test"].PreferredLanguage != "VI" {
		t.Fatalf("omitted field changed: %d %s", w.Code, w.Body.String())
	}
}
