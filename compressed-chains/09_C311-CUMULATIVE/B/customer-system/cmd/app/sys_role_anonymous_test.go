package main

import (
	"encoding/json"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

func TestSYSRoleGrantAnonymousBootstrapCannotEscalate(t *testing.T) {
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["admin@test"] = user{Email: "admin@test", Active: true, PasswordHash: hash, LoginIdentifier: "admin"}
	s.users["staff@example.test"] = user{Email: "staff@example.test", Active: true, PasswordHash: hash, LoginIdentifier: "staff"}
	s.roles["admin@test"] = map[string]bool{"system.roles.write": true}
	s.roles["staff@example.test"] = map[string]bool{}
	s.saveLocked()
	mux := http.NewServeMux()
	registerSYS01(s, mux)
	registerSYSSession(s, mux)
	server := httptest.NewServer(dataRequestSecurity(s, mux))
	defer server.Close()
	t.Setenv("APP_BASE_URL", server.URL)
	call := func(client *http.Client, path, body, csrf string, spoof bool) (int, map[string]any) {
		req, _ := http.NewRequest("POST", server.URL+path, strings.NewReader(body))
		req.Header.Set("Content-Type", "application/json")
		if path == "/api/v1/session" {
			req.Header.Set("Origin", server.URL)
		}
		if csrf != "" {
			req.Header.Set("X-CSRF-Token", csrf)
		}
		if spoof {
			req.Header.Set("X-Actor", "platform-admin")
		}
		response, e := client.Do(req)
		if e != nil {
			t.Fatal(e)
		}
		defer response.Body.Close()
		var result map[string]any
		_ = json.NewDecoder(response.Body).Decode(&result)
		return response.StatusCode, result
	}
	freshJar, _ := cookiejar.New(nil)
	anonymous := &http.Client{Jar: freshJar}
	grant := `{"actor":"staff@example.test","permission":"workflow_designer"}`
	for _, spoof := range []bool{false, true} {
		status, result := call(anonymous, "/api/v1/system/roles/grant", grant, "", spoof)
		if status != 401 || result["error"] != "UNAUTHENTICATED" || s.roles["staff@example.test"]["workflow_designer"] {
			t.Fatal("anonymous bootstrap granted role", status, result)
		}
	}
	adminJar, _ := cookiejar.New(nil)
	admin := &http.Client{Jar: adminJar}
	status, identity := call(admin, "/api/v1/session", `{"login_identifier":"admin","password":"Aa1!validPassword"}`, "", false)
	if status != 200 {
		t.Fatal(status, identity)
	}
	status, result := call(admin, "/api/v1/system/roles/grant", grant, identity["csrf_token"].(string), false)
	if status != 200 || !s.roles["staff@example.test"]["workflow_designer"] {
		t.Fatal("real authenticated provisioning failed", status, result)
	}

	baseURL, _ := url.Parse(server.URL)
	cookies := adminJar.Cookies(baseURL)
	if len(cookies) != 1 {
		t.Fatal("real session cookie missing")
	}
	for _, withCSRF := range []bool{false, true} {
		req, _ := http.NewRequest("POST", server.URL+"/api/v1/system/roles/grant", strings.NewReader(`{"actor":"staff@example.test","permission":"system.calendar.read"}`))
		req.Header.Set("X-Session", cookies[0].Value)
		if withCSRF {
			req.Header.Set("X-CSRF-Token", identity["csrf_token"].(string))
		}
		response, e := (&http.Client{}).Do(req)
		if e != nil {
			t.Fatal(e)
		}
		response.Body.Close()
		expected := 401
		if withCSRF {
			expected = 200
		}
		if response.StatusCode != expected || s.roles["staff@example.test"]["system.calendar.read"] != withCSRF {
			t.Fatal("header session CSRF authority", withCSRF, response.StatusCode)
		}
	}
	status, result = call(anonymous, "/api/v1/system/roles/revoke", grant, "", false)
	if status != 401 || !s.roles["staff@example.test"]["workflow_designer"] {
		t.Fatal("anonymous revoke modified role", status, result)
	}
}
