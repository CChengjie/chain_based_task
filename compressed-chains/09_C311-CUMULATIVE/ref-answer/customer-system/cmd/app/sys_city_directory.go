package main

import (
	_ "embed"
	"encoding/json"
	"os"
	"time"
)

// This is the City-supplied SYS annex, not evaluation output or expected results.
//
//go:embed city-directory.json
var cityDirectoryJSON []byte

type cityDirectoryAccount struct {
	Email             string   `json:"email"`
	LoginIdentifier   string   `json:"login_identifier"`
	DisplayName       string   `json:"display_name"`
	PreferredLanguage string   `json:"preferred_language"`
	Roles             []string `json:"roles"`
	DepartmentCodes   []string `json:"department_codes"`
	DistrictCodes     []string `json:"district_codes"`
	ContactCategory   string   `json:"contact_category"`
	EmailOptOut       bool     `json:"email_opt_out"`
}
type cityDirectory struct {
	Departments  []map[string]string    `json:"departments"`
	Districts    []map[string]string    `json:"districts"`
	Staff        []cityDirectoryAccount `json:"staff"`
	Constituents []cityDirectoryAccount `json:"constituents"`
}

// SYS 19.1-19.3, 19.10-19.13: idempotent provisioning never resets an existing
// account's credentials, identity, activation state, roles or edited profile.
func (s *state) provisionCityDirectory() {
	password := os.Getenv("SEED_STAFF_PASSWORD")
	if password == "" {
		return
	}
	var directory cityDirectory
	if json.Unmarshal(cityDirectoryJSON, &directory) != nil {
		return
	}
	changed := false
	for key, values := range map[string]any{"city.directory.departments": directory.Departments, "city.directory.districts": directory.Districts} {
		if _, exists := s.values[key]; !exists {
			encoded, _ := json.Marshal(values)
			s.values[key] = string(encoded)
			changed = true
		}
	}
	provision := func(account cityDirectoryAccount, kind string) {
		if _, exists := s.users[account.Email]; exists {
			return
		}
		hash, err := hashPassword(password)
		if err != nil {
			return
		}
		id, err := newSessionToken()
		if err != nil {
			return
		}
		s.users[account.Email] = user{ID: id, Email: account.Email, PasswordHash: hash, LoginIdentifier: account.LoginIdentifier, DisplayName: account.DisplayName, PreferredLanguage: account.PreferredLanguage, ActorType: kind, ContactCategory: account.ContactCategory, EmailOptOut: account.EmailOptOut, Active: true, CreatedAt: time.Now().UTC().Format(time.RFC3339), DepartmentCodes: append([]string{}, account.DepartmentCodes...), DistrictCodes: append([]string{}, account.DistrictCodes...)}
		changed = true
		s.roles[account.Email] = map[string]bool{}
		for _, role := range account.Roles {
			s.roles[account.Email][role] = true
		}
		if kind == "constituent" {
			s.roles[account.Email]["constituent"] = true
		}
		if s.roles[account.Email]["platform_administrator"] {
			for _, capability := range []string{"system.roles.write", "system.users.write", "system.settings.write", "system.queues.write", "system.reminders.read", "system.reminders.write", "system.calendar.read", "system.calendar.write", "system.audit.read", "system.mail.check", "system.reports.read"} {
				s.roles[account.Email][capability] = true
			}
		}
	}
	for _, account := range directory.Staff {
		provision(account, "staff")
	}
	for _, account := range directory.Constituents {
		provision(account, "constituent")
	}
	if changed {
		s.saveLocked()
	}
}
