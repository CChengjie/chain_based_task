package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATADirectMutationsRequireCurrentResourceVersion(t *testing.T) {
	t.Setenv("APP_BASE_URL", "http://city.test")
	s := sysTestState(t)
	s.users["admin@example.test"] = user{ID: "opaque-admin", Email: "admin@example.test", LoginIdentifier: "admin", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}, CreatedAt: "2020-01-01T00:00:00Z"}
	s.sessions["session"] = "admin@example.test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	if e := s.persistLocked(); e != nil {
		t.Fatal(e)
	}
	handler := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	call := func(method, path, body, version string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("If-Match", version)
		r.Header.Set("X-CSRF-Token", dataCSRFToken("session"))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session"})
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/account/profile"
	before := s.users["admin@example.test"]
	for _, tc := range []struct {
		version string
		status  int
	}{{"", 428}, {"1", 428}, {`"0"`, 409}} {
		w := call("PATCH", path, `{"display_name":"wrong"}`, tc.version)
		if w.Code != tc.status || s.users[before.Email].DisplayName != before.DisplayName {
			t.Fatal(tc, w.Code, w.Body.String())
		}
	}
	w := call("PATCH", path, `{"display_name":"Changed"}`, `"1"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	var body map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if body["version"] != float64(2) || s.users[before.Email].Version != 2 {
		t.Fatal("committed version", body, s.users[before.Email])
	}
	if w = call("PATCH", path, `{"display_name":"stale"}`, `"1"`); w.Code != 409 || s.users[before.Email].DisplayName != "Changed" {
		t.Fatal(w.Code, w.Body.String())
	}
	brand := "/api/v1/admin/branding"
	w = call("PATCH", brand, `{"organisation_name":"Updated City"}`, `"1"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if body["version"] != float64(2) {
		t.Fatal("draft did not advance DATA resource version", body)
	}
	w = call("POST", brand+"/publish", "", `"2"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if body["version"] != float64(3) {
		t.Fatal(body)
	}
}

func TestDATALegacyMutationsUseAccountAndSettingVersions(t *testing.T) {
	t.Setenv("APP_BASE_URL", "http://city.test")
	s := sysTestState(t)
	s.users["admin@example.test"] = user{ID: "opaque-admin", Email: "admin@example.test", LoginIdentifier: "admin", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}, CreatedAt: "2020-01-01T00:00:00Z"}
	s.users["staff@example.test"] = user{ID: "opaque-staff", Email: "staff@example.test", LoginIdentifier: "staff", ActorType: "staff", Active: true, Roles: []string{"service_agent"}, CreatedAt: "2020-01-01T00:00:00Z"}
	s.sessions["session"] = "admin@example.test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	h := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	call := func(method, path, body, version string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("If-Match", version)
		r.Header.Set("X-CSRF-Token", dataCSRFToken("session"))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session"})
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
	roles := "/api/v1/system/roles/grant"
	body := `{"Actor":"staff@example.test","Permission":"system.read"}`
	if w := call("POST", roles, body, ""); w.Code != 428 {
		t.Fatal("legacy role missing If-Match", w.Code, w.Body.String())
	}
	if w := call("POST", roles, body, `"1"`); w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	if s.users["staff@example.test"].Version != 2 {
		t.Fatal("legacy permission failed to advance account version")
	}
	if w := call("POST", "/api/v1/system/roles/revoke", body, `"1"`); w.Code != 409 || !s.roles["staff@example.test"]["system.read"] {
		t.Fatal("stale role mutation", w.Code, w.Body.String())
	}
	if w := call("POST", "/api/v1/system/roles/revoke", body, `"2"`); w.Code != 200 || s.roles["staff@example.test"]["system.read"] || s.users["staff@example.test"].Version != 3 {
		t.Fatal("committed permission revocation failed to advance account version", w.Code, w.Body.String())
	}
	var permissionChanges int
	for _, event := range s.data.Events {
		if event.ResourceType == "account" && event.ResourceID == "opaque-staff" && event.ChangeKind == "UPDATED" {
			permissionChanges++
		}
	}
	if permissionChanges != 2 {
		t.Fatal("grant and revoke must each emit one account update event", permissionChanges)
	}
	settings := "/api/v1/system/settings"
	if w := call("PUT", settings, `{"Key":"notice","Value":"first"}`, ""); w.Code != 428 {
		t.Fatal("legacy setting missing If-Match", w.Code, w.Body.String())
	}
	if w := call("PUT", settings, `{"Key":"notice","Value":"first"}`, `"1"`); w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	w := call("GET", settings+"?key=notice", "", "")
	var setting map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &setting)
	version := setting["version"].(float64)
	if version < 1 {
		t.Fatal(setting)
	}
	w = call("PUT", settings, `{"Key":"notice","Value":"changed"}`, `"1"`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	if w = call("PUT", settings, `{"Key":"notice","Value":"stale"}`, `"1"`); w.Code != 409 {
		t.Fatal(w.Code, w.Body.String())
	}
	if s.values["legacy-setting/notice"] != "changed" {
		t.Fatal("stale setting changed state")
	}
}
