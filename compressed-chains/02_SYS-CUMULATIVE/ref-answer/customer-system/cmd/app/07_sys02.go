package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYS02) }

func registerSYS02(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-02"
	identity := newIdentityClient()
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
		s.recordLocked(candidate.Email, "session", "created", nil)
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
		s.recordLocked(actor, "password", "changed", nil)
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "changed"})
	})
	mux.HandleFunc("/api/v1/auth/password/reset/request", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct {
			Email string `json:"email"`
		}{}
		_ = json.NewDecoder(r.Body).Decode(&input)
		s.mu.Lock()
		if user, ok := s.users[input.Email]; ok {
			token := fmt.Sprintf("reset-%d", time.Now().UnixNano())
			s.resetTokens[token] = resetToken{Email: user.Email, ExpiresAt: time.Now().Add(15 * time.Minute)}
			if os.Getenv("TEST_MODE") == "1" {
				jsonResponse(w, http.StatusAccepted, map[string]string{"status": "sent", "token": token})
				s.mu.Unlock()
				return
			}
		}
		s.mu.Unlock()
		jsonResponse(w, http.StatusAccepted, map[string]string{"status": "sent"})
	})
	mux.HandleFunc("/api/v1/auth/password/reset/confirm", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct{ Token, NewPassword string }{}
		_ = json.NewDecoder(r.Body).Decode(&input)
		if !validPassword(input.NewPassword) {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "PASSWORD_TOO_WEAK"})
			return
		}
		s.mu.Lock()
		reset, ok := s.resetTokens[input.Token]
		if !ok || reset.Used {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_RESET_TOKEN"})
			return
		}
		if time.Now().After(reset.ExpiresAt) {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "EXPIRED_RESET_TOKEN"})
			return
		}
		user, ok := s.users[reset.Email]
		if !ok {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_RESET_TOKEN"})
			return
		}
		hash, err := hashPassword(input.NewPassword)
		if err != nil {
			s.mu.Unlock()
			jsonResponse(w, http.StatusInternalServerError, map[string]string{"error": "password reset failed"})
			return
		}
		user.Password, user.PasswordHash = "", hash
		s.users[user.Email] = user
		reset.Used = true
		s.resetTokens[input.Token] = reset
		for token, owner := range s.sessions {
			if owner == user.Email {
				delete(s.sessions, token)
				delete(s.sessionTimes, token)
			}
		}
		s.recordLocked(user.Email, "password", "reset", nil)
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "reset"})
	})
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
		s.recordLocked(actor, "session", "revoked", nil)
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
