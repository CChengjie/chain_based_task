package main

import (
	"encoding/json"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestPublicationInheritedDATAVersionSyntax(t *testing.T) {
	for _, tc := range []struct {
		header string
		status int
		code   string
	}{
		{"", 428, "EXPECTED_VERSION_REQUIRED"}, {"1", 428, "EXPECTED_VERSION_REQUIRED"}, {`"bad"`, 428, "EXPECTED_VERSION_REQUIRED"},
		{`"0"`, 409, "VERSION_CONFLICT"}, {`"99999999999999999999999999"`, 409, "VERSION_CONFLICT"}, {`"1"`, 200, ""}, {`"01"`, 200, ""},
	} {
		r := httptest.NewRequest("PATCH", "/api/v1/admin/branding", nil)
		r.Header.Set("If-Match", tc.header)
		w := httptest.NewRecorder()
		allowed := sysCumulativePublicationIfMatch(w, r, 1)
		if allowed {
			if tc.status != 200 {
				t.Fatal("invalid version accepted")
			}
			continue
		}
		var b map[string]any
		json.Unmarshal(w.Body.Bytes(), &b)
		if w.Code != tc.status || b["error"] != tc.code {
			t.Fatal(tc, w.Code, b)
		}
		if tc.status == 409 && b["current_version"] != float64(1) {
			t.Fatal("missing true version")
		}
	}
}
func TestActualSecondAdministratorCanRestoreRoleWithoutSeedAlias(t *testing.T) {
	s := sysTestState(t)
	hash, e := hashPassword("Aa1!validPassword")
	if e != nil {
		t.Fatal(e)
	}
	for _, name := range []string{"first@example.test", "second@example.test", "nonadmin@example.test"} {
		s.users[name] = user{Email: name, LoginIdentifier: strings.Split(name, "@")[0], PasswordHash: hash, Active: true}
	}
	s.roles["first@example.test"] = map[string]bool{"platform_administrator": true}
	s.roles["second@example.test"] = map[string]bool{"platform_administrator": true}
	mux := http.NewServeMux()
	registerSYS01(s, mux)
	registerSYSSession(s, mux)
	server := httptest.NewServer(dataRequestSecurity(s, mux))
	defer server.Close()
	t.Setenv("APP_BASE_URL", server.URL)
	jar, _ := cookiejar.New(nil)
	client := &http.Client{Jar: jar}
	call := func(path, body, csrf string) (int, map[string]any) {
		r, _ := http.NewRequest("POST", server.URL+path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Origin", server.URL)
		if csrf != "" {
			r.Header.Set("X-CSRF-Token", csrf)
		}
		response, e := client.Do(r)
		if e != nil {
			t.Fatal(e)
		}
		defer response.Body.Close()
		var b map[string]any
		json.NewDecoder(response.Body).Decode(&b)
		return response.StatusCode, b
	}
	status, session := call("/api/v1/session", `{"login_identifier":"second","password":"Aa1!validPassword"}`, "")
	if status != 200 {
		t.Fatal(status)
	}
	body := `{"actor":"first@example.test","permission":"platform_administrator"}`
	for _, path := range []string{"/api/v1/system/roles/revoke", "/api/v1/system/roles/grant"} {
		status, _ = call(path, body, session["csrf_token"].(string))
		if status != 200 {
			t.Fatal("second admin denied", status)
		}
		if s.audit[len(s.audit)-1].Actor != "second@example.test" {
			t.Fatal("audit actor forged")
		}
	}
	jar, _ = cookiejar.New(nil)
	client.Jar = jar
	status, session = call("/api/v1/session", `{"login_identifier":"nonadmin","password":"Aa1!validPassword"}`, "")
	if status != 200 {
		t.Fatal(status)
	}
	status, _ = call("/api/v1/system/roles/revoke", body, session["csrf_token"].(string))
	if status != 403 || !s.roles["first@example.test"]["platform_administrator"] {
		t.Fatal("nonadmin altered roles", status)
	}
}
