package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCMPCommentsUseReadPermissionNotUpdateOrCreator(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["reader@test"] = user{Email: "reader@test", ID: "reader-opaque", Active: true, ActorType: "staff"}
	s.roles["reader@test"] = map[string]bool{"service_agent": true}
	s.sessions["session"] = "reader@test"
	s.sessionTimes = nil
	ns := cmpNamespace{ID: "n", Slug: "test", Enabled: true}
	s.namespaces[ns.ID] = ns
	m := cmpModule{ID: "m", NamespaceID: ns.ID, Permissions: map[string]map[string]any{"service_agent": {"create": false, "read": true, "update": false, "delete": false}}}
	s.modules[m.ID] = m
	s.records[m.ID] = map[string]cmpRecord{"r": {ID: "r", NamespaceID: ns.ID, ModuleID: m.ID, CreatedBy: "other", Values: map[string]any{}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	call := func(method, body string) int {
		r := httptest.NewRequest(method, "/api/compose/namespaces/n/modules/m/records/r/comments", strings.NewReader(body))
		r.Header.Set("X-Session", "session")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w.Code
	}
	if status := call("POST", `{"body":"Read-authorised comment","visibility":"SHARED"}`); status != 201 {
		t.Fatalf("read caller cannot add comment: %d", status)
	}
	if status := call("GET", ""); status != 200 {
		t.Fatalf("read caller cannot read comment: %d", status)
	}
	m.Permissions["service_agent"]["read"] = false
	s.modules[m.ID] = m
	if status := call("GET", ""); status != 403 {
		t.Fatalf("revoked read still admitted: %d", status)
	}
}
