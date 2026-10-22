package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYSRejectsSpoofedActorAndUsesOpaqueSessions(t *testing.T) {
	t.Setenv("APP_BASE_URL", "https://city.example")
	t.Setenv("APP_ENV", "")
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["resident@example.test"] = user{Email: "resident@example.test", PasswordHash: hash, Active: true, ActorType: "staff", Roles: []string{"service_agent"}}
	s.roles["resident@example.test"] = map[string]bool{"system.read": true}
	mux := http.NewServeMux()
	registerSYS01(s, mux)
	registerSYS02(s, mux)

	spoof := httptest.NewRequest(http.MethodPost, "/api/v1/system/roles/grant", strings.NewReader(`{"Actor":"resident@example.test","Permission":"system.users.write"}`))
	spoof.Header.Set("X-Actor", "platform-admin")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, spoof)
	if w.Code != http.StatusUnauthorized || s.permitted("resident@example.test", "system.users.write") {
		t.Fatalf("spoofed actor granted authority: status=%d body=%s", w.Code, w.Body.String())
	}

	login := func() *http.Cookie {
		r := httptest.NewRequest(http.MethodPost, "/api/v1/auth/login", strings.NewReader(`{"Identifier":"resident@example.test","Password":"Aa1!validPassword"}`))
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != http.StatusOK || len(w.Result().Cookies()) != 1 {
			t.Fatalf("login failed: status=%d body=%s", w.Code, w.Body.String())
		}
		return w.Result().Cookies()[0]
	}
	first, second := login(), login()
	if first.Value == second.Value || len(first.Value) != 64 || strings.Contains(first.Value, "resident") || !first.Secure || !first.HttpOnly || first.SameSite != http.SameSiteLaxMode {
		t.Fatalf("unsafe session cookies: first=%+v second=%+v", first, second)
	}
	protected := func(cookie *http.Cookie) int {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/system/protected", nil)
		r.AddCookie(cookie)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w.Code
	}
	if got := protected(first); got != http.StatusOK {
		t.Fatalf("valid cookie denied: %d", got)
	}
	logout := httptest.NewRequest(http.MethodPost, "/api/v1/auth/logout", nil)
	logout.AddCookie(first)
	w = httptest.NewRecorder()
	mux.ServeHTTP(w, logout)
	if w.Code != http.StatusOK || protected(first) != http.StatusUnauthorized || protected(second) != http.StatusOK {
		t.Fatal("logout did not revoke only its session")
	}
	account := s.users["resident@example.test"]
	account.Active = false
	s.users["resident@example.test"] = account
	if protected(second) != http.StatusUnauthorized {
		t.Fatal("deactivated account retained session authority")
	}
	inactiveLogin := httptest.NewRequest(http.MethodPost, "/api/v1/auth/login", strings.NewReader(`{"Identifier":"resident@example.test","Password":"Aa1!validPassword"}`))
	w = httptest.NewRecorder()
	mux.ServeHTTP(w, inactiveLogin)
	if w.Code != http.StatusUnauthorized || len(w.Result().Cookies()) != 0 {
		t.Fatalf("deactivated account established a session: status=%d body=%s", w.Code, w.Body.String())
	}
}

func TestCanonicalSessionLifecycleAndExpiry(t *testing.T) {
	t.Setenv("APP_BASE_URL", "https://city.example")
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["resident@example.test"] = user{ID: "resident-1", Email: "resident@example.test", LoginIdentifier: "resident", DisplayName: "Resident", ActorType: "constituent", PasswordHash: hash, Active: true}
	mux := http.NewServeMux()
	registerSYSSession(s, mux)
	registerSYS01(s, mux)
	call := func(method string, cookie *http.Cookie, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/api/v1/session", strings.NewReader(body))
		if cookie != nil {
			r.AddCookie(cookie)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	if w := call(http.MethodGet, nil, ""); w.Code != http.StatusOK || !strings.Contains(w.Body.String(), "public_visitor") {
		t.Fatalf("visitor projection: %d %s", w.Code, w.Body.String())
	}
	for _, identifier := range []string{"missing", "resident"} {
		w := call(http.MethodPost, nil, `{"login_identifier":"`+identifier+`","password":"wrong"}`)
		if w.Code != http.StatusUnauthorized || !strings.Contains(w.Body.String(), `"error":"UNAUTHENTICATED"`) {
			t.Fatalf("invalid credentials diverged: %d %s", w.Code, w.Body.String())
		}
	}
	login := func() *http.Cookie {
		w := call(http.MethodPost, nil, `{"login_identifier":"resident","password":"Aa1!validPassword"}`)
		if w.Code != http.StatusOK || len(w.Result().Cookies()) != 1 {
			t.Fatalf("canonical login: %d %s", w.Code, w.Body.String())
		}
		var projection map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &projection); err != nil || projection["actor_id"] != "resident-1" || projection["display_name"] != "Resident" {
			t.Fatalf("invalid projection: %s %v", w.Body.String(), err)
		}
		for _, key := range []string{"application_roles", "department_codes", "district_codes", "capabilities"} {
			if _, ok := projection[key]; !ok {
				t.Fatalf("projection missing %s", key)
			}
		}
		cookie := w.Result().Cookies()[0]
		if cookie.Name != "city311_session" || len(cookie.Value) != 64 || !cookie.HttpOnly || !cookie.Secure || cookie.SameSite != http.SameSiteLaxMode || cookie.Path != "/" {
			t.Fatalf("invalid cookie: %+v", cookie)
		}
		return cookie
	}
	first, second := login(), login()
	if first.Value == second.Value {
		t.Fatal("sessions reused a token")
	}
	if w := call(http.MethodDelete, first, ""); w.Code != http.StatusOK {
		t.Fatalf("logout: %d %s", w.Code, w.Body.String())
	}
	if w := call(http.MethodDelete, first, ""); w.Code != http.StatusUnauthorized {
		t.Fatalf("revoked token remained valid: %d", w.Code)
	}
	if w := call(http.MethodGet, second, ""); w.Code != http.StatusOK || !strings.Contains(w.Body.String(), "resident-1") {
		t.Fatalf("other session revoked: %d %s", w.Code, w.Body.String())
	}
	for name, lifetime := range map[string]sessionLifetime{
		"idle":     {CreatedAt: time.Now().Add(-time.Hour), LastUsed: time.Now().Add(-31 * time.Minute)},
		"absolute": {CreatedAt: time.Now().Add(-9 * time.Hour), LastUsed: time.Now().Add(-time.Minute)},
	} {
		t.Run(name, func(t *testing.T) {
			cookie := login()
			s.mu.Lock()
			s.sessionTimes[cookie.Value] = lifetime
			s.saveLocked()
			s.mu.Unlock()
			restarted := sysTestState(t)
			restarted.dataPath = s.dataPath
			restarted.load()
			if got := restarted.sessionTimes[cookie.Value]; !got.CreatedAt.Equal(lifetime.CreatedAt) {
				t.Fatalf("restart lost session clock: %+v", got)
			}
			restartMux := http.NewServeMux()
			registerSYSSession(restarted, restartMux)
			r := httptest.NewRequest(http.MethodDelete, "/api/v1/session", nil)
			r.AddCookie(cookie)
			w := httptest.NewRecorder()
			restartMux.ServeHTTP(w, r)
			if w.Code != http.StatusUnauthorized || restarted.sessions[cookie.Value] != "" {
				t.Fatalf("expired session retained authority: %d %s", w.Code, w.Body.String())
			}
		})
	}
}
