package main

import (
	_ "embed"
	"encoding/json"
	"net/http"
	"os"
	"sort"
	"strings"
	"time"
)

//go:embed city-directory.json
var directoryBytes []byte

type directoryAccount struct {
	Email       string   `json:"email"`
	Identifier  string   `json:"login_identifier"`
	Name        string   `json:"display_name"`
	Language    string   `json:"preferred_language"`
	Roles       []string `json:"roles"`
	Departments []string `json:"department_codes"`
	Districts   []string `json:"district_codes"`
	Category    string   `json:"contact_category"`
	OptOut      bool     `json:"email_opt_out"`
}

func seedDirectoryLocked(s *state) error {
	var directory struct {
		Staff, Constituents    []directoryAccount
		Departments, Districts []map[string]string
		Branding               map[string]string
	}
	if err := json.Unmarshal(directoryBytes, &directory); err != nil {
		return err
	}
	for _, group := range []struct {
		kind     string
		accounts []directoryAccount
	}{{"staff", directory.Staff}, {"constituent", directory.Constituents}} {
		for _, item := range group.accounts {
			if _, exists := s.users[item.Email]; exists {
				continue
			}
			hash, err := hashPassword(os.Getenv("SEED_STAFF_PASSWORD"))
			if err != nil {
				return err
			}
			id, err := newSessionToken()
			if err != nil {
				return err
			}
			roles := item.Roles
			if group.kind == "constituent" {
				roles = []string{"constituent"}
			}
			s.users[item.Email] = user{ID: id, Email: item.Email, PasswordHash: hash, LoginIdentifier: item.Identifier, DisplayName: item.Name, PreferredLanguage: item.Language, ActorType: group.kind, Active: true, CreatedAt: time.Now().UTC().Format(time.RFC3339Nano), Roles: roles, Departments: item.Departments, Districts: item.Districts, ContactCategory: item.Category, EmailOptOut: item.OptOut}
			eventID, err := newSessionToken()
			if err != nil {
				return err
			}
			s.audit = append(s.audit, auditEvent{ID: eventID, Object: id, Action: "account.created", Time: time.Now().UTC().Format(time.RFC3339Nano), EntityType: "account", ActorType: "system", Source: "SYSTEM", Before: map[string]any{}, After: map[string]any{"actor_type": group.kind, "login_identifier": item.Identifier, "display_name": item.Name, "roles": roles}, Departments: item.Departments, Districts: item.Districts})
		}
	}
	for name, value := range map[string]any{"directory/departments": directory.Departments, "directory/districts": directory.Districts} {
		if _, ok := s.values[name]; !ok {
			b, _ := json.Marshal(value)
			s.values[name] = string(b)
		}
	}
	for email, account := range s.users {
		if account.Password != "" {
			hash, err := hashPassword(account.Password)
			if err != nil {
				return err
			}
			account.PasswordHash = hash
			account.Password = ""
		}
		if account.ID == "" {
			account.ID, _ = newSessionToken()
		}
		if account.CreatedAt == "" {
			account.CreatedAt = time.Now().UTC().Format(time.RFC3339Nano)
		}
		s.users[email] = account
	}
	return nil
}
func (s *state) hasRole(actor string, roles ...string) bool {
	account, ok := s.users[actor]
	if !ok || !account.Active {
		return false
	}
	for _, have := range account.Roles {
		for _, need := range roles {
			if have == need {
				return true
			}
		}
	}
	return false
}
func requireRoleLocked(w http.ResponseWriter, r *http.Request, s *state, roles ...string) (string, bool) {
	actor := dataSessionActorLocked(s, r)
	if actor == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	if !s.hasRole(actor, roles...) {
		forbidden(w)
		return "", false
	}
	actorFrom(r, s)
	return actor, true
}
func (s *state) selectedLanguageLocked(r *http.Request) string {
	supported := func(v string) bool { return v == "EN" || v == "ES" || v == "VI" }
	if v := r.URL.Query().Get("language"); supported(v) {
		return v
	}
	if c, e := r.Cookie("city311_language"); e == nil && supported(c.Value) {
		return c.Value
	}
	if actor := actorFrom(r, s); actor != "" {
		if v := s.users[actor].PreferredLanguage; supported(v) {
			return v
		}
	}
	return "EN"
}
func intersect(a, b []string) bool {
	for _, x := range a {
		for _, y := range b {
			if x == y {
				return true
			}
		}
	}
	return false
}
func (s *state) inScope(actor string, departments, districts []string) bool {
	if s.hasRole(actor, "platform_administrator") {
		return true
	}
	u := s.users[actor]
	if !intersect(u.Departments, departments) {
		return false
	}
	if s.hasRole(actor, "department_manager") {
		return true
	}
	return len(u.Districts) == 0 || len(districts) == 0 || intersect(u.Districts, districts)
}
func (s *state) capabilities(actor string) []string {
	set := map[string]bool{}
	for _, role := range s.users[actor].Roles {
		for _, cap := range map[string][]string{"constituent": {"account.profile", "account.credentials", "attachments.stage"}, "service_agent": {"audit.read", "mail.send"}, "supervisor": {"audit.read", "mail.send"}, "department_manager": {"audit.read", "audit.export", "contact.export", "mail.send"}, "platform_administrator": {"audit.read", "audit.export", "contact.export", "mail.send", "branding.manage", "content.manage", "help.manage", "identity.manage", "integrations.manage", "accounts.manage"}}[role] {
			set[cap] = true
		}
	}
	out := []string{}
	for k := range set {
		out = append(out, k)
	}
	sort.Strings(out)
	return out
}
func init() { registrations = append(registrations, registerSYSAdministration) }
func registerSYSAdministration(s *state, mux routeRegistrar) {
	mux.HandleFunc("/api/v1/admin/accounts", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := requireRoleLocked(w, r, s, "platform_administrator"); !ok {
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		items := []map[string]any{}
		for _, u := range s.users {
			p := profileProjection(u)
			p["account_id"] = u.ID
			p["roles"] = u.Roles
			p["department_codes"] = u.Departments
			p["district_codes"] = u.Districts
			p["active"] = u.Active
			items = append(items, p)
		}
		jsonResponse(w, 200, map[string]any{"items": items})
	})
	mux.HandleFunc("/api/v1/admin/accounts/", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "platform_administrator")
		if !ok {
			return
		}
		key := strings.TrimPrefix(r.URL.Path, "/api/v1/admin/accounts/")
		var email string
		for e, u := range s.users {
			if u.ID == key || u.LoginIdentifier == key || e == key {
				email = e
				break
			}
		}
		if email == "" {
			apiError(w, 404, "NOT_FOUND", "account not found", false)
			return
		}
		u := s.users[email]
		if r.Method == http.MethodGet {
			p := profileProjection(u)
			p["account_id"] = u.ID
			p["roles"] = u.Roles
			p["department_codes"] = u.Departments
			p["district_codes"] = u.Districts
			p["active"] = u.Active
			jsonResponse(w, 200, p)
			return
		}
		if !requireMethod(w, r, http.MethodPatch) {
			return
		}
		var input struct {
			Roles, DepartmentCodes, DistrictCodes *[]string
			Active                                *bool
			Departments                           *[]string `json:"department_codes"`
			Districts                             *[]string `json:"district_codes"`
		}
		if !decodeCredentialBody(r, &input) {
			sysValidationError(w, "body", "INVALID_VALUE")
			return
		}
		before := map[string]any{"roles": u.Roles, "department_codes": u.Departments, "district_codes": u.Districts, "active": u.Active}
		if input.Roles != nil {
			u.Roles = *input.Roles
		}
		if input.Departments != nil {
			u.Departments = *input.Departments
		}
		if input.Districts != nil {
			u.Districts = *input.Districts
		}
		if input.Active != nil {
			u.Active = *input.Active
		}
		if !validMembership(u) {
			sysValidationError(w, "roles", "INVALID_VALUE")
			return
		}
		s.users[email] = u
		s.recordLocked(actor, u.ID, "account.authority.changed", nil)
		e := &s.audit[len(s.audit)-1]
		e.Before = before
		e.After = map[string]any{"roles": u.Roles, "department_codes": u.Departments, "district_codes": u.Districts, "active": u.Active}
		e.Departments = u.Departments
		e.Districts = u.Districts
		s.saveLocked()
		jsonResponse(w, 200, map[string]any{"account_id": u.ID, "roles": u.Roles, "department_codes": u.Departments, "district_codes": u.Districts, "active": u.Active})
	})
}
func validMembership(u user) bool {
	if u.ActorType == "constituent" {
		return len(u.Roles) == 1 && u.Roles[0] == "constituent"
	}
	if u.ActorType != "staff" || len(u.Roles) == 0 || len(u.Departments) == 0 {
		return false
	}
	valid := func(items, allowed []string) bool {
		seen := map[string]bool{}
		for _, v := range items {
			if seen[v] || !intersect([]string{v}, allowed) {
				return false
			}
			seen[v] = true
		}
		return true
	}
	return valid(u.Roles, []string{"service_agent", "supervisor", "department_manager", "workflow_designer", "platform_administrator"}) && valid(u.Departments, []string{"PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES"}) && valid(u.Districts, []string{"NORTH", "CENTRAL", "SOUTH"})
}
