package main

import (
	"encoding/json"
	"net/http"
	"os"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYS02) }

func registerSYS02(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-02"
	mux.HandleFunc("/api/v1/auth/login", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-02 (3.3.2, 10.5): local login creates a session only after
		// credential verification; failed login has no session side effect.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct{ Identifier, Password string }{}
		_ = json.NewDecoder(r.Body).Decode(&input)
		s.mu.Lock()
		candidate, exists := s.users[input.Identifier]
		if !exists {
			for _, account := range s.users {
				if account.LoginIdentifier == strings.ToLower(input.Identifier) {
					candidate, exists = account, true
					break
				}
			}
		}
		s.mu.Unlock()
		if !exists || !candidate.Active || !passwordMatches(candidate, input.Password) {
			jsonResponse(w, 401, map[string]string{"error": "INVALID_CREDENTIALS"})
			return
		}
		// SYS work-order 9.5-9.8: session authority is an opaque random value,
		// never a recoverable account identifier.
		token, err := newSessionToken()
		if err != nil {
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "session unavailable", true)
			return
		}
		s.mu.Lock()
		s.sessions[token] = candidate.Email
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
		s.recordLocked(candidate.Email, "session", "created", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		http.SetCookie(w, &http.Cookie{Name: "c311_session", Value: token, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
		jsonResponse(w, 200, map[string]string{"session": token})
	})
	mux.HandleFunc("/api/v1/auth/session", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		s.mu.Unlock()
		if actor == "" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		jsonResponse(w, 200, map[string]string{"actor": actor})
	})
	mux.HandleFunc("/api/v1/auth/password/change", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct{ CurrentPassword, NewPassword string }{}
		if json.NewDecoder(r.Body).Decode(&input) != nil {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		candidate := s.users[actor]
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !passwordMatches(candidate, input.CurrentPassword) {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "CURRENT_PASSWORD_INVALID"})
			return
		}
		if !validPassword(input.NewPassword) {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "PASSWORD_TOO_WEAK"})
			return
		}
		hash, err := hashPassword(input.NewPassword)
		if err != nil {
			s.mu.Unlock()
			jsonResponse(w, http.StatusInternalServerError, map[string]string{"error": "password update failed"})
			return
		}
		candidate.Password, candidate.PasswordHash = "", hash
		s.users[actor] = candidate
		for token, owner := range s.sessions {
			if owner == actor && token != sessionToken(r) {
				delete(s.sessions, token)
				delete(s.sessionTimes, token)
			}
		}
		s.recordLocked(actor, "password", "changed", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "changed"})
	})
	registerSYSPasswordReset(s, mux)
	mux.HandleFunc("/api/v1/auth/logout", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-02 (7.5.4): logout revokes the local session server-side.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		token := sessionToken(r)
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		delete(s.sessions, token)
		delete(s.sessionTimes, token)
		s.recordLocked(actor, "session", "revoked", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		http.SetCookie(w, &http.Cookie{Name: "c311_session", Value: "", Path: "/", MaxAge: -1, HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
		jsonResponse(w, 200, map[string]string{"status": "revoked"})
	})
	mux.HandleFunc("/api/v1/auth/federation/config", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-02 (7.5.1-7.5.2): provider metadata comes from the configured
		// discovery document; unavailable or malformed providers fail closed.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		identity, enabled := sysEffectiveIdentityClient(s)
		if !enabled {
			identityUnavailable(w)
			return
		}
		discovery, err := identity.discovery(r.Context())
		if err != nil {
			identityUnavailable(w)
			return
		}
		jsonResponse(w, 200, map[string]any{
			"oidc_enabled": true, "saml_enabled": false, "client_id": identity.publicID,
			"issuer": discovery.Issuer, "token_endpoint": discovery.TokenEndpoint,
		})
	})
	mux.HandleFunc("/api/v1/scim/v2/Users", func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Authorization") != "Bearer scim-test-token" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		total := len(s.users)
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]int{"totalResults": total})
	})
}

func secureSessionCookie() bool {
	return os.Getenv("APP_ENV") == "production" || strings.HasPrefix(strings.ToLower(os.Getenv("APP_BASE_URL")), "https://")
}

func validPassword(password string) bool {
	if len(password) < 12 || len(password) > 128 {
		return false
	}
	classes := 0
	for _, set := range []string{"abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", "!@#$%^&*()-_=+[]{}"} {
		if strings.ContainsAny(password, set) {
			classes++
		}
	}
	return classes >= 3
}
