package app

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"net/mail"
	"regexp"
	"slices"
	"strings"
	"time"
	"unicode"

	"golang.org/x/crypto/bcrypt"
)

const sessionCookie = "city311_session"

var loginIdentifierPattern = regexp.MustCompile(`^[a-z0-9._-]{3,64}$`)

func (server *service) registerCityRoutes() {
	server.mux.HandleFunc("POST /api/v1/accounts", server.registerAccount)
	server.mux.HandleFunc("GET /api/v1/session", server.sessionRead)
	server.mux.HandleFunc("POST /api/v1/session", server.sessionCreate)
	server.mux.HandleFunc("DELETE /api/v1/session", server.sessionDelete)
	server.mux.HandleFunc("GET /api/v1/account/profile", server.profileRead)
	server.mux.HandleFunc("PATCH /api/v1/account/profile", server.profileUpdate)
	server.mux.HandleFunc("POST /api/v1/account/password", server.passwordChange)
	server.mux.HandleFunc("POST /api/v1/auth/password-reset/request", server.passwordResetRequest)
	server.mux.HandleFunc("POST /api/v1/auth/password-reset/confirm", server.passwordResetConfirm)
	server.mux.HandleFunc("POST /api/v1/account/login-identifier", server.identifierChange)
	server.mux.HandleFunc("GET /api/v1/auth/{provider}/start", server.federatedStart)
	server.mux.HandleFunc("GET /api/v1/auth/oidc/callback", server.oidcCallback)
	server.mux.HandleFunc("POST /api/v1/auth/saml/callback", server.samlCallback)
	server.mux.HandleFunc("POST /api/v1/auth/account-link/confirm", server.accountLinkConfirm)
	server.mux.HandleFunc("POST /api/v1/auth/account-link/decline", server.accountLinkDecline)
	server.mux.HandleFunc("GET /api/v1/admin/identity", server.identityRead)
	server.mux.HandleFunc("PATCH /api/v1/admin/identity", server.identityUpdate)
	server.mux.HandleFunc("GET /api/v1/admin/integrations", server.integrationsRead)
	server.mux.HandleFunc("GET /api/v1/admin/integrations/{integration_id}", server.integrationRead)
	server.mux.HandleFunc("POST /api/v1/admin/integrations/{integration_id}/rotate", server.integrationRotate)
	server.registerAdminRecordRoutes()
	server.mux.HandleFunc("GET /api/v1/staff/audit-events", server.auditRead)
	server.mux.HandleFunc("POST /api/v1/staff/audit-events/export", server.auditExport)
	server.mux.HandleFunc("POST /api/v1/staff/contact-email-export", server.contactExport)
	server.mux.HandleFunc("POST /api/v1/staff/mail/preview", server.mailPreview)
	server.mux.HandleFunc("POST /api/v1/staff/mail", server.mailSend)
	server.mux.HandleFunc("GET /api/v1/staff/mail/{delivery_id}", server.mailRead)
	server.mux.HandleFunc("POST /api/v1/portal/attachments", server.attachmentStage)
	server.mux.HandleFunc("GET /api/v1/attachments/{attachment_id}", server.attachmentRead)
}

func decodeJSON(request *http.Request, target any) error {
	decoder := json.NewDecoder(io.LimitReader(request.Body, 12<<20))
	decoder.DisallowUnknownFields()
	return decoder.Decode(target)
}

func writeAuthError(writer http.ResponseWriter, status int) {
	code := "UNAUTHENTICATED"
	if status == http.StatusForbidden {
		code = "FORBIDDEN"
	}
	writeJSON(writer, status, map[string]any{"error": code, "message": "The operation is not permitted.", "retryable": false})
}

func (server *service) accountForRequest(request *http.Request) (*Account, string) {
	cookie, err := request.Cookie(sessionCookie)
	if err != nil || cookie.Value == "" {
		return nil, ""
	}
	var account *Account
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		session, ok := state.Sessions[cookie.Value]
		if !ok {
			return nil
		}
		now := time.Now().UTC()
		created, last := parseTime(session.CreatedAt), parseTime(session.LastSeen)
		candidate := state.Accounts[session.AccountID]
		if candidate == nil || !candidate.Active || now.Sub(last) > 30*time.Minute || now.Sub(created) > 8*time.Hour {
			delete(state.Sessions, cookie.Value)
			return nil
		}
		session.LastSeen = now.Format(time.RFC3339)
		state.Sessions[cookie.Value] = session
		copy := *candidate
		copy.Roles = append([]string(nil), candidate.Roles...)
		copy.DepartmentCodes = append([]string(nil), candidate.DepartmentCodes...)
		copy.DistrictCodes = append([]string(nil), candidate.DistrictCodes...)
		account = &copy
		return nil
	})
	return account, cookie.Value
}

func hasRole(account *Account, roles ...string) bool {
	if account == nil {
		return false
	}
	for _, role := range roles {
		if slices.Contains(account.Roles, role) {
			return true
		}
	}
	return false
}

func (server *service) requireAccount(writer http.ResponseWriter, request *http.Request) (*Account, string, bool) {
	account, token := server.accountForRequest(request)
	if account == nil {
		writeAuthError(writer, http.StatusUnauthorized)
		return nil, "", false
	}
	return account, token, true
}

func (server *service) requireRole(writer http.ResponseWriter, request *http.Request, roles ...string) (*Account, bool) {
	account, _, ok := server.requireAccount(writer, request)
	if !ok {
		return nil, false
	}
	if !hasRole(account, roles...) {
		writeAuthError(writer, http.StatusForbidden)
		return nil, false
	}
	return account, true
}

func capabilities(account *Account) []string {
	if account == nil {
		return []string{"public.read", "account.register", "session.create"}
	}
	result := []string{"session.read", "session.delete", "account.profile.read", "account.profile.write", "account.password.write", "attachment.stage"}
	if account.ActorType == "constituent" {
		return result
	}
	if hasRole(account, "service_agent", "supervisor", "department_manager", "platform_administrator") {
		result = append(result, "audit.read", "mail.preview", "mail.send")
	}
	if hasRole(account, "department_manager", "platform_administrator") {
		result = append(result, "audit.export", "contact.export")
	}
	if hasRole(account, "platform_administrator") {
		result = append(result, "administration.identity", "administration.integration", "administration.content")
	}
	slices.Sort(result)
	return result
}

func projection(account *Account) map[string]any {
	if account == nil {
		return map[string]any{"actor_id": nil, "display_name": "Public visitor", "application_roles": []string{"public_visitor"}, "department_codes": []string{}, "district_codes": []string{}, "capabilities": capabilities(nil)}
	}
	return map[string]any{"actor_id": account.ID, "display_name": account.DisplayName, "application_roles": account.Roles, "department_codes": account.DepartmentCodes, "district_codes": account.DistrictCodes, "capabilities": capabilities(account)}
}

func validPassword(password string) string {
	length := len([]rune(password))
	if length < 12 {
		return "TOO_SHORT"
	}
	if length > 128 {
		return "TOO_LONG"
	}
	classes := 0
	upper, lower, digit, symbol := false, false, false, false
	for _, r := range password {
		switch {
		case unicode.IsUpper(r):
			upper = true
		case unicode.IsLower(r):
			lower = true
		case unicode.IsDigit(r):
			digit = true
		default:
			symbol = true
		}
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

func validEmail(value string) bool {
	address, err := mail.ParseAddress(value)
	return err == nil && strings.EqualFold(address.Address, value)
}

func (server *service) setSession(writer http.ResponseWriter, state *CityState, account *Account) string {
	token := randomToken("ses_")
	now := nowUTC()
	state.Sessions[token] = Session{AccountID: account.ID, CreatedAt: now, LastSeen: now}
	http.SetCookie(writer, &http.Cookie{Name: sessionCookie, Value: token, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: strings.HasPrefix(server.config.APPBaseURL, "https://")})
	return token
}

func (server *service) registerAccount(writer http.ResponseWriter, request *http.Request) {
	var body struct {
		Email           string `json:"email"`
		LoginIdentifier string `json:"login_identifier"`
		DisplayName     string `json:"display_name"`
		Password        string `json:"password"`
	}
	if decodeJSON(request, &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	email := strings.ToLower(body.Email)
	loginIdentifier := strings.ToLower(strings.TrimSpace(body.LoginIdentifier))
	displayName := body.DisplayName
	password := body.Password
	errors := []fieldError{}
	if !validEmail(email) {
		errors = append(errors, fieldError{Field: "/email", Code: "INVALID_VALUE"})
	}
	if !loginIdentifierPattern.MatchString(loginIdentifier) {
		errors = append(errors, fieldError{Field: "/login_identifier", Code: "INVALID_VALUE"})
	}
	if strings.TrimSpace(displayName) == "" {
		errors = append(errors, fieldError{Field: "/display_name", Code: "REQUIRED"})
	}
	if code := validPassword(password); code != "" {
		errors = append(errors, fieldError{Field: "/password", Code: code})
	}
	if len(errors) > 0 {
		writeValidationError(writer, errors...)
		return
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		if state.accountByEmail(email) != nil || state.accountByLoginIdentifier(loginIdentifier) != nil {
			return nil
		}
		hash, err := bcrypt.GenerateFromPassword(passwordMaterial(password), bcrypt.DefaultCost)
		if err != nil {
			return err
		}
		account := &Account{ID: randomToken("acct_"), ActorType: "constituent", LoginIdentifier: loginIdentifier, Email: email, DisplayName: displayName, PreferredLanguage: "EN", Active: true, CreatedAt: nowUTC(), PasswordHash: string(hash), Roles: []string{"constituent"}, ContactCategory: "RESIDENT"}
		state.LoginIndex[account.LoginIdentifier] = account.ID
		state.Accounts[account.ID], state.EmailIndex[account.Email] = account, account.ID
		state.addAudit(nil, "account", account.ID, "account.created", requestIDFrom(request), map[string]any{}, map[string]any{"display_name": account.DisplayName}, nil)
		return nil
	})
	writeJSON(writer, http.StatusAccepted, map[string]any{"status": "accepted"})
}

func (server *service) sessionRead(writer http.ResponseWriter, request *http.Request) {
	account, _ := server.accountForRequest(request)
	writeJSON(writer, http.StatusOK, projection(account))
}

func (server *service) sessionCreate(writer http.ResponseWriter, request *http.Request) {
	var input struct {
		LoginIdentifier string `json:"login_identifier"`
		Password        string `json:"password"`
	}
	if decodeJSON(request, &input) != nil {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	var account *Account
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		candidate := state.accountByLoginIdentifier(input.LoginIdentifier)
		if candidate == nil || !candidate.Active || bcrypt.CompareHashAndPassword([]byte(candidate.PasswordHash), passwordMaterial(input.Password)) != nil {
			return nil
		}
		server.setSession(writer, state, candidate)
		copy := *candidate
		account = &copy
		return nil
	})
	if account == nil {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	writeJSON(writer, http.StatusOK, projection(account))
}

func (server *service) sessionDelete(writer http.ResponseWriter, request *http.Request) {
	_, token, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error { delete(state.Sessions, token); return nil })
	http.SetCookie(writer, &http.Cookie{Name: sessionCookie, Value: "", Path: "/", MaxAge: -1, HttpOnly: true, SameSite: http.SameSiteLaxMode})
	writeJSON(writer, http.StatusOK, map[string]string{"status": "signed_out"})
}

func (server *service) profileRead(writer http.ResponseWriter, request *http.Request) {
	account, _, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	result := map[string]any{"display_name": account.DisplayName, "login_identifier": account.LoginIdentifier, "verified_email": account.Email, "preferred_language": account.PreferredLanguage, "actor_type": account.ActorType}
	if account.ActorType == "constituent" {
		result["contact_category"], result["email_opt_out"] = account.ContactCategory, account.EmailOptOut
	}
	writeJSON(writer, http.StatusOK, result)
}

func (server *service) profileUpdate(writer http.ResponseWriter, request *http.Request) {
	account, _, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	var input map[string]json.RawMessage
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	for field := range input {
		if !slices.Contains([]string{"display_name", "preferred_language", "contact_category", "email_opt_out", "login_identifier"}, field) {
			writeValidationError(writer, fieldError{Field: "/" + field, Code: "INVALID_VALUE"})
			return
		}
	}
	if _, forbidden := input["login_identifier"]; forbidden {
		writeValidationError(writer, fieldError{Field: "/login_identifier", Code: "READ_ONLY"})
		return
	}
	errors := []fieldError{}
	var displayName, preferredLanguage, contactCategory *string
	var emailOptOut *bool
	if raw, present := input["display_name"]; present {
		var value string
		if json.Unmarshal(raw, &value) != nil || strings.TrimSpace(value) == "" {
			errors = append(errors, fieldError{Field: "/display_name", Code: "INVALID_VALUE"})
		} else {
			displayName = &value
		}
	}
	if raw, present := input["preferred_language"]; present {
		var value string
		if json.Unmarshal(raw, &value) != nil || !supportedLanguage(value) {
			errors = append(errors, fieldError{Field: "/preferred_language", Code: "INVALID_VALUE"})
		} else {
			preferredLanguage = &value
		}
	}
	if raw, present := input["contact_category"]; present {
		var value string
		if json.Unmarshal(raw, &value) != nil || !slices.Contains([]string{"RESIDENT", "BUSINESS", "BUSINESS_OWNER", "VETERAN", "NEIGHBORHOOD_ASSOCIATION", "GOVERNMENT", "OTHER"}, value) {
			errors = append(errors, fieldError{Field: "/contact_category", Code: "INVALID_VALUE"})
		} else if account.ActorType != "constituent" {
			errors = append(errors, fieldError{Field: "/contact_category", Code: "READ_ONLY"})
		} else {
			contactCategory = &value
		}
	}
	if raw, present := input["email_opt_out"]; present {
		var value bool
		if json.Unmarshal(raw, &value) != nil {
			errors = append(errors, fieldError{Field: "/email_opt_out", Code: "INVALID_VALUE"})
		} else if account.ActorType != "constituent" {
			errors = append(errors, fieldError{Field: "/email_opt_out", Code: "READ_ONLY"})
		} else {
			emailOptOut = &value
		}
	}
	if len(errors) > 0 {
		writeValidationError(writer, errors...)
		return
	}
	var updated *Account
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		current := state.Accounts[account.ID]
		before := map[string]any{"display_name": current.DisplayName, "preferred_language": current.PreferredLanguage, "contact_category": current.ContactCategory, "email_opt_out": current.EmailOptOut}
		if displayName != nil {
			current.DisplayName = *displayName
		}
		if preferredLanguage != nil {
			current.PreferredLanguage = *preferredLanguage
		}
		if current.ActorType == "constituent" {
			if contactCategory != nil {
				current.ContactCategory = *contactCategory
			}
			if emailOptOut != nil {
				current.EmailOptOut = *emailOptOut
			}
		}
		after := map[string]any{"display_name": current.DisplayName, "preferred_language": current.PreferredLanguage, "contact_category": current.ContactCategory, "email_opt_out": current.EmailOptOut}
		state.addAudit(account, "account", current.ID, "account.profile.updated", requestIDFrom(request), before, after, nil)
		copy := *current
		updated = &copy
		return nil
	})
	writeJSON(writer, http.StatusOK, map[string]any{"display_name": updated.DisplayName, "login_identifier": updated.LoginIdentifier, "verified_email": updated.Email, "preferred_language": updated.PreferredLanguage, "actor_type": updated.ActorType, "contact_category": updated.ContactCategory, "email_opt_out": updated.EmailOptOut})
}

func revokeOtherSessions(state *CityState, accountID, keep string) {
	for token, session := range state.Sessions {
		if session.AccountID == accountID && token != keep {
			delete(state.Sessions, token)
		}
	}
}

func (server *service) passwordChange(writer http.ResponseWriter, request *http.Request) {
	account, token, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	var input struct {
		Current string `json:"current_password"`
		New     string `json:"new_password"`
	}
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if code := validPassword(input.New); code != "" {
		writeValidationError(writer, fieldError{Field: "/new_password", Code: code})
		return
	}
	changed := false
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		current := state.Accounts[account.ID]
		if bcrypt.CompareHashAndPassword([]byte(current.PasswordHash), passwordMaterial(input.Current)) != nil {
			return nil
		}
		hash, _ := bcrypt.GenerateFromPassword(passwordMaterial(input.New), bcrypt.DefaultCost)
		current.PasswordHash = string(hash)
		revokeOtherSessions(state, current.ID, token)
		state.addAudit(account, "account", current.ID, "account.password.changed", requestIDFrom(request), map[string]any{}, map[string]any{}, nil)
		changed = true
		return nil
	})
	if !changed {
		writeAuthError(writer, http.StatusForbidden)
		return
	}
	writeJSON(writer, http.StatusOK, map[string]string{"status": "changed"})
}

func (server *service) passwordResetRequest(writer http.ResponseWriter, request *http.Request) {
	var input struct {
		Email string `json:"email"`
	}
	_ = decodeJSON(request, &input)
	var token string
	var account *Account
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		current := state.accountByEmail(input.Email)
		if current == nil || !current.Active {
			return nil
		}
		for key, old := range state.ResetTokens {
			if old.AccountID == current.ID {
				delete(state.ResetTokens, key)
			}
		}
		token = randomToken("rst_")
		state.ResetTokens[token] = ExpiringToken{AccountID: current.ID, ExpiresAt: time.Now().UTC().Add(15 * time.Minute).Format(time.RFC3339)}
		copy := *current
		account = &copy
		return nil
	})
	if account != nil {
		go server.sendSecurityMail(account, "account.password_reset.request", server.config.APPBaseURL+"/reset?token="+token, requestIDFrom(request))
	}
	writeJSON(writer, http.StatusAccepted, map[string]string{"status": "accepted"})
}

func (server *service) passwordResetConfirm(writer http.ResponseWriter, request *http.Request) {
	var input struct {
		Token string `json:"token"`
		New   string `json:"new_password"`
	}
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if code := validPassword(input.New); code != "" {
		writeValidationError(writer, fieldError{Field: "/new_password", Code: code})
		return
	}
	status := "INVALID_RESET_TOKEN"
	var account *Account
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		item, ok := state.ResetTokens[input.Token]
		if !ok {
			return nil
		}
		if time.Now().UTC().After(parseTime(item.ExpiresAt)) {
			status = "EXPIRED_RESET_TOKEN"
			return nil
		}
		current := state.Accounts[item.AccountID]
		hash, _ := bcrypt.GenerateFromPassword(passwordMaterial(input.New), bcrypt.DefaultCost)
		current.PasswordHash = string(hash)
		delete(state.ResetTokens, input.Token)
		revokeOtherSessions(state, current.ID, "")
		state.addAudit(current, "account", current.ID, "account.password.reset", requestIDFrom(request), map[string]any{}, map[string]any{}, nil)
		copy := *current
		account = &copy
		status = ""
		return nil
	})
	if status != "" {
		writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{"error": status, "message": "The reset token is not valid.", "retryable": false})
		return
	}
	go server.sendSecurityMail(account, "account.password_reset.completed", "", requestIDFrom(request))
	writeJSON(writer, http.StatusOK, map[string]string{"status": "changed"})
}

func (server *service) identifierChange(writer http.ResponseWriter, request *http.Request) {
	account, token, ok := server.requireAccount(writer, request)
	if !ok {
		return
	}
	var input struct {
		LoginIdentifier string `json:"login_identifier"`
		CurrentPassword string `json:"current_password"`
	}
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	input.LoginIdentifier = strings.ToLower(strings.TrimSpace(input.LoginIdentifier))
	if !loginIdentifierPattern.MatchString(input.LoginIdentifier) {
		writeValidationError(writer, fieldError{Field: "/login_identifier", Code: "INVALID_VALUE"})
		return
	}
	outcome := "forbidden"
	oldIdentifier := account.LoginIdentifier
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		current := state.Accounts[account.ID]
		if bcrypt.CompareHashAndPassword([]byte(current.PasswordHash), passwordMaterial(input.CurrentPassword)) != nil {
			return nil
		}
		if existing := state.Accounts[state.LoginIndex[input.LoginIdentifier]]; existing != nil && existing.ID != current.ID {
			outcome = "duplicate"
			return nil
		}
		if strings.EqualFold(current.LoginIdentifier, input.LoginIdentifier) {
			outcome = "unchanged"
			return nil
		}
		delete(state.LoginIndex, strings.ToLower(current.LoginIdentifier))
		current.LoginIdentifier = input.LoginIdentifier
		state.LoginIndex[current.LoginIdentifier] = current.ID
		revokeOtherSessions(state, current.ID, token)
		state.addAudit(account, "account", current.ID, "account.login_identifier.changed", requestIDFrom(request), map[string]any{"login_identifier": oldIdentifier}, map[string]any{"login_identifier": current.LoginIdentifier}, nil)
		outcome = "ok"
		return nil
	})
	if outcome == "duplicate" {
		writeValidationError(writer, fieldError{Field: "/login_identifier", Code: "DUPLICATE"})
		return
	}
	if outcome != "ok" {
		if outcome == "unchanged" {
			writeJSON(writer, http.StatusOK, map[string]string{"login_identifier": input.LoginIdentifier})
			return
		}
		writeAuthError(writer, http.StatusForbidden)
		return
	}
	go server.sendSecurityMail(account, "account.login_identifier.changed", "", requestIDFrom(request))
	writeJSON(writer, http.StatusOK, map[string]string{"login_identifier": input.LoginIdentifier})
}

func hashRequest(value any) string {
	payload, _ := json.Marshal(value)
	sum := sha256.Sum256(payload)
	return hex.EncodeToString(sum[:])
}
