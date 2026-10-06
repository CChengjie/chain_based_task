package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestCMPPermissionsApplyToExistingSessionAndPersist(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	now := time.Now()
	for token, actor := range map[string]string{"admin": "admin@test", "agent": "agent@test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: now, LastUsed: now}
		s.users[actor] = user{Email: actor, Active: true, ActorType: "staff", DepartmentCodes: []string{"D1"}}
	}
	s.roles["admin@test"] = map[string]bool{"platform_administrator": true}
	s.roles["agent@test"] = map[string]bool{"service_agent": true}
	s.namespaces["n"] = cmpNamespace{ID: "n", Slug: "n", Enabled: true}
	s.modules["m"] = cmpModule{ID: "m", NamespaceID: "n", Handle: "m", Version: 1, Fields: []map[string]any{{"handle": "department", "type": "STRING", "active": true}, {"handle": "secret", "type": "STRING", "active": true}}}
	s.records["m"] = map[string]cmpRecord{"r": {ID: "r", ModuleID: "m", NamespaceID: "n", Version: 1, CreatedBy: "agent@test", Values: map[string]any{"department": "D1", "secret": "inside"}}, "outside": {ID: "outside", ModuleID: "m", NamespaceID: "n", Version: 1, Values: map[string]any{"department": "D2", "secret": "must-not-leak"}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	call := func(method, path, session, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", session)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	root := "/api/compose/namespaces/n/modules/m"
	path := root + "/permissions"
	if w := call("GET", root+"/records/r", "agent", ""); w.Code != 403 {
		t.Fatalf("default permission %d", w.Code)
	}
	grant := `{"rules":{"service_agent":{"create":true,"read":true,"update":true,"delete":true,"condition":{"kind":"department","field":"department"}}}}`
	if w := call("PATCH", path, "admin", grant); w.Code != 200 {
		t.Fatalf("grant without If-Match %d %s", w.Code, w.Body)
	}
	if w := call("GET", root+"/records/r", "agent", ""); w.Code != 200 {
		t.Fatalf("existing session grant %d", w.Code)
	}
	if w := call("GET", root+"/records/outside", "agent", ""); w.Code != 403 {
		t.Fatalf("direct scope leak %d", w.Code)
	}
	w := call("GET", root+"/records", "agent", "")
	var listed map[string]any
	json.Unmarshal(w.Body.Bytes(), &listed)
	if w.Code != 200 || len(listed["items"].([]any)) != 1 || bytes.Contains(w.Body.Bytes(), []byte("must-not-leak")) {
		t.Fatalf("list scope leak %s", w.Body)
	}
	old := s.modules["m"].Version
	if w := call("PATCH", path, "admin", `{"rules":{"service_agent":{"read":true}}}`); w.Code != 422 || s.modules["m"].Version != old {
		t.Fatalf("invalid rules modified state %d", w.Code)
	}
	if w := call("PATCH", path, "agent", `{"rules":{"service_agent":null}}`); w.Code != 403 {
		t.Errorf("nonadmin permission write %d", w.Code)
	}
	if w := call("PATCH", path, "admin", `{"rules":{"service_agent":null}}`); w.Code != 200 {
		t.Fatalf("revoke %d %s", w.Code, w.Body)
	}
	if w := call("GET", root+"/records/r", "agent", ""); w.Code != 403 {
		t.Fatalf("same session revoke %d", w.Code)
	}
	if len(s.audit) != 2 || s.audit[0].Actor != "admin@test" || s.audit[0].Metadata["entity_type"] != "module" || s.audit[0].Metadata["before_values"] == "" || s.audit[0].Metadata["after_values"] == "" {
		t.Fatalf("audit missing %+v", s.audit)
	}
	restored := sysTestState(t)
	restored.dataPath = s.dataPath
	restored.load()
	if _, exists := restored.modules["m"].Permissions["service_agent"]; exists {
		t.Fatal("revoked rule restored")
	}
	if _, exists := restored.modules["m"].Permissions["platform_administrator"]; !exists {
		t.Fatal("merged default rule lost")
	}
}
func TestAUTRunAsRecheckedForActivationAndWrites(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	now := time.Now()
	for token, actor := range map[string]string{"caller": "caller@test", "other": "other@test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: now, LastUsed: now}
		s.users[actor] = user{Email: actor, Active: true, ActorType: "staff"}
		s.roles[actor] = map[string]bool{"workflow_designer": true, "platform_administrator": true}
	}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	call := func(method, path, body, version string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", "caller")
		if version != "" {
			r.Header.Set("If-Match", version)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	created := call("POST", "/api/v1/admin/workflows", `{"handle":"runas","name":"Original","run_as":"other@test","trigger":{"event_type":"schedule.due","schedule":{"at":"2099-01-01T00:00:00Z"}},"actions":[{"kind":"HTTP_CALL","path":"/valid","body":{}}]}`, "")
	if created.Code != 201 {
		t.Fatalf("create %d %s", created.Code, created.Body)
	}
	var item autWorkflow
	json.Unmarshal(created.Body.Bytes(), &item)
	path := "/api/v1/admin/workflows/" + item.ID
	delete(s.roles["caller@test"], "platform_administrator")
	for _, test := range []struct{ method, suffix, body string }{{"PATCH", "", `{"name":"Must not persist"}`}, {"POST", "/activate", ""}} {
		w := call(test.method, path+test.suffix, test.body, `"1"`)
		if w.Code != 422 || !bytes.Contains(w.Body.Bytes(), []byte(`"field":"/run_as"`)) {
			t.Fatalf("run_as recheck %d %s", w.Code, w.Body)
		}
		if s.workflows[item.ID].Version != 1 || s.workflows[item.ID].Name != "Original" || s.workflows[item.ID].Active {
			t.Fatal("rejected write changed definition")
		}
	}
	if w := call("POST", path+"/deactivate", "", `"1"`); w.Code != 200 {
		t.Fatalf("deactivation must remain allowed %d %s", w.Code, w.Body)
	}
}
