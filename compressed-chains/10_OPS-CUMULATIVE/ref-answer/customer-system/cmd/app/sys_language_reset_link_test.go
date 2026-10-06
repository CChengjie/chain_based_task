package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestPublicVocabularyResolvesRealSessionPreference(t *testing.T) {
	s := sysTestState(t)
	s.users["resident@example.test"] = user{Email: "resident@example.test", Active: true, PreferredLanguage: "VI"}
	s.sessions["genuine-session"] = "resident@example.test"
	s.sessionTimes["genuine-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	for _, tc := range []struct{ query, cookie, session, want string }{
		{"", "", "", "EN"}, {"", "", "genuine-session", "VI"},
		{"", "ES", "genuine-session", "ES"}, {"?language=EN", "ES", "genuine-session", "EN"},
		{"?language=ZZ", "ES", "genuine-session", "ES"}, {"?language=ZZ", "ZZ", "genuine-session", "VI"},
		{"", "", "unknown-session", "EN"}, {"?locale=ES", "", "genuine-session", "ES"},
	} {
		req := httptest.NewRequest("GET", "/api/v1/public/vocabularies"+tc.query, nil)
		if tc.cookie != "" {
			req.AddCookie(&http.Cookie{Name: "city311_language", Value: tc.cookie})
		}
		if tc.session != "" {
			req.AddCookie(&http.Cookie{Name: "city311_session", Value: tc.session})
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, req)
		if w.Code != 200 || !strings.Contains(w.Body.String(), `"language":"`+tc.want+`"`) {
			t.Fatalf("precedence %v: %d %s", tc, w.Code, w.Body.String())
		}
	}
}
func TestResetLinkPageUsesExistingPublicConfirmWithoutReflectingSecret(t *testing.T) {
	s := sysTestState(t)
	mux := http.NewServeMux()
	registerSYSPasswordReset(s, mux)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest("GET", "/auth/password-reset?token=secret-canary", nil))
	if w.Code != 200 || w.Header().Get("Cache-Control") != "no-store" || w.Header().Get("Referrer-Policy") != "no-referrer" || strings.Contains(w.Body.String(), "secret-canary") || !strings.Contains(w.Body.String(), "/api/v1/auth/password-reset/confirm") {
		t.Fatal("unsafe reset link page")
	}
	w = httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest("POST", "/auth/password-reset", nil))
	if w.Code != 405 {
		t.Fatal("reset form accepted unsupported method", w.Code)
	}
}
