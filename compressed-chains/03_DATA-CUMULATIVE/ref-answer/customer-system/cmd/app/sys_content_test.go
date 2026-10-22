package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYSPublicLanguageIgnoresLocaleAlias(t *testing.T) {
	mux := http.NewServeMux()
	registerFND05(sysTestState(t), mux)
	for _, path := range []string{"/api/v1/public/help/staff_triage?locale=VI", "/api/v1/public/vocabularies?locale=VI", "/api/v1/public/vocabularies?language=vi"} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, path, nil))
		var body map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != 200 || body["language"] != "EN" {
			t.Fatalf("%s: status=%d body=%s error=%v", path, w.Code, w.Body.String(), err)
		}
	}
}

func contentTestRequest(t *testing.T, s *state, method, path, body, version string, admin bool) *httptest.ResponseRecorder {
	t.Helper()
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	if admin {
		r.Header.Set("X-Session", "admin-session")
	}
	if version != "" {
		r.Header.Set("If-Match", version)
	}
	w := httptest.NewRecorder()
	if !handleSYSContent(w, r, s) {
		t.Fatalf("unhandled content path: %s", path)
	}
	return w
}
func contentTestState(t *testing.T) *state {
	s := sysTestState(t)
	s.users["admin@example.test"] = user{ID: "admin-id", Email: "admin@example.test", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}}
	s.sessions["admin-session"] = "admin@example.test"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	initSYSContentLocked(s)
	return s
}
func TestSYSContentPublicationIsolationAndRollback(t *testing.T) {
	s := contentTestState(t)
	admin := "/api/v1/admin/content/HOME"
	public := "/api/v1/public/content/HOME"
	call := func(method, path, body, version string, status int) *httptest.ResponseRecorder {
		t.Helper()
		w := contentTestRequest(t, s, method, path, body, version, true)
		if w.Code != status {
			t.Fatalf("%s %s: %d %s", method, path, w.Code, w.Body.String())
		}
		return w
	}
	call("GET", public, "", "", 404)
	call("POST", admin+"/rollback", "", `"1"`, 422)
	call("PATCH", admin, `{"draft":{"EN":"first English","ES":"primer texto","VI":""}}`, `"1"`, 200)
	preview := call("POST", admin+"/preview", "", "", 200)
	if !strings.Contains(preview.Body.String(), `"preview_version":3`) {
		t.Fatal(preview.Body.String())
	}
	call("GET", public, "", "", 404)
	call("POST", admin+"/publish", "", `"2"`, 200)
	first := call("GET", public+"?language=VI", "", "", 200)
	if !strings.Contains(first.Body.String(), `"content":"first English"`) || !strings.Contains(first.Body.String(), `"content_language":"EN"`) {
		t.Fatal(first.Body.String())
	}
	call("PATCH", admin, `{"EN":"second English"}`, `"3"`, 200)
	old := call("GET", public, "", "", 200)
	if !strings.Contains(old.Body.String(), `"content":"first English"`) {
		t.Fatal("draft leaked: " + old.Body.String())
	}
	call("POST", admin+"/publish", "", `"4"`, 200)
	call("POST", admin+"/rollback", "", `"5"`, 200)
	restored := call("GET", public, "", "", 200)
	if !strings.Contains(restored.Body.String(), `"content":"first English"`) || !strings.Contains(restored.Body.String(), `"version":6`) {
		t.Fatal(restored.Body.String())
	}
	event := s.audit[len(s.audit)-1]
	if event.Before["published"].(map[string]string)["EN"] != "second English" || event.After["published"].(map[string]string)["EN"] != "first English" {
		t.Fatalf("rollback audit does not preserve changed fields: %+v", event)
	}
	history := call("GET", admin+"/versions", "", "", 200)
	var result struct {
		Items []contentPublication `json:"items"`
	}
	if err := json.Unmarshal(history.Body.Bytes(), &result); err != nil || len(result.Items) != 3 || result.Items[0].Version != 6 || result.Items[2].Version != 3 || result.Items[0].PublishedBy != "admin-id" {
		t.Fatalf("history: %s %v", history.Body.String(), err)
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	record, ok := reloaded.content("CONTENT", "HOME")
	if !ok || record.Version != 6 || record.Published["EN"] != "first English" {
		t.Fatal("publication did not persist")
	}
}
func TestSYSContentVersionAndPermissionFailuresDoNotMutate(t *testing.T) {
	s := contentTestState(t)
	path := "/api/v1/admin/branding"
	before := s.values["content/BRANDING/"]
	for _, tc := range []struct {
		match  string
		status int
	}{{"", 428}, {"1", 428}, {`"0"`, 409}, {`"01"`, 409}, {`W/"1"`, 428}} {
		w := contentTestRequest(t, s, "PATCH", path, `{"organisation_name":"changed"}`, tc.match, true)
		if w.Code != tc.status || s.values["content/BRANDING/"] != before {
			t.Fatalf("version %q: %d %s", tc.match, w.Code, w.Body.String())
		}
	}
	for _, operation := range []string{"", "/preview", "/publish", "/rollback", "/versions"} {
		method := "POST"
		if operation == "" || operation == "/versions" {
			method = "GET"
		}
		if w := contentTestRequest(t, s, method, path+operation, "", `"1"`, false); w.Code != 401 {
			t.Fatalf("anonymous: %d %s", w.Code, w.Body.String())
		}
	}
	u := s.users["admin@example.test"]
	u.Roles = []string{"service_agent"}
	s.users[u.Email] = u
	for _, operation := range []string{"", "/preview", "/publish", "/rollback", "/versions"} {
		method := "POST"
		if operation == "" || operation == "/versions" {
			method = "GET"
		}
		if w := contentTestRequest(t, s, method, path+operation, "", `"1"`, true); w.Code != 403 {
			t.Fatalf("unauthorized: %d %s", w.Code, w.Body.String())
		}
	}
	if before != s.values["content/BRANDING/"] {
		t.Fatal("rejected operation mutated branding")
	}
}
func TestSYSHelpReadsPublishedStateAndProvisionDoesNotReset(t *testing.T) {
	s := contentTestState(t)
	path := "/api/v1/admin/help/staff_triage"
	for _, req := range []struct{ method, path, body, version string }{{"PATCH", path, `{"EN":"published replacement"}`, `"1"`}, {"POST", path + "/publish", "", `"2"`}} {
		if w := contentTestRequest(t, s, req.method, req.path, req.body, req.version, true); w.Code != 200 {
			t.Fatal(w.Body.String())
		}
	}
	before := s.values["content/HELP/staff_triage"]
	initSYSContentLocked(s)
	if s.values["content/HELP/staff_triage"] != before {
		t.Fatal("provisioning overwrote content")
	}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	w := sysCall(mux, "GET", "/api/v1/public/help/staff_triage", "")
	if !strings.Contains(w.Body.String(), `"content":"published replacement"`) {
		t.Fatal(w.Body.String())
	}
}
func TestSYSLanguageUsesAccountAfterQueryAndCookie(t *testing.T) {
	s := contentTestState(t)
	u := s.users["admin@example.test"]
	u.PreferredLanguage = "VI"
	s.users[u.Email] = u
	mux := http.NewServeMux()
	registerFND05(s, mux)
	for _, tc := range []struct{ query, cookie, want string }{{"", "", "VI"}, {"?locale=ES", "", "VI"}, {"?language=EN", "ES", "EN"}, {"?language=bad", "ES", "ES"}, {"?language=vi", "bad", "VI"}} {
		r := httptest.NewRequest("GET", "/api/v1/public/vocabularies"+tc.query, nil)
		r.Header.Set("X-Session", "admin-session")
		if tc.cookie != "" {
			r.AddCookie(&http.Cookie{Name: "city311_language", Value: tc.cookie})
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var result struct {
			Language string `json:"language"`
		}
		json.Unmarshal(w.Body.Bytes(), &result)
		if w.Code != 200 || result.Language != tc.want {
			t.Fatalf("%+v: %s", tc, w.Body.String())
		}
	}
}
