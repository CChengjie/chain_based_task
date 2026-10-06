package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

func autListingCall(mux *http.ServeMux, path string) *httptest.ResponseRecorder {
	r := httptest.NewRequest("GET", path, nil)
	r.Header.Set("X-Session", "session")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	return w
}
func autListingSetup(t *testing.T) (*state, *http.ServeMux) {
	s := autRuntimeTestState(t)
	s.sessions["session"] = "designer@test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	return s, mux
}
func TestAUTFilteredHistoryDoesNotCapturePreviousSkippedExecution(t *testing.T) {
	s, mux := autListingSetup(t)
	s.namespaces["ns"] = cmpNamespace{ID: "ns", Slug: "city", Enabled: true}
	target := cmpModule{ID: "module", NamespaceID: "ns", Handle: "source", Fields: []map[string]any{{"handle": "text", "type": "TEXT", "active": true}}}
	target.Permissions = map[string]map[string]any{"workflow_designer": {"create": true, "read": true, "update": true, "delete": true}}
	s.modules[target.ID] = target
	due := time.Now().Add(-time.Hour).UTC().Format(time.RFC3339Nano)
	skipped := autWorkflow{ID: "skipped", CreatedBy: "designer@test", Handle: "skipped", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "skip-trigger", Enabled: true, EventType: "schedule.due", Schedule: map[string]any{"at": due}}, Conditions: []map[string]any{{"left": "1", "operator": "EQ", "right": "2"}}, Actions: []map[string]any{}}
	created := autWorkflow{ID: "created", CreatedBy: "designer@test", Handle: "created", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "create-trigger", Enabled: true, EventType: "schedule.due", Schedule: map[string]any{"at": due}}, Conditions: []map[string]any{}, Actions: []map[string]any{{"kind": "CREATE_RECORD", "namespace": "city", "module": "source", "values": map[string]any{"text": `"real effect"`}}}}
	autTestActivate(s, skipped)
	autEvaluateScheduled(s, time.Now())
	autTestActivate(s, created)
	autEvaluateScheduled(s, time.Now())
	if len(s.executions) != 2 {
		t.Fatalf("missing actual executions %+v", s.executions)
	}
	w := autListingCall(mux, "/api/v1/admin/workflow-executions?workflow_id=created")
	var out struct {
		Items      []autExecution   `json:"items"`
		TotalCount int              `json:"total_count"`
		Sort       []string         `json:"sort"`
		Filters    []dataListFilter `json:"applied_filters"`
	}
	json.Unmarshal(w.Body.Bytes(), &out)
	if w.Code != 200 || out.TotalCount != 1 || len(out.Items) != 1 || out.Items[0].WorkflowID != "created" || out.Items[0].Result == nil || *out.Items[0].Result != "SUCCEEDED" || len(out.Items[0].Actions) != 1 || out.Items[0].Actions[0].Outcome != "SUCCEEDED" || len(out.Sort) != 1 || out.Sort[0] != "-started_at" || len(out.Filters) != 1 {
		t.Fatalf("incorrect selected history %d %s", w.Code, w.Body)
	}
	read := autListingCall(mux, "/api/v1/admin/workflow-executions/"+out.Items[0].ID)
	if read.Code != 200 || !strings.Contains(read.Body.String(), `"result":"SUCCEEDED"`) {
		t.Fatalf("wrong selected read %s", read.Body)
	}
	again := autListingCall(mux, "/api/v1/admin/workflow-executions?workflow_id=created")
	if again.Body.String() != w.Body.String() {
		t.Fatal("history selector not stable")
	}
}
func TestAUTListPaginationFilterBindingAndCreatorAuthority(t *testing.T) {
	s, mux := autListingSetup(t)
	for _, name := range []string{"a", "b", "c"} {
		s.workflows[name] = autWorkflow{ID: name, Handle: name, Name: name, CreatedBy: "designer@test", Trigger: autTrigger{EventType: "record.created"}}
	}
	s.workflows["hidden"] = autWorkflow{ID: "hidden", Handle: "hidden", CreatedBy: "another@test"}
	w := autListingCall(mux, "/api/v1/admin/workflows?page_size=1&sort=handle")
	var out struct {
		Items      []autWorkflow `json:"items"`
		TotalCount int           `json:"total_count"`
		Next       string        `json:"next_page_token"`
	}
	json.Unmarshal(w.Body.Bytes(), &out)
	if w.Code != 200 || len(out.Items) != 1 || out.TotalCount != 3 || out.Items[0].ID != "a" || out.Next == "" {
		t.Fatalf("paging %s", w.Body)
	}
	next := autListingCall(mux, "/api/v1/admin/workflows?page_size=1&sort=handle&page_token="+url.QueryEscape(out.Next))
	json.Unmarshal(next.Body.Bytes(), &out)
	if next.Code != 200 || len(out.Items) != 1 || out.Items[0].ID != "b" {
		t.Fatalf("next page %s", next.Body)
	}
	changed := autListingCall(mux, "/api/v1/admin/workflows?page_size=2&sort=handle&page_token="+url.QueryEscape(out.Next))
	if changed.Code != 422 || !strings.Contains(changed.Body.String(), "INVALID_PAGE_TOKEN") {
		t.Fatalf("mismatched token %s", changed.Body)
	}
	denied := autListingCall(mux, "/api/v1/admin/workflows/hidden")
	if denied.Code != 403 {
		t.Fatalf("read outside creator authority %d", denied.Code)
	}
	filtered := autListingCall(mux, "/api/v1/admin/workflows?filter=handle:eq:b")
	json.Unmarshal(filtered.Body.Bytes(), &out)
	if filtered.Code != 200 || len(out.Items) != 1 || out.Items[0].ID != "b" {
		t.Fatalf("filter %s", filtered.Body)
	}
	bad := autListingCall(mux, "/api/v1/admin/workflows?page_size=0")
	if bad.Code != 422 || !strings.Contains(bad.Body.String(), `"parameter":"?page_size"`) || !strings.Contains(bad.Body.String(), `"field":""`) {
		t.Fatalf("wrong parameter envelope %s", bad.Body)
	}
}
func TestAUTExecutionScopeChangesInvalidateVisibility(t *testing.T) {
	s, mux := autListingSetup(t)
	account := s.users["designer@test"]
	account.DepartmentCodes = []string{"STREETS"}
	s.users["designer@test"] = account
	s.workflows["own"] = autWorkflow{ID: "own", CreatedBy: "designer@test"}
	s.namespaces["ns"] = cmpNamespace{ID: "ns", Slug: "city"}
	module := cmpModule{ID: "module", NamespaceID: "ns", Handle: "source", Permissions: map[string]map[string]any{"workflow_designer": {"create": false, "read": true, "update": false, "delete": false}}}
	s.modules[module.ID] = module
	s.records[module.ID] = map[string]cmpRecord{"record": {ID: "record", Values: map[string]any{"department_code": "STREETS"}}}
	kind, id, result := "source", "record", "SUCCEEDED"
	s.executions = []autExecution{{ID: "visible", WorkflowID: "own", ResourceType: &kind, ResourceID: &id, Result: &result, StartedAt: time.Now().UTC().Format(time.RFC3339Nano)}}
	w := autListingCall(mux, "/api/v1/admin/workflow-executions")
	if w.Code != 200 || !strings.Contains(w.Body.String(), `"execution_id":"visible"`) {
		t.Fatalf("authorized read %s", w.Body)
	}
	record := s.records[module.ID][id]
	record.Values = map[string]any{"department_code": "OTHER"}
	s.records[module.ID][id] = record
	hidden := autListingCall(mux, "/api/v1/admin/workflow-executions")
	if hidden.Code != 200 || strings.Contains(hidden.Body.String(), `"execution_id":"visible"`) {
		t.Fatalf("scope leak %s", hidden.Body)
	}
	denied := autListingCall(mux, "/api/v1/admin/workflow-executions/visible")
	if denied.Code != 403 {
		t.Fatalf("out-of-scope direct read %d", denied.Code)
	}
}
