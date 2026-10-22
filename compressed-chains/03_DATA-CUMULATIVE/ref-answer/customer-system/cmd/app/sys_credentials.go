package main

import (
	"encoding/json"
	"io"
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerSYSCredentials) }

func registerSYSCredentials(s *state, mux routeRegistrar) {
	// SYS work-order 10.5-10.9: password changes preserve only the caller's session.
	mux.HandleFunc("/api/v1/account/password", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		var input struct {
			Current string `json:"current_password"`
			New     string `json:"new_password"`
		}
		if !decodeCredentialBody(r, &input) {
			s.mu.Unlock()
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		account := s.users[actor]
		if !passwordMatches(account, input.Current) {
			s.mu.Unlock()
			sysValidationError(w, "current_password", "INVALID_VALUE")
			return
		}
		if code := passwordValidationCode(input.New); code != "" {
			s.mu.Unlock()
			sysValidationError(w, "new_password", code)
			return
		}
		hash, err := hashPassword(input.New)
		if err != nil {
			s.mu.Unlock()
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "password unavailable", true)
			return
		}
		account.Password, account.PasswordHash = "", hash
		s.users[actor] = account
		revokeOtherSessions(s, actor, sessionToken(r))
		s.recordLocked(actor, account.ID, "password.changed", nil)
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "changed"})
	})

	// SYS work-order 10.22-10.27: collisions leave identity and sessions intact.
	mux.HandleFunc("/api/v1/account/login-identifier", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		var input struct {
			Identifier string `json:"login_identifier"`
			Password   string `json:"current_password"`
		}
		if !decodeCredentialBody(r, &input) {
			s.mu.Unlock()
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		account := s.users[actor]
		if !passwordMatches(account, input.Password) {
			s.mu.Unlock()
			sysValidationError(w, "current_password", "INVALID_VALUE")
			return
		}
		identifier := strings.ToLower(input.Identifier)
		if !localIdentifier.MatchString(input.Identifier) {
			s.mu.Unlock()
			sysValidationError(w, "login_identifier", "INVALID_FORMAT")
			return
		}
		for email, other := range s.users {
			if email != actor && (other.LoginIdentifier == identifier || strings.EqualFold(other.Email, identifier)) {
				s.mu.Unlock()
				sysValidationError(w, "login_identifier", "DUPLICATE")
				return
			}
		}
		previousIdentifier := account.LoginIdentifier
		account.LoginIdentifier = identifier
		s.users[actor] = account
		revokeOtherSessions(s, actor, sessionToken(r))
		s.recordLocked(actor, account.ID, "login_identifier.changed", nil)
		event := &s.audit[len(s.audit)-1]
		event.Before = map[string]any{"login_identifier": previousIdentifier}
		event.After = map[string]any{"login_identifier": identifier}
		s.saveLocked()
		s.mu.Unlock()
		// SYS work-order 10.25: send no password or session secret in the notice.
		_ = s.notifySecurity(account, "LOGIN_IDENTIFIER_CHANGED", "")
		jsonResponse(w, http.StatusOK, map[string]string{"login_identifier": identifier})
	})
}

func decodeCredentialBody(r *http.Request, value any) bool {
	decoder := json.NewDecoder(io.LimitReader(r.Body, 1<<20))
	return decoder.Decode(value) == nil && decoder.Decode(new(any)) == io.EOF
}

func revokeOtherSessions(s *state, actor, retained string) {
	for token, owner := range s.sessions {
		if owner == actor && token != retained {
			delete(s.sessions, token)
			delete(s.sessionTimes, token)
		}
	}
}
