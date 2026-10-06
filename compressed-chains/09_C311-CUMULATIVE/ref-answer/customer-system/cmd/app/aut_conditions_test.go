package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestAUTExpressionAndConditionSemantics(t *testing.T) {
	ctx := map[string]any{"record.text": "Hello", "record.count": float64(2), "now": time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)}
	for _, tc := range []struct {
		expr   string
		want   any
		reason string
	}{
		{`1-2-3`, float64(-4), ""}, {`1-(2-3)`, float64(2), ""}, {`-2 + 3`, float64(1), ""},
		{`concat(lower(record.text), ":", record.count, null)`, "hello:2", ""},
		{`upper("éaZ")`, "éAZ", ""}, {`coalesce(record.absent, "default")`, "default", ""},
		{`record.absent + 1`, nil, "NULL_VALUE"}, {`instant("no")`, nil, "INVALID_INSTANT"},
		{`os.getenv("WORKFLOW_CLIENT_SECRET")`, nil, "TYPE_MISMATCH"},
		{`1 + "text"`, nil, "TYPE_MISMATCH"}, {`"bad\n"`, nil, "TYPE_MISMATCH"},
	} {
		value, reason := autExpression(tc.expr, ctx)
		if reason != tc.reason || (reason == "" && value != tc.want) {
			t.Errorf("%s => %v/%s; want %v/%s", tc.expr, value, reason, tc.want, tc.reason)
		}
	}
	for _, tc := range []struct {
		left, op string
		right    any
		holds    bool
		reason   string
	}{
		{"record.count", "GTE", "2", true, ""}, {"record.count", "LT", "2", false, ""},
		{"record.text", "CONTAINS", `"ell"`, true, ""},
		{"record.count", "IN", []any{"1", "2"}, true, ""},
		{"record.absent", "IS_NOT_SET", nil, true, ""},
		{"record.absent", "EQ", "null", false, "NULL_VALUE"},
		{"record.count", "EQ", `"2"`, false, "TYPE_MISMATCH"},
		{"now", "EQ", `instant("2026-01-01T01:00:00+01:00")`, true, ""},
	} {
		holds, reason := autCondition(map[string]any{"left": tc.left, "operator": tc.op, "right": tc.right}, ctx)
		if holds != tc.holds || reason != tc.reason {
			t.Errorf("%+v => %t/%s", tc, holds, reason)
		}
	}
}

func TestAUTDryRunEvaluatesCallerBoundEventWithoutEffects(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["designer@test"] = user{Email: "designer@test", Active: true, ActorType: "staff"}
	s.roles["designer@test"] = map[string]bool{"workflow_designer": true}
	s.sessions["session"] = "designer@test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	item := autWorkflow{ID: "workflow", Trigger: autTrigger{EventType: "record.created", Module: "source"}, Conditions: []map[string]any{{"left": "event.actor", "operator": "EQ", "right": `"designer@test"`}, {"left": "record.count", "operator": "GTE", "right": "2"}}, Actions: []map[string]any{{"kind": "HTTP_CALL", "path": "/must-not-call"}}}
	s.workflows[item.ID] = item
	mux := http.NewServeMux()
	registerAUT(s, mux)
	call := func(body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", "/api/v1/admin/workflows/workflow/test", bytes.NewBufferString(body))
		r.Header.Set("X-Session", "session")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, tc := range []struct {
		body    string
		status  int
		run     bool
		actions int
	}{
		{`{"event":{"change_kind":"CREATED","resource_id":"r","record":{"count":3}}}`, 200, true, 1},
		{`{"event":{"change_kind":"CREATED","resource_id":"r","record":{"count":1}}}`, 200, false, 0},
		{`{"event":{"change_kind":"CREATED","resource_id":"r","record":{}}}`, 200, false, 0},
		{`{"event":{"change_kind":"UPDATED","resource_id":"r","record":{}}}`, 422, false, 0},
		{`{"event":{"change_kind":"CREATED","resource_id":"r","record":{},"actor":"admin"}}`, 422, false, 0},
	} {
		w := call(tc.body)
		if w.Code != tc.status {
			t.Fatalf("%s: %d %s", tc.body, w.Code, w.Body)
		}
		if tc.status == 200 {
			var out struct {
				WouldRun bool             `json:"would_run"`
				Actions  []map[string]any `json:"actions"`
			}
			json.Unmarshal(w.Body.Bytes(), &out)
			if out.WouldRun != tc.run || len(out.Actions) != tc.actions {
				t.Errorf("incorrect dry run %s", w.Body)
			}
		}
	}
	if len(s.executions) != 0 || len(s.records) != 0 {
		t.Fatal("dry run produced side effects")
	}
}

func TestAUTRejectsUnsafeOrMalformedConditionDefinitions(t *testing.T) {
	for _, expr := range []string{`os.getenv("WORKFLOW_CLIENT_SECRET")`, `record.x + evil()`, `now; shell()`, `concat()`, `lower("x", "y")`, `record.x.more`, `1 +`, `"bad\n"`} {
		if autExpressionSyntax(expr) {
			t.Errorf("accepted forbidden expression %s", expr)
		}
	}
	for _, expr := range []string{`record.x + 1`, `concat(record.x, "suffix")`, `lower("HELLO")`, `coalesce(record.absent, "value")`, `add_seconds(now, -2)`} {
		if !autExpressionSyntax(expr) {
			t.Errorf("rejected valid expression %s", expr)
		}
	}
	if field := autConditionDefinitions([]map[string]any{{"left": "event.actor", "operator": "IS_SET", "right": "null"}}); field != "/conditions/0/right" {
		t.Fatalf("unexpected field %s", field)
	}
	if field := autConditionDefinitions([]map[string]any{{"left": "1", "operator": "UNKNOWN", "right": "2"}}); field != "/conditions/0/operator" {
		t.Fatalf("unexpected field %s", field)
	}
}
