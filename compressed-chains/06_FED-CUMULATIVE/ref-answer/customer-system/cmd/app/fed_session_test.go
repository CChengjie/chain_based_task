package main

import (
	"encoding/json"
	"net/http"
	"net/url"
	"testing"
	"time"
)

func TestFederationSessionUsesInheritedLifetimeAndLogout(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	login := func() (string, map[string]any) {
		client := h.browser()
		status, projection, _ := h.login(t, client)
		if status != 200 {
			t.Fatal(status)
		}
		base, _ := url.Parse(h.app.URL)
		for _, cookie := range client.Jar.Cookies(base) {
			if cookie.Name == "city311_session" {
				return cookie.Value, projection
			}
		}
		t.Fatal("verified provider sign-in issued no cookie")
		return "", nil
	}
	first, firstProjection := login()
	second, secondProjection := login()
	if first == second || first == firstProjection["actor_id"] {
		t.Fatal("session predictable")
	}
	request := func(method, path, token string) (int, map[string]any) {
		req, _ := http.NewRequest(method, h.app.URL+path, nil)
		req.Header.Set("X-Session", token)
		if method == "POST" {
			req.Header.Set("X-CSRF-Token", sessionCSRF(token))
		}
		response, e := http.DefaultClient.Do(req)
		if e != nil {
			t.Fatal(e)
		}
		defer response.Body.Close()
		var body map[string]any
		json.NewDecoder(response.Body).Decode(&body)
		return response.StatusCode, body
	}
	if status, body := request("GET", "/api/v1/auth/profile", first); status != 200 || body["sub"] != "immutable-provider-account" {
		t.Fatal("verified profile projection unavailable", status)
	}
	if firstProjection["csrf_token"] == secondProjection["csrf_token"] {
		t.Fatal("CSRF not session-bound")
	}
	h.s.mu.Lock()
	h.s.sessionTimes[first] = sessionLifetime{CreatedAt: time.Now().Add(-time.Hour), LastUsed: time.Now().Add(-31 * time.Minute)}
	h.s.mu.Unlock()
	if status, _ := request("GET", "/api/v1/auth/profile", first); status != 401 {
		t.Fatal("idle expiry", status)
	}
	if status, _ := request("POST", "/api/v1/auth/federation/logout", second); status != 200 {
		t.Fatal("logout", status)
	}
	if status, _ := request("GET", "/api/v1/auth/profile", second); status != 401 {
		t.Fatal("revoked token", status)
	}
}
