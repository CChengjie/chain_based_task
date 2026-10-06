package main

import (
	"crypto/rand"
	"crypto/rsa"
	"encoding/json"
	"fmt"
	"github.com/golang-jwt/jwt/v5"
	"io"
	"net/http"
	"net/url"
	"strings"
	"testing"
	"time"
)

func logoutClaims(h *sysOIDCTestHarness, jti string) jwt.MapClaims {
	return jwt.MapClaims{"iss": h.provider.URL, "aud": "owned-client", "iat": time.Now().Unix(), "exp": time.Now().Add(2 * time.Minute).Unix(), "jti": jti, "sid": "provider-session-1", "sub": "immutable-provider-account", "events": map[string]any{"http://schemas.openid.net/event/backchannel-logout": map[string]any{}}}
}
func sendLogout(t *testing.T, h *sysOIDCTestHarness, claims jwt.MapClaims, key *rsa.PrivateKey, method string) int {
	t.Helper()
	token := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)
	token.Header["kid"] = "owned-key"
	encoded, e := token.SignedString(key)
	if e != nil {
		t.Fatal(e)
	}
	req, _ := http.NewRequest(method, h.app.URL+"/api/v1/auth/oidc/backchannel-logout", strings.NewReader(url.Values{"logout_token": {encoded}}.Encode()))
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	response, e := http.DefaultClient.Do(req)
	if e != nil {
		t.Fatal(e)
	}
	defer response.Body.Close()
	raw, _ := io.ReadAll(response.Body)
	if strings.Contains(string(raw), encoded) || strings.Contains(string(raw), "immutable-provider-account") {
		t.Fatal("logout echoed credential")
	}
	return response.StatusCode
}
func sessionStatus(t *testing.T, h *sysOIDCTestHarness, c *http.Client) int {
	t.Helper()
	r, e := c.Get(h.app.URL + "/api/v1/account/profile")
	if e != nil {
		t.Fatal(e)
	}
	r.Body.Close()
	return r.StatusCode
}
func TestOIDCBackchannelActualSignedLoginScopedImmediateRevocation(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.mutate = func(c jwt.MapClaims) { c["sid"] = "provider-session-1" }
	one, two := h.browser(), h.browser()
	if code, _, _ := h.login(t, one); code != 200 {
		t.Fatal(code)
	}
	h.mutate = func(c jwt.MapClaims) { c["sid"] = "provider-session-2" }
	if code, _, _ := h.login(t, two); code != 200 {
		t.Fatal(code)
	}
	// Same actor's unrelated local session is never revoked by a provider token.
	h.s.mu.Lock()
	actor := ""
	for _, value := range h.s.sessions {
		actor = value
		break
	}
	h.s.sessions["unrelated-local"] = actor
	h.s.sessionTimes["unrelated-local"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	h.s.mu.Unlock()
	claims := logoutClaims(h, "real-sid-logout")
	if code := sendLogout(t, h, claims, h.key, "POST"); code != 200 {
		t.Fatal(code)
	}
	if sessionStatus(t, h, one) != 401 || sessionStatus(t, h, two) != 200 {
		t.Fatal("sid logout affected wrong session")
	}
	h.s.mu.Lock()
	_, local := h.s.sessions["unrelated-local"]
	h.s.mu.Unlock()
	if !local {
		t.Fatal("local session revoked")
	}
	h.s.mu.Lock()
	h.s.load()
	h.s.mu.Unlock()
	if code := sendLogout(t, h, claims, h.key, "POST"); code != 401 {
		t.Fatal("replay accepted", code)
	}
	// A valid sub-only event revokes remaining sessions for this issuer/subject.
	subject := logoutClaims(h, "subject-only-logout")
	delete(subject, "sid")
	delete(subject, "exp")
	if code := sendLogout(t, h, subject, h.key, "POST"); code != 200 || sessionStatus(t, h, two) != 401 {
		t.Fatal("valid no-exp subject logout failed", code)
	}
	h.s.mu.Lock()
	_, local = h.s.sessions["unrelated-local"]
	h.s.mu.Unlock()
	if !local {
		t.Fatal("local session revoked")
	}
	// Persisted marker survives reload representation; raw JWT is never retained.
	raw, e := json.Marshal(h.s.persisted())
	if e != nil {
		t.Fatal(e)
	}
	var persisted persistedState
	if json.Unmarshal(raw, &persisted) != nil || persisted.Values[sysLogoutReplayKey(h.provider.URL, "real-sid-logout")] == "" {
		t.Fatal("replay marker not durable")
	}
}
func TestOIDCBackchannelRejectBoundariesNoAccountOrSessionMutation(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.mutate = func(c jwt.MapClaims) { c["sid"] = "provider-session-1" }
	browser := h.browser()
	if code, _, _ := h.login(t, browser); code != 200 {
		t.Fatal(code)
	}
	badKey, _ := rsa.GenerateKey(rand.Reader, 2048)
	cases := []struct {
		name   string
		change func(jwt.MapClaims)
		bad    bool
	}{
		{"signature", func(c jwt.MapClaims) {}, true}, {"issuer", func(c jwt.MapClaims) { c["iss"] = "https://other.example" }, false},
		{"audience", func(c jwt.MapClaims) { c["aud"] = "wrong-client" }, false}, {"expired", func(c jwt.MapClaims) { c["exp"] = time.Now().Add(-time.Second).Unix() }, false},
		{"future", func(c jwt.MapClaims) { c["iat"] = time.Now().Add(time.Minute).Unix() }, false}, {"old", func(c jwt.MapClaims) { c["iat"] = time.Now().Add(-6 * time.Minute).Unix() }, false},
		{"no-iat", func(c jwt.MapClaims) { delete(c, "iat") }, false}, {"no-jti", func(c jwt.MapClaims) { delete(c, "jti") }, false},
		{"nonce", func(c jwt.MapClaims) { c["nonce"] = "unexpected" }, false}, {"no-events", func(c jwt.MapClaims) { delete(c, "events") }, false},
		{"bad-event", func(c jwt.MapClaims) {
			c["events"] = map[string]any{"http://schemas.openid.net/event/backchannel-logout": true}
		}, false},
		{"no-identity", func(c jwt.MapClaims) { delete(c, "sid"); delete(c, "sub") }, false}, {"bad-sid", func(c jwt.MapClaims) { c["sid"] = 12 }, false},
	}
	for i, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			c := logoutClaims(h, fmt.Sprint(i))
			tc.change(c)
			key := h.key
			if tc.bad {
				key = badKey
			}
			h.s.mu.Lock()
			before, _ := json.Marshal(h.s.persisted())
			h.s.mu.Unlock()
			if code := sendLogout(t, h, c, key, "POST"); code != 401 {
				t.Fatal(code)
			}
			h.s.mu.Lock()
			after, _ := json.Marshal(h.s.persisted())
			h.s.mu.Unlock()
			if string(before) != string(after) {
				t.Fatal("invalid logout mutated persisted state")
			}
		})
	}
	if sessionStatus(t, h, browser) != 200 {
		t.Fatal("invalid logout revoked login")
	}
	if code := sendLogout(t, h, logoutClaims(h, "get-method"), h.key, "GET"); code != 405 {
		t.Fatal("logout route method not bounded", code)
	}
	// CSRF remains required on unrelated authenticated mutation paths.
	req, _ := http.NewRequest("DELETE", h.app.URL+"/api/v1/session", nil)
	response, e := browser.Do(req)
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 401 {
		t.Fatal("other route CSRF bypassed", response.StatusCode)
	}
}
func TestOIDCBackchannelConcurrentReplayExactlyOnce(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.mutate = func(c jwt.MapClaims) { c["sid"] = "provider-session-1" }
	browser := h.browser()
	if status, _, _ := h.login(t, browser); status != 200 {
		t.Fatal(status)
	}
	token := jwt.NewWithClaims(jwt.SigningMethodRS256, logoutClaims(h, "concurrent-once"))
	token.Header["kid"] = "owned-key"
	encoded, err := token.SignedString(h.key)
	if err != nil {
		t.Fatal(err)
	}
	results := make(chan int, 2)
	for i := 0; i < 2; i++ {
		go func() {
			req, _ := http.NewRequest("POST", h.app.URL+"/api/v1/auth/oidc/backchannel-logout", strings.NewReader(url.Values{"logout_token": {encoded}}.Encode()))
			req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
			response, err := http.DefaultClient.Do(req)
			if err != nil {
				results <- 0
				return
			}
			response.Body.Close()
			results <- response.StatusCode
		}()
	}
	one, two := <-results, <-results
	if !(one == 200 && two == 401 || one == 401 && two == 200) {
		t.Fatal("concurrent signed jti not exactly-once", one, two)
	}
	if sessionStatus(t, h, browser) != 401 {
		t.Fatal("valid event did not revoke session")
	}
}
