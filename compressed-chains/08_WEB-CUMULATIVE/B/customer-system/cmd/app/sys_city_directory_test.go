package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"reflect"
	"testing"
)

func TestCityDirectoryAccountsAuthenticateWithSpecifiedRoleAndScope(t *testing.T) {
	t.Setenv("SEED_STAFF_PASSWORD", "Supplied-seed-password-321!")
	s := &state{dataPath: t.TempDir()}
	s.load()
	var directory cityDirectory
	json.Unmarshal(cityDirectoryJSON, &directory)
	mux := http.NewServeMux()
	registerSYSSession(s, mux)
	registerSYSProfile(s, mux)
	accounts := append(append([]cityDirectoryAccount{}, directory.Staff...), directory.Constituents...)
	for _, account := range accounts {
		body, _ := json.Marshal(map[string]string{"login_identifier": account.LoginIdentifier, "password": "Supplied-seed-password-321!"})
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("POST", "/api/v1/session", bytes.NewReader(body)))
		if w.Code != 200 {
			t.Fatalf("%s sign in: %d %s", account.LoginIdentifier, w.Code, w.Body)
		}
		var projection struct {
			ActorID         string   `json:"actor_id"`
			Roles           []string `json:"application_roles"`
			DepartmentCodes []string `json:"department_codes"`
			DistrictCodes   []string `json:"district_codes"`
		}
		json.Unmarshal(w.Body.Bytes(), &projection)
		roles := account.Roles
		if len(roles) == 0 {
			roles = []string{"constituent"}
		}
		if projection.ActorID == "" || !reflect.DeepEqual(projection.Roles, roles) || !reflect.DeepEqual(projection.DepartmentCodes, append([]string{}, account.DepartmentCodes...)) || !reflect.DeepEqual(projection.DistrictCodes, append([]string{}, account.DistrictCodes...)) {
			t.Fatalf("%s projection=%s", account.LoginIdentifier, w.Body)
		}
		if s.users[account.Email].Password != "" || s.users[account.Email].PasswordHash == "" {
			t.Fatal("plaintext/missing credential hash")
		}
		cookies := w.Result().Cookies()
		if len(cookies) < 1 {
			t.Fatal("missing session cookie")
		}
		r := httptest.NewRequest("GET", "/api/v1/account/profile", nil)
		r.AddCookie(cookies[0])
		profile := httptest.NewRecorder()
		mux.ServeHTTP(profile, r)
		var result map[string]any
		json.Unmarshal(profile.Body.Bytes(), &result)
		if profile.Code != 200 || result["verified_email"] != account.Email || result["display_name"] != account.DisplayName || result["preferred_language"] != account.PreferredLanguage {
			t.Fatalf("%s profile=%s", account.LoginIdentifier, profile.Body)
		}
	}
	if !s.roles["platform.admin@city.example"]["platform_administrator"] || !s.permitted("platform.admin@city.example", "system.roles.write") {
		t.Fatal("directory platform admin lacks provisioning authority")
	}
}

func TestCityDirectoryProvisioningPreservesChangedStateAcrossRestart(t *testing.T) {
	t.Setenv("SEED_STAFF_PASSWORD", "Original-seed-password-321!")
	dir := t.TempDir()
	s := &state{dataPath: dir}
	s.load()
	email := "platform.admin@city.example"
	changed := s.users[email]
	id := changed.ID
	hash, _ := hashPassword("Changed-secret-password-321!")
	changed.PasswordHash = hash
	changed.Active = false
	changed.DisplayName = "Changed name"
	s.users[email] = changed
	s.roles[email] = map[string]bool{"service_agent": true}
	s.saveLocked()
	t.Setenv("SEED_STAFF_PASSWORD", "Replacement-seed-password-321!")
	restored := &state{dataPath: dir}
	restored.load()
	account := restored.users[email]
	if account.ID != id || account.Active || account.DisplayName != "Changed name" || !passwordMatches(account, "Changed-secret-password-321!") || passwordMatches(account, "Replacement-seed-password-321!") || restored.roles[email]["platform_administrator"] {
		t.Fatal("reprovisioning replaced edited durable account")
	}
	if restored.values["city.directory.departments"] == "" || restored.values["city.directory.districts"] == "" {
		t.Fatal("directory reference sets absent")
	}
}
