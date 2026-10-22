package main

import (
	"net/http"
	"net/mail"
	"regexp"
	"strings"
	"time"
	"unicode"
	"unicode/utf8"
)

var loginPattern = regexp.MustCompile("^[a-zA-Z0-9._-]{3,64}$")
var sysVocabs = map[string][]string{
	"actor_role":        {"service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer"},
	"application_role":  {"public_visitor", "constituent", "service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer", "integration_client"},
	"department_code":   {"PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES"},
	"district_code":     {"NORTH", "CENTRAL", "SOUTH"},
	"contact_category":  {"RESIDENT", "BUSINESS", "BUSINESS_OWNER", "VETERAN", "NEIGHBORHOOD_ASSOCIATION", "GOVERNMENT", "OTHER"},
	"audit_actor_type":  {"constituent", "staff", "integration_client", "system"},
	"integration_kind":  {"CIVICWORKS", "MAPPING", "WORKFLOW_OAUTH", "MAIL", "IDENTITY"},
	"identity_provider": {"oidc", "saml"},
}

func contains(a []string, v string) bool {
	for _, s := range a {
		if s == v {
			return true
		}
	}
	return false
}
func validEmail(v string) bool {
	a, e := mail.ParseAddress(v)
	return e == nil && a.Address == v && !strings.ContainsAny(v, "\r\n")
}
func passwordCode(p string) string {
	n := utf8.RuneCountInString(p)
	if n < 12 {
		return "TOO_SHORT"
	}
	if n > 128 {
		return "TOO_LONG"
	}
	flags := map[int]bool{}
	for _, c := range p {
		switch {
		case unicode.IsUpper(c):
			flags[1] = true
		case unicode.IsLower(c):
			flags[2] = true
		case unicode.IsDigit(c):
			flags[3] = true
		default:
			flags[4] = true
		}
	}
	if len(flags) < 3 {
		return "INVALID_VALUE"
	}
	return ""
}
func init() { registrations = append(registrations, registerSYS) }
func registerSYS(s *state, m *http.ServeMux) {
	for _, path := range []string{
		"/api/v1/session", "/api/v1/accounts", "/api/v1/account/{operation}",
		"/api/v1/auth/oidc/start", "/api/v1/auth/saml/start", "/api/v1/auth/oidc/callback", "/api/v1/auth/saml/callback",
		"/api/v1/auth/password-reset/{operation}", "/api/v1/auth/account-link/{operation}",
		"/api/v1/admin/branding", "/api/v1/admin/branding/{operation}",
		"/api/v1/admin/content", "/api/v1/admin/content/{key}", "/api/v1/admin/content/{key}/{operation}",
		"/api/v1/admin/help/{key}", "/api/v1/admin/help/{key}/{operation}",
		"/api/v1/admin/identity", "/api/v1/admin/integrations", "/api/v1/admin/integrations/{id}", "/api/v1/admin/integrations/{id}/rotate",
		"/api/v1/admin/accounts", "/api/v1/admin/accounts/{id}",
		"/api/v1/public/branding", "/api/v1/public/content/{key}", "/api/v1/public/help/{key}",
		"/api/v1/staff/audit-events", "/api/v1/staff/audit-events/{id}", "/api/v1/staff/audit-events/export",
		"/api/v1/staff/contact-email-export", "/api/v1/staff/mail", "/api/v1/staff/mail/{id}",
		"/api/v1/portal/attachments", "/api/v1/attachments/{id}",
	} {
		m.HandleFunc(path, s.sysHandler)
	}
}
func (s *state) dispatch(d *Data, w http.ResponseWriter, r *http.Request) {
	a, sessionKey := d.actor(r)
	p := r.URL.Path
	if p == "/api/v1/session" {
		switch r.Method {
		case "GET":
			jsonResponse(w, 200, projection(a))
		case "POST":
			b := readBody(w, r)
			if b == nil {
				return
			}
			user := d.findLogin(str(b, "login_identifier"))
			if user == nil || !user.Active || !passwordOK(user.Password, str(b, "password")) {
				apiError(w, 401, "UNAUTHENTICATED", "invalid credentials", false)
				return
			}
			s.session(d, w, user)
		case "DELETE":
			if !permit(w, a) {
				return
			}
			delete(d.Sessions, sessionKey)
			http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: "", Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, MaxAge: -1})
			jsonResponse(w, 200, object{"signed_out": true})
		default:
			apiError(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		}
		return
	}
	if p == "/api/v1/accounts" {
		if !requireMethod(w, r, "POST") {
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		for _, f := range []string{"email", "login_identifier", "display_name", "password"} {
			if str(b, f) == "" {
				validation(w, f, "REQUIRED")
				return
			}
		}
		if !validEmail(str(b, "email")) {
			validation(w, "email", "INVALID_VALUE")
			return
		}
		if !loginPattern.MatchString(str(b, "login_identifier")) {
			validation(w, "login_identifier", "INVALID_VALUE")
			return
		}
		if strings.TrimSpace(str(b, "display_name")) == "" {
			validation(w, "display_name", "INVALID_VALUE")
			return
		}
		if code := passwordCode(str(b, "password")); code != "" {
			validation(w, "password", code)
			return
		}
		if d.findLogin(str(b, "email")) == nil && d.findLogin(str(b, "login_identifier")) == nil {
			u := &Account{ID: randomID(), Type: "constituent", Login: strings.ToLower(str(b, "login_identifier")), Email: strings.ToLower(str(b, "email")), Name: str(b, "display_name"), Language: "EN", Roles: []string{"constituent"}, Departments: []string{}, Districts: []string{}, Category: "RESIDENT", Active: true, Created: time.Now().UTC(), Password: passwordHash(str(b, "password"))}
			d.Accounts[u.ID] = u
			d.event(r, u, "ACCOUNT", u.ID, "ACCOUNT_CREATED", nil, object{"actor_type": "constituent"}, nil, nil)
		}
		jsonResponse(w, 202, object{"accepted": true})
		return
	}
	if strings.HasPrefix(p, "/api/v1/auth/") {
		s.auth(d, w, r)
		return
	}
	if p == "/api/v1/preferences/language" {
		if !requireMethod(w, r, "PATCH") {
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		l := str(b, "language")
		if l == "" {
			validation(w, "language", "REQUIRED")
			return
		}
		if !supported(l) {
			validation(w, "language", "INVALID_VALUE")
			return
		}
		if a != nil {
			a.Language = l
		}
		http.SetCookie(w, &http.Cookie{Name: "city311_language", Value: l, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode})
		jsonResponse(w, 200, object{"language": l})
		return
	}
	if p == "/api/v1/public/vocabularies" {
		if !requireMethod(w, r, "GET") {
			return
		}
		l := d.language(r, a)
		v := vocabularies(l)
		for k, values := range sysVocabs {
			items := []object{}
			for _, value := range values {
				o := object{"value": value}
				if k == "district_code" {
					o["display_name"] = strings.Title(strings.ToLower(value)) + " District"
				}
				items = append(items, o)
			}
			v[k] = items
		}
		jsonResponse(w, 200, object{"language": l, "vocabularies": v})
		return
	}
	if strings.HasPrefix(p, "/api/v1/account/") {
		s.account(d, w, r, a, sessionKey)
		return
	}
	if strings.HasPrefix(p, "/api/v1/public/") {
		s.publicRecord(d, w, r, a)
		return
	}
	if strings.HasPrefix(p, "/api/v1/admin/") {
		if !permit(w, a, "platform_administrator") {
			return
		}
		if strings.HasPrefix(p, "/api/v1/admin/accounts") {
			s.adminAccounts(d, w, r, a)
			return
		}
		if strings.Contains(p, "/identity") || strings.Contains(p, "/integrations") {
			s.adminConnections(d, w, r, a)
			return
		}
		s.adminRecord(d, w, r, a)
		return
	}
	if strings.HasPrefix(p, "/api/v1/staff/") {
		if !permit(w, a, "service_agent", "supervisor", "department_manager", "platform_administrator") {
			return
		}
		if strings.Contains(p, "/mail") {
			s.mailAPI(d, w, r, a)
			return
		}
		s.auditAPI(d, w, r, a)
		return
	}
	if strings.Contains(p, "/attachments") {
		s.attachments(d, w, r, a)
		return
	}
	apiError(w, 404, "NOT_FOUND", "route not found", false)
}
func (s *state) account(d *Data, w http.ResponseWriter, r *http.Request, a *Account, key string) {
	if !permit(w, a) {
		return
	}
	op := r.PathValue("operation")
	if op == "profile" {
		if r.Method == "GET" {
			jsonResponse(w, 200, profile(a))
			return
		}
		if !requireMethod(w, r, "PATCH") {
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		for field := range b {
			switch field {
			case "display_name":
				if strings.TrimSpace(str(b, field)) == "" {
					validation(w, field, "INVALID_VALUE")
					return
				}
			case "preferred_language":
				if !supported(str(b, field)) {
					validation(w, field, "INVALID_VALUE")
					return
				}
			case "contact_category":
				if a.Type != "constituent" || !contains(sysVocabs["contact_category"], str(b, field)) {
					validation(w, field, "INVALID_VALUE")
					return
				}
			case "email_opt_out":
				if _, ok := b[field].(bool); !ok || a.Type != "constituent" {
					validation(w, field, "INVALID_VALUE")
					return
				}
			default:
				validation(w, field, "INVALID_VALUE")
				return
			}
		}
		if v, ok := b["display_name"]; ok {
			a.Name = v.(string)
		}
		if v, ok := b["preferred_language"]; ok {
			a.Language = v.(string)
		}
		if v, ok := b["contact_category"]; ok {
			a.Category = v.(string)
		}
		if v, ok := b["email_opt_out"]; ok {
			a.OptOut = v.(bool)
		}
		jsonResponse(w, 200, profile(a))
		return
	}
	if op != "password" && op != "login-identifier" {
		apiError(w, 404, "NOT_FOUND", "operation not found", false)
		return
	}
	if !requireMethod(w, r, "POST") {
		return
	}
	b := readBody(w, r)
	if b == nil {
		return
	}
	if !passwordOK(a.Password, str(b, "current_password")) {
		apiError(w, 401, "UNAUTHENTICATED", "invalid credentials", false)
		return
	}
	if op == "password" {
		p := str(b, "new_password")
		if code := passwordCode(p); code != "" {
			validation(w, "new_password", code)
			return
		}
		a.Password = passwordHash(p)
		d.revoke(a.ID, key)
		d.event(r, a, "ACCOUNT", a.ID, "PASSWORD_CHANGED", nil, nil, a.Departments, a.Districts)
	} else {
		v := strings.ToLower(str(b, "login_identifier"))
		if !loginPattern.MatchString(v) {
			validation(w, "login_identifier", "INVALID_VALUE")
			return
		}
		if other := d.findLogin(v); other != nil && other.ID != a.ID {
			validation(w, "login_identifier", "DUPLICATE")
			return
		}
		old := a.Login
		a.Login = v
		d.revoke(a.ID, key)
		d.event(r, a, "ACCOUNT", a.ID, "LOGIN_IDENTIFIER_CHANGED", object{"login_identifier": old}, object{"login_identifier": v}, a.Departments, a.Districts)
		s.securityMail(d, r, a, "account.login_identifier.changed", "")
	}
	jsonResponse(w, 200, object{"updated": true})
}
func (s *state) adminAccounts(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	id := r.PathValue("id")
	if id == "" {
		if !requireMethod(w, r, "GET") {
			return
		}
		items := []object{}
		for _, u := range d.Accounts {
			o := profile(u)
			o["roles"] = u.Roles
			o["department_codes"] = u.Departments
			o["district_codes"] = u.Districts
			o["active"] = u.Active
			items = append(items, o)
		}
		jsonResponse(w, 200, object{"items": items})
		return
	}
	u := d.Accounts[id]
	if u == nil {
		apiError(w, 404, "NOT_FOUND", "account not found", false)
		return
	}
	if r.Method == "GET" {
		o := profile(u)
		o["roles"] = u.Roles
		o["department_codes"] = u.Departments
		o["district_codes"] = u.Districts
		o["active"] = u.Active
		jsonResponse(w, 200, o)
		return
	}
	if !requireMethod(w, r, "PATCH") {
		return
	}
	b := readBody(w, r)
	if b == nil {
		return
	}
	before := object{}
	after := object{}
	for k, v := range b {
		switch k {
		case "active":
			if _, ok := v.(bool); !ok {
				validation(w, k, "INVALID_VALUE")
				return
			}
			before[k] = u.Active
			after[k] = v
		case "roles", "department_codes", "district_codes":
			values := list(v)
			vocab := "actor_role"
			old := u.Roles
			if k == "department_codes" {
				vocab = "department_code"
				old = u.Departments
			}
			if k == "district_codes" {
				vocab = "district_code"
				old = u.Districts
			}
			if u.Type == "constituent" {
				if k != "roles" || len(values) != 1 || values[0] != "constituent" {
					validation(w, k, "INVALID_VALUE")
					return
				}
			} else {
				if len(values) == 0 && k != "district_codes" {
					validation(w, k, "REQUIRED")
					return
				}
				for _, x := range values {
					if !contains(sysVocabs[vocab], x) {
						validation(w, k, "INVALID_VALUE")
						return
					}
				}
			}
			before[k] = old
			after[k] = values
		default:
			validation(w, k, "INVALID_VALUE")
			return
		}
	}
	for k, v := range after {
		switch k {
		case "active":
			u.Active = v.(bool)
		case "roles":
			u.Roles = v.([]string)
		case "department_codes":
			u.Departments = v.([]string)
		case "district_codes":
			u.Districts = v.([]string)
		}
	}
	d.event(r, a, "ACCOUNT", u.ID, "ACCOUNT_AUTHORITY_CHANGED", before, after, u.Departments, u.Districts)
	jsonResponse(w, 200, object{"actor_id": u.ID, "active": u.Active, "roles": u.Roles, "department_codes": u.Departments, "district_codes": u.Districts})
}
