package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestAUTWorkflowAuditCausingRequestAndCommittedState(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	actor := "designer@test"
	s.users[actor] = user{Email: actor, Active: true, ActorType: "staff"}
	s.roles[actor] = map[string]bool{"workflow_designer": true}
	s.sessions["session"] = actor
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.namespaces["ns-id"] = cmpNamespace{ID: "ns-id", Slug: "ns", Enabled: true}
	s.modules["mod-id"] = cmpModule{ID: "mod-id", NamespaceID: "ns-id", Handle: "mod"}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	call := func(method, path, body, match, cause string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", "session")
		r.Header.Set("If-Match", match)
		w := httptest.NewRecorder()
		w.Header().Set("X-Request-Id", cause)
		mux.ServeHTTP(w, r)
		return w
	}
	created := call("POST", "/api/v1/admin/workflows", `{"handle":"audit-one","name":"One","trigger":{"event_type":"record.created","namespace":"ns","module":"mod"},"actions":[{"kind":"HTTP_CALL","path":"/do-not-copy-action-body","body":{}}],"run_as":"designer@test"}`, "", "create-causal")
	if created.Code != 201 {
		t.Fatal(created.Code, created.Body)
	}
	var original autWorkflow
	json.Unmarshal(created.Body.Bytes(), &original)
	e := s.audit[len(s.audit)-1]
	if e.Actor != actor || e.Object != original.ID || e.Metadata["entity_type"] != "workflow" || e.Metadata["correlation_id"] != "create-causal" || e.Metadata["source_channel"] != "api" {
		t.Fatal(e)
	}
	var after map[string]any
	json.Unmarshal([]byte(e.Metadata["after_values"]), &after)
	if after["version"] != float64(1) || after["name"] != "One" || bytes.Contains([]byte(e.Metadata["after_values"]), []byte("do-not-copy-action-body")) {
		t.Fatal(e)
	}
	path := "/api/v1/admin/workflows/" + original.ID
	updated := call("PATCH", path, `{"name":"Two"}`, `"1"`, "update-causal")
	if updated.Code != 200 {
		t.Fatal(updated.Code, updated.Body)
	}
	e = s.audit[len(s.audit)-1]
	var before map[string]any
	json.Unmarshal([]byte(e.Metadata["before_values"]), &before)
	json.Unmarshal([]byte(e.Metadata["after_values"]), &after)
	if e.Metadata["correlation_id"] != "update-causal" || before["name"] != "One" || before["version"] != float64(1) || after["name"] != "Two" || after["version"] != float64(2) {
		t.Fatal(e)
	}
	n := len(s.audit)
	rejected := call("PATCH", path, `{"name":"Rejected"}`, `"1"`, "reject-causal")
	if rejected.Code != 409 || len(s.audit) != n {
		t.Fatal(rejected.Code, len(s.audit), n)
	}
}
