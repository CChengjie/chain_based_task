package main

import (
	"encoding/json"
	"io"
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerSYSCredentials) }

func registerSYSCredentials(s *state, mux *http.ServeMux) {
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
		s.recordLocked(actor, sysAccountAuditEntity(s, actor), "password.changed", sysRequestAuditMetadata(w, r, map[string]string{
			"before_values": sysAuditSnapshot(map[string]any{"password": "[REDACTED]"}),
			"after_values":  sysAuditSnapshot(map[string]any{"password": "[REDACTED]"}),
		}))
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
		s.recordLocked(actor, sysAccountAuditEntity(s, actor), "login_identifier.changed", sysRequestAuditMetadata(w, r, map[string]string{
			"before_values": sysAuditSnapshot(map[string]any{"login_identifier": previousIdentifier}),
			"after_values":  sysAuditSnapshot(map[string]any{"login_identifier": identifier}),
		}))
		s.mu.Unlock()
		// SYS work-order 10.25: send no password or session secret in the notice.
		_ = s.deliverMail(account.Email, "City311 login identifier changed", "Your City311 login identifier was changed.")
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

// Caller holds s.mu. Stable public account identity must not be replaced by
// email or a mutable login identifier in new account audit records.
func sysAccountAuditEntity(s *state, actor string) string {
	if account := s.users[actor]; account.ID != "" {
		return account.ID
	}
	return actor
}
