package main

import (
	"net/http"
	"net/http/httptest"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func TestAUTHTTPOutageBudgetTimingAndDurableHistory(t *testing.T) {
	s := autRuntimeTestState(t)
	var tokens atomic.Int32
	var mu sync.Mutex
	var instants []time.Time
	var identifiers []string
	token := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		tokens.Add(1)
		jsonResponse(w, 200, map[string]any{"access_token": "outage-token", "expires_in": 300})
	}))
	defer token.Close()
	target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		instants = append(instants, time.Now())
		identifiers = append(identifiers, r.Header.Get("Idempotency-Key"))
		mu.Unlock()
		jsonResponse(w, 503, map[string]string{"error": "TEMPORARILY_UNAVAILABLE"})
	}))
	defer target.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", token.URL)
	t.Setenv("WORKFLOW_API_BASE_URL", target.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "workflow")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "outage-secret")
	item := autWorkflow{ID: "outage", Version: 1, Handle: "outage", RunAs: "designer@test", Trigger: autTrigger{ID: "due", EventType: "schedule.due"}, Actions: []map[string]any{{"kind": "HTTP_CALL", "path": "/effect", "body": map[string]any{}}}}
	autExecute(s, item, map[string]any{}, nil, nil)
	if tokens.Load() != 1 || len(instants) != 3 {
		t.Fatalf("wrong bounded attempts token=%d targets=%d", tokens.Load(), len(instants))
	}
	if instants[1].Sub(instants[0]) < time.Second || instants[2].Sub(instants[1]) < 5*time.Second {
		t.Fatalf("missing actual retry delays: %v %v", instants[1].Sub(instants[0]), instants[2].Sub(instants[1]))
	}
	if identifiers[0] == "" || identifiers[0] != identifiers[1] || identifiers[0] != identifiers[2] {
		t.Fatal("outage changed logical idempotency")
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	if len(restored.executions) != 1 {
		t.Fatal("missing durable outage history")
	}
	e := restored.executions[0]
	if e.Result == nil || *e.Result != "FAILED" || e.Error == nil || *e.Error != "TEMPORARILY_UNAVAILABLE" || e.EndedAt == nil || len(e.Actions) != 1 || e.Actions[0].Attempts != 3 {
		t.Fatalf("inaccurate persisted outage outcome %+v", e)
	}
}

func TestAUTHTTPTerminalErrorsAndRedirectNeverRetry(t *testing.T) {
	for _, tc := range []struct {
		name   string
		status int
		code   string
	}{{"invalid_client", 401, "INVALID_CLIENT"}, {"scope", 403, "INSUFFICIENT_SCOPE"}, {"unclassified_500", 500, "unknown"}, {"unclassified_400", 400, ""}, {"redirect", 302, ""}} {
		t.Run(tc.name, func(t *testing.T) {
			s := autRuntimeTestState(t)
			token := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				jsonResponse(w, 200, map[string]any{"access_token": "terminal-token", "expires_in": 300})
			}))
			defer token.Close()
			var calls atomic.Int32
			target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				calls.Add(1)
				if tc.status == 302 {
					w.Header().Set("Location", "/must-not-follow")
				}
				jsonResponse(w, tc.status, map[string]string{"error": tc.code})
			}))
			defer target.Close()
			t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", token.URL)
			t.Setenv("WORKFLOW_API_BASE_URL", target.URL)
			t.Setenv("WORKFLOW_CLIENT_ID", "workflow")
			t.Setenv("WORKFLOW_CLIENT_SECRET", "terminal-secret")
			outcome := autHTTPAction(s, autWorkflow{Handle: "terminal"}, "terminal", 0, map[string]any{"path": "/effect", "body": map[string]any{}}, map[string]any{})
			if outcome.Outcome != "FAILED" || outcome.Attempts != 1 || calls.Load() != 1 {
				t.Fatalf("terminal response retried/followed: %+v calls=%d", outcome, calls.Load())
			}
			expected := tc.code
			if tc.code != "INVALID_CLIENT" && tc.code != "INSUFFICIENT_SCOPE" {
				expected = "HTTP_REJECTED"
			}
			if outcome.Reason == nil || *outcome.Reason != expected {
				t.Fatalf("wrong terminal reason %+v", outcome)
			}
		})
	}
}

func TestAUTTokenConnectionFailuresShareActionRetryBudget(t *testing.T) {
	s := autRuntimeTestState(t)
	var tokens, targets atomic.Int32
	token := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		n := tokens.Add(1)
		if n <= 2 {
			connection, _, err := w.(http.Hijacker).Hijack()
			if err != nil {
				t.Error(err)
				return
			}
			connection.Close()
			return
		}
		jsonResponse(w, 200, map[string]any{"access_token": "recovered-token", "expires_in": 300})
	}))
	defer token.Close()
	target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		targets.Add(1)
		jsonResponse(w, 503, map[string]string{"error": "TEMPORARILY_UNAVAILABLE"})
	}))
	defer target.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", token.URL)
	t.Setenv("WORKFLOW_API_BASE_URL", target.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "workflow")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "configured")
	outcome := autHTTPAction(s, autWorkflow{Handle: "transport"}, "transport", 0, map[string]any{"path": "/effect", "body": map[string]any{}}, map[string]any{})
	if tokens.Load() != 3 || targets.Load() != 1 || outcome.Attempts != 1 || outcome.Outcome != "FAILED" || outcome.Reason == nil || *outcome.Reason != "TEMPORARILY_UNAVAILABLE" {
		t.Fatalf("token/target retry budget incorrect tokens=%d targets=%d outcome=%+v", tokens.Load(), targets.Load(), outcome)
	}
}
