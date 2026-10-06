package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

// AUT 5.17-5.20 and 7.11-7.15: definition replacement and live-version isolation.
func TestAUTDefinitionWriteAndActivationConcurrency(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["designer@test"] = user{Email: "designer@test", Active: true, ActorType: "staff"}
	s.roles["designer@test"] = map[string]bool{"workflow_designer": true}
	s.sessions["session"] = "designer@test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.namespaces["ns-id"] = cmpNamespace{ID: "ns-id", Slug: "ns", Enabled: true}
	s.modules["mod-id"] = cmpModule{ID: "mod-id", NamespaceID: "ns-id", Handle: "mod"}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	call := func(method, path, body, match string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", "session")
		if match != "" {
			r.Header.Set("If-Match", match)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	created := call("POST", "/api/v1/admin/workflows", `{"handle":"one","name":"One","trigger":{"event_type":"record.created","namespace":"ns","module":"mod"},"actions":[{"kind":"HTTP_CALL","path":"/one","body":{}}],"run_as":"designer@test"}`, "")
	if created.Code != 201 {
		t.Fatalf("create %d %s", created.Code, created.Body)
	}
	var original autWorkflow
	json.Unmarshal(created.Body.Bytes(), &original)
	path := "/api/v1/admin/workflows/" + original.ID
	if w := call("PATCH", path, `{"name":"bad"}`, ""); w.Code != 428 {
		t.Fatalf("missing If-Match %d", w.Code)
	}
	w := call("PATCH", path, `{"handle":"renamed","name":"Changed","trigger":{"event_type":"record.updated","namespace":"ns","module":"mod"},"conditions":[],"actions":[{"kind":"HTTP_CALL","path":"/changed","body":{}}],"version":999,"active":true}`, `"1"`)
	if w.Code != 200 {
		t.Fatalf("patch %d %s", w.Code, w.Body)
	}
	var changed autWorkflow
	json.Unmarshal(w.Body.Bytes(), &changed)
	if changed.Handle != "renamed" || changed.Trigger.EventType != "record.updated" || changed.Actions[0]["path"] != "/changed" || changed.Version != 2 || changed.Active || changed.Trigger.ID != original.Trigger.ID {
		t.Fatalf("incorrect patch: %+v", changed)
	}
	if w := call("POST", path+"/activate", "", `"1"`); w.Code != 409 {
		t.Fatalf("stale activation %d", w.Code)
	}
	activated := call("POST", path+"/activate", "", `"2"`)
	var live autWorkflow
	json.Unmarshal(activated.Body.Bytes(), &live)
	if activated.Code != 200 || live.Version != 3 || live.ActiveVersion == nil || *live.ActiveVersion != 2 {
		t.Fatalf("activation %d %s", activated.Code, activated.Body)
	}
	patched := call("PATCH", path, `{"name":"New draft"}`, fmt.Sprintf(`"%d"`, live.Version))
	var draft autWorkflow
	json.Unmarshal(patched.Body.Bytes(), &draft)
	if patched.Code != 200 || draft.ActiveVersion == nil || *draft.ActiveVersion != 2 || draft.Version != 4 {
		t.Fatalf("draft changed selected version: %s", patched.Body)
	}
	bad := call("PATCH", path, `{"trigger":{"event_type":"invalid"},"name":"Should not persist"}`, `"4"`)
	if bad.Code != 422 || s.workflows[original.ID].Name != "New draft" || s.workflows[original.ID].Version != 4 {
		t.Fatalf("invalid write mutated workflow: %d %+v", bad.Code, s.workflows[original.ID])
	}
}
