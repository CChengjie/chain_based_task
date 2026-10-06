package main

import (
	"crypto/hmac"
	"net/http"
	"net/url"
	"os"
	"strings"
)

func explicitSessionToken(r *http.Request) string {
	for _, name := range []string{"city311_session", "c311_session"} {
		if c, err := r.Cookie(name); err == nil && c.Value != "" {
			return c.Value
		}
	}
	return r.Header.Get("X-Session")
}
func localIdentityMutation(path string) bool {
	switch path {
	case "/api/v1/accounts", "/api/v1/session", "/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/auth/registration", "/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request", "/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm", "/api/v1/auth/account-link/confirm", "/api/v1/auth/account-link/decline", "/api/v1/auth/link/confirm", "/api/v1/auth/link/decline":
		return true
	}
	return false
}
func identityCallback(path string) bool {
	switch path {
	case "/api/v1/auth/oidc/callback", "/api/v1/auth/saml/acs", "/api/v1/auth/saml/callback":
		return true
	}
	return false
}

// DATA 9.1-9.2, 9.12, 9.15-9.21: run before any API mutation handler.
func dataRequestSecurity(s *state, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		unsafe := r.Method == http.MethodPost || r.Method == http.MethodPut || r.Method == http.MethodPatch || r.Method == http.MethodDelete
		if !unsafe || !strings.HasPrefix(r.URL.Path, "/api/") || identityCallback(r.URL.Path) || (r.Method == http.MethodPost && r.URL.Path == "/api/v1/auth/oidc/backchannel-logout") {
			next.ServeHTTP(w, r)
			return
		}
		token := explicitSessionToken(r)
		if token != "" {
			s.mu.Lock()
			actor := actorFrom(r, s)
			s.mu.Unlock()
			supplied := r.Header.Get("X-CSRF-Token")
			if actor == "" || supplied == "" || !hmac.Equal([]byte(supplied), []byte(sessionCSRF(token))) {
				apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "session CSRF token required", false)
				return
			}
		} else if r.Method == http.MethodPost && localIdentityMutation(r.URL.Path) {
			// Bearer exemption is from CSRF, not from local identity Origin.
			base, err := url.Parse(os.Getenv("APP_BASE_URL"))
			expected := ""
			if err == nil && base.Scheme != "" && base.Host != "" {
				expected = base.Scheme + "://" + base.Host
			}
			if expected == "" || r.Header.Get("Origin") != expected {
				apiError(w, http.StatusForbidden, "FORBIDDEN", "local identity origin required", false)
				return
			}
		}
		next.ServeHTTP(w, r)
	})
}
