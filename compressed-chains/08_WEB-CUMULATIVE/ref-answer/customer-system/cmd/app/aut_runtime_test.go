package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func autRuntimeTestState(t *testing.T) *state {
	t.Helper()
	t.Setenv("SEED_STAFF_PASSWORD", "")
	s := sysTestState(t)
	s.ensureState()
	s.users["designer@test"] = user{ID: "actor-id", Email: "designer@test", Active: true, ActorType: "staff"}
	s.roles["designer@test"] = map[string]bool{"workflow_designer": true}
	return s
}
func autTestActivate(s *state, item autWorkflow) {
	s.mu.Lock()
	defer s.mu.Unlock()
	autSelectLocked(s, item)
	version := item.Version
	item.Active = true
	item.ActiveVersion = &version
	item.Version++
	s.workflows[item.ID] = item
	s.saveLocked()
}
func TestAUTActualScheduleHTTPExecutionAndDurableDeduplication(t *testing.T) {
	s := autRuntimeTestState(t)
	var tokenCalls, targetCalls atomic.Int32
	var captured map[string]any
	var idem string
	token := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		tokenCalls.Add(1)
		r.ParseForm()
		if r.Form.Get("scope") != "workflow.execute" {
			jsonResponse(w, 400, map[string]string{"error": "INVALID_SCOPE"})
			return
		}
		if r.Form.Get("client_id") != "city-workflow" || r.Form.Get("client_secret") != "runtime-test-secret" {
			t.Error("wrong OAuth credentials")
		}
		jsonResponse(w, 200, map[string]any{"access_token": "real-test-token", "expires_in": 300})
	}))
	defer token.Close()
	target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		targetCalls.Add(1)
		if r.Header.Get("Authorization") != "Bearer real-test-token" {
			t.Error("missing bearer")
		}
		idem = r.Header.Get("Idempotency-Key")
		json.NewDecoder(r.Body).Decode(&captured)
		jsonResponse(w, 202, map[string]any{"accepted": true})
	}))
	defer target.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", token.URL)
	t.Setenv("WORKFLOW_API_BASE_URL", target.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "city-workflow")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "runtime-test-secret")
	due := time.Now().Add(-time.Hour).UTC().Format(time.RFC3339Nano)
	item := autWorkflow{ID: "scheduled", Handle: "scheduled", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "trigger", EventType: "schedule.due", Enabled: true, Schedule: map[string]any{"at": due}}, Actions: []map[string]any{{"kind": "HTTP_CALL", "path": "/accepted", "body": map[string]any{"text": `"actual effect"`}}}}
	autTestActivate(s, item)
	// A subsequent draft must not change the version selected for execution.
	changed := s.workflows[item.ID]
	changed.Actions = []map[string]any{{"kind": "HTTP_CALL", "path": "/wrong", "body": map[string]any{"text": `"draft effect"`}}}
	changed.Version++
	s.workflows[item.ID] = changed
	autEvaluateScheduled(s, time.Now())
	if targetCalls.Load() != 1 || tokenCalls.Load() != 1 || len(s.executions) != 1 {
		t.Fatalf("calls=%d/%d history=%d", targetCalls.Load(), tokenCalls.Load(), len(s.executions))
	}
	e := s.executions[0]
	if e.Result == nil || *e.Result != "SUCCEEDED" || e.WorkflowVersion != 1 || e.EndedAt == nil || len(e.Actions) != 1 || e.Actions[0].StatusCode == nil || *e.Actions[0].StatusCode != 202 {
		t.Fatalf("incomplete actual execution %+v", e)
	}
	if len(captured) != 3 || captured["action"] != "scheduled" || captured["request_id"] != idem || captured["payload"].(map[string]any)["text"] != "actual effect" {
		t.Fatalf("wrong external effect envelope %+v", captured)
	}
	encoded, _ := json.Marshal(e)
	if strings.Contains(string(encoded), "runtime-test-secret") || strings.Contains(string(encoded), "actual effect") {
		t.Fatal("history leaked a secret/message body")
	}
	s.saveLocked()
	restored := &state{dataPath: s.dataPath}
	restored.load()
	autEvaluateScheduled(restored, time.Now())
	if targetCalls.Load() != 1 || len(restored.executions) != 1 {
		t.Fatal("restart duplicated occurrence")
	}
}

func TestAUTActualSkippedScheduleAndOverlappingClaim(t *testing.T) {
	s := autRuntimeTestState(t)
	due := time.Now().Add(-time.Minute).UTC().Format(time.RFC3339Nano)
	item := autWorkflow{ID: "skip", Handle: "skip", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "trigger", EventType: "schedule.due", Enabled: true, Schedule: map[string]any{"at": due}}, Conditions: []map[string]any{{"left": "null", "operator": "EQ", "right": "1"}}, Actions: []map[string]any{{"kind": "HTTP_CALL", "path": "/must-not-call", "body": map[string]any{}}}}
	autTestActivate(s, item)
	var wg sync.WaitGroup
	for i := 0; i < 4; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); autEvaluateScheduled(s, time.Now()) }()
	}
	wg.Wait()
	if len(s.executions) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "SKIPPED" || len(s.executions[0].Actions) != 0 || s.executions[0].Conditions[0]["reason"] != "NULL_VALUE" {
		t.Fatalf("unexpected skip history %+v", s.executions)
	}
}

func TestAUTActualRecordTriggerCreatesRecordOnceAndPreservesSnapshot(t *testing.T) {
	s := autRuntimeTestState(t)
	s.namespaces["ns"] = cmpNamespace{ID: "ns", Slug: "city", Enabled: true}
	source := cmpModule{ID: "source-id", NamespaceID: "ns", Handle: "source", Fields: []map[string]any{{"handle": "text", "type": "TEXT", "active": true}}}
	target := cmpModule{ID: "target-id", NamespaceID: "ns", Handle: "target", Fields: []map[string]any{{"handle": "text", "type": "TEXT", "active": true}}}
	source.Permissions = map[string]map[string]any{"workflow_designer": {"create": false, "read": true, "update": false, "delete": false}}
	target.Permissions = map[string]map[string]any{"workflow_designer": {"create": true, "read": true, "update": true, "delete": true}}
	s.modules[source.ID] = source
	s.modules[target.ID] = target
	item := autWorkflow{ID: "copy", Handle: "copy", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "trigger", EventType: "record.created", Namespace: "city", Module: "source", Enabled: true}, Actions: []map[string]any{{"kind": "CREATE_RECORD", "namespace": "city", "module": "target", "values": map[string]any{"text": "record.text"}}}}
	autTestActivate(s, item)
	record := cmpRecord{ID: "source-record", ModuleID: source.ID, NamespaceID: "ns", Values: map[string]any{"text": "snapshot"}}
	s.mu.Lock()
	autQueueDomainEventLocked(s, source, record, "CREATED", "staff-origin")
	s.saveLocked()
	s.mu.Unlock()
	record.Values["text"] = "later"
	autProcessDomainEvents(s)
	autProcessDomainEvents(s)
	if len(s.executions) != 1 || len(s.records[target.ID]) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "SUCCEEDED" {
		t.Fatalf("missing actual event effect/history %+v", s.executions)
	}
	for _, created := range s.records[target.ID] {
		if created.Values["text"] != "snapshot" {
			t.Fatal("used mutable source instead of committed snapshot")
		}
	}
}

func TestAUTDeactivatedRunAsCannotExecuteAction(t *testing.T) {
	s := autRuntimeTestState(t)
	account := s.users["designer@test"]
	account.Active = false
	s.users["designer@test"] = account
	item := autWorkflow{ID: "no-authority", Handle: "no-authority", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "trigger", EventType: "schedule.due", Enabled: true}, Actions: []map[string]any{{"kind": "SEND_MAIL", "to": []any{`"x@test"`}, "subject": `"s"`, "body": `"b"`}}}
	autExecute(s, item, map[string]any{"now": time.Now()}, nil, nil)
	if len(s.executions) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "FAILED" || s.executions[0].Error == nil || *s.executions[0].Error != "RUN_AS_UNAVAILABLE" {
		t.Fatalf("inactive actor executed %+v", s.executions)
	}
}

func TestAUTInterruptedExecutionRecoveryDoesNotResumeEffects(t *testing.T) {
	s := autRuntimeTestState(t)
	s.executions = []autExecution{{ID: "interrupted", WorkflowID: "wf", StartedAt: time.Now().UTC().Format(time.RFC3339Nano), Actions: []autActionOutcome{{Position: 0, Kind: "HTTP_CALL", Attempts: 1}}}}
	s.saveLocked()
	restored := &state{dataPath: s.dataPath}
	restored.load()
	autRecoverInterrupted(restored)
	if restored.executions[0].Result == nil || *restored.executions[0].Result != "FAILED" || restored.executions[0].Error == nil || *restored.executions[0].Error != "INTERRUPTED" {
		t.Fatal("lost interrupted execution")
	}
	if len(restored.executions[0].Actions) != 1 || restored.executions[0].Actions[0].Outcome != "FAILED" || restored.executions[0].Actions[0].Reason == nil || *restored.executions[0].Actions[0].Reason != "INTERRUPTED" {
		t.Fatal("interrupted action missing sanitized outcome")
	}
}

// Optional real source-mock integration; never substitutes mocked assertions
// for the candidate's own persisted execution history.
func TestAUTActualExternalCustomerMockWorkflow(t *testing.T) {
	base := os.Getenv("AUT_EXTERNAL_MOCK_URL")
	if base == "" {
		t.Skip("external customer mock not requested")
	}
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", base+"/workflow/oauth/token")
	t.Setenv("WORKFLOW_API_BASE_URL", base)
	t.Setenv("WORKFLOW_CLIENT_ID", "workflow-client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "runtime-configured-test-secret")
	s := autRuntimeTestState(t)
	item := autWorkflow{ID: "external", Handle: "external-workflow", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "external-trigger", EventType: "schedule.due", Enabled: true, Schedule: map[string]any{"at": time.Now().Add(-time.Minute).UTC().Format(time.RFC3339Nano)}}, Actions: []map[string]any{{"kind": "HTTP_CALL", "path": "/api/v1/actions/accepted", "body": map[string]any{"case_id": `"actual-candidate-case"`, "change_kind": `"CREATED"`}}}}
	autTestActivate(s, item)
	autEvaluateScheduled(s, time.Now())
	if len(s.executions) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "SUCCEEDED" || len(s.executions[0].Actions) != 1 || s.executions[0].Actions[0].StatusCode == nil || *s.executions[0].Actions[0].StatusCode != 200 {
		t.Fatalf("actual external action failed: %+v", s.executions)
	}
	s.saveLocked()
	restored := &state{dataPath: s.dataPath}
	restored.load()
	if len(restored.executions) != 1 || restored.executions[0].ID != s.executions[0].ID {
		t.Fatal("external action history was not candidate-owned durable state")
	}
}

func TestAUTHTTPRefreshRetryPreservesIdempotencyAndCountsTargetRequests(t *testing.T) {
	s := autRuntimeTestState(t)
	var tokens, targets atomic.Int32
	var ids []string
	token := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		n := tokens.Add(1)
		jsonResponse(w, 200, map[string]any{"access_token": "token-" + strconv.Itoa(int(n)), "expires_in": 300})
	}))
	defer token.Close()
	target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		n := targets.Add(1)
		ids = append(ids, r.Header.Get("Idempotency-Key"))
		if n == 1 {
			jsonResponse(w, 401, map[string]string{"error": "INVALID_TOKEN"})
			return
		}
		if r.Header.Get("Authorization") != "Bearer token-2" {
			t.Error("did not use refreshed token")
		}
		if n == 2 {
			jsonResponse(w, 503, map[string]string{"error": "TEMPORARILY_UNAVAILABLE"})
			return
		}
		jsonResponse(w, 202, map[string]string{"accepted": "yes"})
	}))
	defer target.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", token.URL)
	t.Setenv("WORKFLOW_API_BASE_URL", target.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "workflow")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "configured")
	item := autWorkflow{Handle: "effect", RunAs: "designer@test"}
	action := map[string]any{"kind": "HTTP_CALL", "path": "/effect", "body": map[string]any{}}
	outcome := autHTTPAction(s, item, "execution-id", 0, action, map[string]any{})
	if outcome.Outcome != "SUCCEEDED" || outcome.Attempts != 3 || tokens.Load() != 2 || targets.Load() != 3 || outcome.TokenAcquisition == nil || *outcome.TokenAcquisition != "ACQUIRED" {
		t.Fatalf("wrong retry accounting %+v", outcome)
	}
	if len(ids) != 3 || ids[0] == "" || ids[0] != ids[1] || ids[0] != ids[2] {
		t.Fatal("changed idempotency across refresh/retry")
	}
	reused := autHTTPAction(s, item, "second-execution", 0, action, map[string]any{})
	if reused.Outcome != "SUCCEEDED" || reused.TokenAcquisition == nil || *reused.TokenAcquisition != "REUSED" || tokens.Load() != 2 {
		t.Fatalf("unexpired token not reused: %+v", reused)
	}
}

func TestAUTOneShotAndRecurringScheduleValidationAndCoalescing(t *testing.T) {
	for _, schedule := range []map[string]any{{"at": "not-an-instant"}, {"every_seconds": float64(59)}, {"every_seconds": float64(60.5)}, {"at": "2026-01-01T00:00:00Z", "every_seconds": float64(60)}} {
		if autScheduleError(autTrigger{EventType: "schedule.due", Schedule: schedule}) == "" {
			t.Errorf("accepted invalid schedule %+v", schedule)
		}
	}
	s := autRuntimeTestState(t)
	anchor := time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)
	item := autWorkflow{ID: "interval", Handle: "interval", Version: 1, RunAs: "designer@test", Trigger: autTrigger{ID: "trigger", EventType: "schedule.due", Enabled: true, Schedule: map[string]any{"every_seconds": float64(60), "starts_at": anchor.Format(time.RFC3339Nano)}}, Conditions: []map[string]any{{"left": "event.occurred_at", "operator": "EQ", "right": `instant("2026-01-01T00:01:00Z")`}}, Actions: []map[string]any{}}
	autTestActivate(s, item)
	now := anchor.Add(5*time.Minute + 30*time.Second)
	autEvaluateScheduled(s, now)
	if len(s.executions) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "SUCCEEDED" || s.values["aut.next.interval"] != "2026-01-01T00:06:00Z" {
		t.Fatalf("coalescing failed %+v", s.executions)
	}
	autEvaluateScheduled(s, now)
	if len(s.executions) != 1 {
		t.Fatal("replayed missed occurrences")
	}
}

func TestAUTInvocationCycleChecksAllEnabledDefinitions(t *testing.T) {
	s := autRuntimeTestState(t)
	self := autWorkflow{ID: "self", Trigger: autTrigger{EventType: "record.updated", Enabled: true, Namespace: "city", Module: "source"}, Actions: []map[string]any{{"kind": "SET_FIELD", "field": "text", "value": `"x"`}}}
	if field := autInvocationCycleLocked(s, self, false); field != "/actions/0" {
		t.Fatalf("missed self cycle %s", field)
	}
	a := autWorkflow{ID: "a", Trigger: autTrigger{EventType: "record.created", Enabled: true, Namespace: "city", Module: "source"}, Actions: []map[string]any{{"kind": "CREATE_RECORD", "namespace": "city", "module": "target"}}}
	s.workflows[a.ID] = a
	b := autWorkflow{ID: "b", Trigger: autTrigger{EventType: "record.created", Enabled: true, Namespace: "city", Module: "target"}, Actions: []map[string]any{{"kind": "CREATE_RECORD", "namespace": "city", "module": "source"}}}
	if field := autInvocationCycleLocked(s, b, false); field != "/actions/0" {
		t.Fatalf("missed mutual cycle %s", field)
	}
	b.Trigger.Enabled = false
	if field := autInvocationCycleLocked(s, b, false); field != "" {
		t.Fatalf("disabled trigger rejected %s", field)
	}
}
