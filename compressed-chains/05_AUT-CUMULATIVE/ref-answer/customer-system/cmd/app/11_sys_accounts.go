package main

import (
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"net/mail"
	"regexp"
	"strings"
	"time"
	"unicode"
	"unicode/utf8"

	"golang.org/x/crypto/bcrypt"
)

var localIdentifier = regexp.MustCompile(`^[A-Za-z0-9._-]{3,64}$`)

func passwordDigest(password string) []byte {
	sum := sha256.Sum256([]byte(password))
	return []byte(hex.EncodeToString(sum[:]))
}

func hashPassword(password string) (string, error) {
	hash, err := bcrypt.GenerateFromPassword(passwordDigest(password), bcrypt.DefaultCost)
	return string(hash), err
}

func passwordMatches(account user, password string) bool {
	if account.PasswordHash != "" {
		return bcrypt.CompareHashAndPassword([]byte(account.PasswordHash), passwordDigest(password)) == nil
	}
	return account.Password != "" && subtle.ConstantTimeCompare([]byte(account.Password), []byte(password)) == 1
}

func passwordValidationCode(password string) string {
	n := utf8.RuneCountInString(password)
	if n < 12 {
		return "TOO_SHORT"
	}
	if n > 128 {
		return "TOO_LONG"
	}
	classes := 0
	var upper, lower, digit, symbol bool
	for _, r := range password {
		upper = upper || unicode.IsUpper(r)
		lower = lower || unicode.IsLower(r)
		digit = digit || unicode.IsDigit(r)
		symbol = symbol || unicode.IsPunct(r) || unicode.IsSymbol(r)
	}
	for _, present := range []bool{upper, lower, digit, symbol} {
		if present {
			classes++
		}
	}
	if classes < 3 {
		return "INVALID_VALUE"
	}
	return ""
}

func sysValidationError(w http.ResponseWriter, field, code string) {
	jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{
		"error": "VALIDATION_ERROR", "message": "invalid " + field, "retryable": false,
		"errors": []map[string]string{{"field": "/" + field, "code": code}},
	})
}

func readAccountField(body map[string]json.RawMessage, key string) (string, bool) {
	var value string
	if err := json.Unmarshal(body[key], &value); err != nil || strings.TrimSpace(value) == "" {
		return "", false
	}
	return value, true
}

func init() { registrations = append(registrations, registerSYSAccounts) }

func registerSYSAccounts(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/accounts", func(w http.ResponseWriter, r *http.Request) {
		// Work-order 6.2-6.9 and 10.1-10.4: validated public registration is non-enumerating.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		rawBody, readErr := io.ReadAll(r.Body)
		if readErr != nil {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		var body map[string]json.RawMessage
		decoder := json.NewDecoder(strings.NewReader(string(rawBody)))
		if decoder.Decode(&body) != nil || body == nil || decoder.Decode(new(any)) != io.EOF {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		if issues := dataRegistrationIssues(string(rawBody), body); len(issues) > 0 {
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid account", "retryable": false, "errors": issues})
			return
		}
		fields := map[string]string{}
		for _, key := range []string{"email", "login_identifier", "display_name", "password"} {
			value, ok := readAccountField(body, key)
			if !ok {
				code := "INVALID_FORMAT"
				if _, present := body[key]; !present {
					code = "REQUIRED"
				}
				sysValidationError(w, key, code)
				return
			}
			fields[key] = value
		}
		email := strings.ToLower(strings.TrimSpace(fields["email"]))
		parsed, err := mail.ParseAddress(email)
		if err != nil || parsed.Address != email || strings.ContainsAny(email, " \t\r\n") {
			sysValidationError(w, "email", "INVALID_FORMAT")
			return
		}
		identifier := strings.ToLower(fields["login_identifier"])
		if !localIdentifier.MatchString(fields["login_identifier"]) {
			sysValidationError(w, "login_identifier", "INVALID_FORMAT")
			return
		}
		if code := passwordValidationCode(fields["password"]); code != "" {
			sysValidationError(w, "password", code)
			return
		}
		s.mu.Lock()
		duplicate := false
		for _, account := range s.users {
			if strings.EqualFold(account.Email, email) || account.LoginIdentifier == identifier {
				duplicate = true
				break
			}
		}
		if duplicate {
			s.mu.Unlock()
			jsonResponse(w, http.StatusAccepted, map[string]string{"status": "accepted"})
			return
		}
		hash, err := hashPassword(fields["password"])
		if err != nil {
			s.mu.Unlock()
			http.Error(w, "registration unavailable", http.StatusInternalServerError)
			return
		}
		id := make([]byte, 16)
		if _, err := rand.Read(id); err != nil {
			s.mu.Unlock()
			http.Error(w, "registration unavailable", http.StatusInternalServerError)
			return
		}
		s.users[email] = user{ID: hex.EncodeToString(id), Email: email, PasswordHash: hash, LoginIdentifier: identifier, DisplayName: fields["display_name"], PreferredLanguage: "EN", ActorType: "constituent", ContactCategory: "RESIDENT", Active: true, CreatedAt: time.Now().UTC().Format(time.RFC3339)}
		s.recordLocked(email, s.users[email].ID, "account.registered", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		jsonResponse(w, http.StatusAccepted, map[string]string{"status": "accepted"})
	})
	mux.HandleFunc("/api/v1/preferences/language", func(w http.ResponseWriter, r *http.Request) {
		// Work-order 14.1-14.8: an invalid preference changes neither cookie nor account.
		if !requireMethod(w, r, http.MethodPatch) {
			return
		}
		var body struct {
			Language string `json:"language"`
		}
		if json.NewDecoder(r.Body).Decode(&body) != nil {
			sysValidationError(w, "language", "INVALID_VALUE")
			return
		}
		if body.Language == "" {
			sysValidationError(w, "language", "REQUIRED")
			return
		}
		if body.Language != "EN" && body.Language != "ES" && body.Language != "VI" {
			sysValidationError(w, "language", "INVALID_VALUE")
			return
		}
		s.mu.Lock()
		if actor := actorFrom(r, s); actor != "" {
			account := s.users[actor]
			account.PreferredLanguage = body.Language
			s.users[actor] = account
			s.saveLocked()
		}
		s.mu.Unlock()
		http.SetCookie(w, &http.Cookie{Name: "city311_language", Value: body.Language, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode})
		jsonResponse(w, http.StatusOK, map[string]string{"language": body.Language})
	})
}
