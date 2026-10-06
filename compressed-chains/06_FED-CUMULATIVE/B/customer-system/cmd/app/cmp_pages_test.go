package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCMPPagesCRUDNavigationReadScopeAndStaleWrites(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.sessionTimes = nil
	s.users["admin"] = user{Email: "admin", ActorType: "staff", Active: true}
	s.users["agent"] = user{Email: "agent", ActorType: "staff", Active: true}
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	s.roles["agent"] = map[string]bool{"service_agent": true}
	s.sessions["admin-session"] = "admin"
	s.sessions["agent-session"] = "agent"
	s.namespaces["n"] = cmpNamespace{ID: "n", Slug: "test", Enabled: true}
	s.modules["m"] = cmpModule{ID: "m", NamespaceID: "n", Permissions: map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}, "service_agent": {"create": false, "read": true, "update": false, "delete": false}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	call := func(method, path, body, session, version string) (int, map[string]any) {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("X-Session", session)
		r.Header.Set("If-Match", version)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		out := map[string]any{}
		json.Unmarshal(w.Body.Bytes(), &out)
		return w.Code, out
	}
	status, created := call("POST", "/api/compose/namespaces/n/pages", `{"handle":"scoped-page","title":"Scoped","visible":true,"module_id":"m","labels":{"EN":"Scoped","ES":"Página"},"blocks":[{"kind":"RECORD_LIST","title":"List","module_id":"m","config":{}}],"navigation_position":99}`, "admin-session", "")
	if status != 201 || created["version"] != 1. {
		t.Fatalf("create %d %v", status, created)
	}
	id := created["page_id"].(string)
	path := "/api/compose/namespaces/n/pages/" + id
	if status, _ = call("GET", path, "", "agent-session", ""); status != 200 {
		t.Fatal("read role cannot open page")
	}
	_, nav := call("GET", "/api/compose/namespaces/n/navigation?language=ES", "", "agent-session", "")
	items := nav["items"].([]any)
	if len(items) != 1 || items[0].(map[string]any)["title"] != "Página" {
		t.Fatalf("navigation %v", nav)
	}
	if status, _ = call("PATCH", path, `{"title":"Stale"}`, "admin-session", `"0"`); status != 409 {
		t.Fatal("stale write admitted")
	}
	if status, body := call("GET", path, "", "admin-session", ""); status != 200 || body["title"] != "Scoped" || body["version"] != 1. {
		t.Fatal("stale write changed page")
	}
	m := s.modules["m"]
	m.Permissions["service_agent"]["read"] = false
	s.modules["m"] = m
	if status, _ = call("GET", path, "", "agent-session", ""); status != 403 {
		t.Fatal("revoked read allowed")
	}
	_, nav = call("GET", "/api/compose/namespaces/n/navigation", "", "agent-session", "")
	if len(nav["items"].([]any)) != 0 {
		t.Fatal("navigation leaked revoked page")
	}
	if status, _ = call("DELETE", path, "", "admin-session", `"1"`); status != 200 {
		t.Fatal("delete failed")
	}
	_, nav = call("GET", "/api/compose/namespaces/n/navigation", "", "admin-session", "")
	if len(nav["items"].([]any)) != 0 {
		t.Fatal("deleted page remained in navigation")
	}
}
