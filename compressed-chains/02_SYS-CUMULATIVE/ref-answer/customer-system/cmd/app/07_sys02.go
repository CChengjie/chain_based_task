package main

import (
	"encoding/json"
	"net/http"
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
		s.mu.Unlock()
		if !exists || input.Password != candidate.Password {
			jsonResponse(w, 401, map[string]string{"error": "INVALID_CREDENTIALS"})
			return
		}
		token := "session-" + input.Identifier
		s.mu.Lock()
		s.sessions[token] = input.Identifier
		s.recordLocked(input.Identifier, "session", "created", nil)
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]string{"session": token})
	})
	mux.HandleFunc("/api/v1/auth/session", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := s.sessions[r.Header.Get("X-Session")]
		s.mu.Unlock()
		if actor == "" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		jsonResponse(w, 200, map[string]string{"actor": actor})
	})
	mux.HandleFunc("/api/v1/auth/logout", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-02 (7.5.4): logout revokes the local session server-side.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		token := r.Header.Get("X-Session")
		s.mu.Lock()
		actor := s.sessions[token]
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		delete(s.sessions, token)
		s.recordLocked(actor, "session", "revoked", nil)
		s.mu.Unlock()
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
