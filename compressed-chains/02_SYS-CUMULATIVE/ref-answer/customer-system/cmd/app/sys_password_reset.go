package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

func registerSYSPasswordReset(s *state, mux *http.ServeMux) {
	// SYS work-order 10.10-10.16: both public paths share non-enumerating,
	// single-use token issuance; only the digest enters durable state.
	request := func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var input struct {
			Email string `json:"email"`
		}
		_ = json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&input)
		response := map[string]string{"status": "sent"}
		email := strings.ToLower(strings.TrimSpace(input.Email))
		s.mu.Lock()
		account, exists := s.users[email]
		if !exists || !account.Active {
			s.mu.Unlock()
			jsonResponse(w, http.StatusAccepted, response)
			return
		}
		token, err := newSessionToken()
		if err != nil {
			s.mu.Unlock()
			jsonResponse(w, http.StatusAccepted, response)
			return
		}
		for digest, previous := range s.resetTokens {
			if previous.Email == account.Email {
				delete(s.resetTokens, digest)
			}
		}
		digest := resetTokenDigest(token)
		s.resetTokens[digest] = resetToken{Email: account.Email, ExpiresAt: time.Now().Add(15 * time.Minute)}
		s.saveLocked()
		s.mu.Unlock()
		link := strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/reset-password?token=" + url.QueryEscape(token)
		_ = s.notifySecurity(account, "PASSWORD_RESET", link)
		jsonResponse(w, http.StatusAccepted, response)
	}
	for _, path := range []string{"/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request"} {
		mux.HandleFunc(path, request)
	}
	// SYS work-order 10.17-10.21: expiry, one-time use and all-session
	// revocation are checked against the server's current state.
	confirm := func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var input struct {
			Token       string `json:"token"`
			NewPassword string `json:"new_password"`
		}
		if json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&input) != nil {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		if code := passwordValidationCode(input.NewPassword); code != "" {
			sysValidationError(w, "new_password", code)
			return
		}
		s.mu.Lock()
		digest := resetTokenDigest(input.Token)
		reset, exists := s.resetTokens[digest]
		if !exists || reset.Used || !s.users[reset.Email].Active {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_RESET_TOKEN"})
			return
		}
		if !time.Now().Before(reset.ExpiresAt) {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "EXPIRED_RESET_TOKEN"})
			return
		}
		account := s.users[reset.Email]
		hash, err := hashPassword(input.NewPassword)
		if err != nil {
			s.mu.Unlock()
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "password unavailable", true)
			return
		}
		account.Password, account.PasswordHash = "", hash
		s.users[account.Email] = account
		reset.Used = true
		s.resetTokens[digest] = reset
		for token, owner := range s.sessions {
			if owner == account.Email {
				delete(s.sessions, token)
				delete(s.sessionTimes, token)
			}
		}
		s.recordLocked(account.Email, account.ID, "password.reset", nil)
		s.mu.Unlock()
		_ = s.notifySecurity(account, "PASSWORD_RESET_COMPLETE", "")
		jsonResponse(w, http.StatusOK, map[string]string{"status": "reset"})
	}
	for _, path := range []string{"/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm"} {
		mux.HandleFunc(path, confirm)
	}
}

func resetTokenDigest(token string) string {
	sum := sha256.Sum256([]byte(token))
	return hex.EncodeToString(sum[:])
}
