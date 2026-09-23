package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strconv"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func TestWorkflowActionUsesOAuthTokenAndStableKey(t *testing.T) {
	requests := 0
	mux := http.NewServeMux()
	mux.HandleFunc("/token", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			t.Errorf("token method %s", r.Method)
		}
		id, secret, ok := r.BasicAuth()
		if !ok || id != "client" || secret != "secret" {
			t.Error("missing client credentials")
		}
		if err := r.ParseForm(); err != nil || r.Form.Get("grant_type") != "client_credentials" || r.Form.Get("scope") != "workflow.execute" {
			t.Errorf("token form: %v", r.Form)
		}
		jsonResponse(w, 200, map[string]any{"access_token": "issued-token", "expires_in": 3600})
	})
	mux.HandleFunc("/api/v1/actions/accepted", func(w http.ResponseWriter, r *http.Request) {
		requests++
		if r.Header.Get("Authorization") != "Bearer issued-token" {
			t.Error("target did not receive issued token")
		}
		if r.Header.Get("Idempotency-Key") != "execution-1-0" {
			t.Error("unstable action key")
		}
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Fatal(err)
		}
		if len(body) != 3 || body["action"] != "dispatch" || body["request_id"] != "execution-1-0" {
			t.Errorf("unexpected body %v", body)
		}
		if _, ok := body["payload"].(map[string]any); !ok {
			t.Errorf("missing payload: %v", body)
		}
		jsonResponse(w, 200, map[string]string{"status": "accepted"})
	})
	srv := httptest.NewServer(mux)
	defer srv.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", srv.URL+"/token")
	t.Setenv("WORKFLOW_API_BASE_URL", srv.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "secret")
	t.Setenv("WORKFLOW_API_TOKEN", "fixture-token-must-not-be-used")
	status, err := workflowAction(context.Background(), "dispatch", "execution-1")
	if err != nil || status != 200 || requests != 1 {
		t.Fatalf("status=%d requests=%d err=%v", status, requests, err)
	}
}

func TestDueReminderIsClaimedOnce(t *testing.T) {
	var sends atomic.Int32
	mail := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Idempotency-Key") != "reminder-due-1" {
			t.Error("missing stable mail key")
		}
		sends.Add(1)
		jsonResponse(w, 201, map[string]string{"status": "accepted"})
	}))
	defer mail.Close()
	t.Setenv("MAIL_API_BASE_URL", mail.URL)
	t.Setenv("MAIL_API_TOKEN", "test-token")
	s := &state{dataPath: t.TempDir(), values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}, workflows: map[string]workflowRecord{}, reminders: []map[string]string{{"id": "due-1", "due_at": "2026-09-01T00:00:00Z", "channel": "EMAIL", "status": "SCHEDULED"}}}
	now := autNow().Add(time.Hour)
	var wg sync.WaitGroup
	for i := 0; i < 2; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); processDueReminders(context.Background(), s, now) }()
	}
	wg.Wait()
	processDueReminders(context.Background(), s, now)
	if sends.Load() != 1 || s.reminders[0]["status"] != "DELIVERED" {
		t.Fatalf("sends=%d reminder=%v", sends.Load(), s.reminders[0])
	}
	reloaded := &state{dataPath: s.dataPath}
	reloaded.load()
	processDueReminders(context.Background(), reloaded, now)
	if sends.Load() != 1 {
		t.Fatalf("restart replayed delivered reminder: %d", sends.Load())
	}
}

func TestAutomationBoundaryOnlyExposesEventTypes(t *testing.T) {
	t.Setenv("SCHEDULER_TICK_SECONDS", "60")
	s := &state{dataPath: t.TempDir(), values: map[string]string{}, roles: map[string]map[string]bool{"designer@example.test": {"workflow_designer": true}}, sessions: map[string]string{"designer-session": "designer@example.test"}, users: map[string]user{}, attachments: map[string]attachment{}, workflows: map[string]workflowRecord{}}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	call := func(path, session string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, path, nil)
		if session != "" {
			r.Header.Set("X-Session", session)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	if w := call("/api/automation/event-types", ""); w.Code != 401 {
		t.Fatalf("anonymous event types: %d", w.Code)
	}
	if w := call("/api/automation/event-types", "designer-session"); w.Code != 200 {
		t.Fatalf("designer event types: %d", w.Code)
	}
	if w := call("/api/automation/workflows", "designer-session"); w.Code != 404 {
		t.Fatalf("unexpected automation route: %d", w.Code)
	}
}

func TestWorkflowActionDoesNotFollowCrossOriginRedirect(t *testing.T) {
	leaked := false
	other := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { leaked = r.Header.Get("Authorization") != "" }))
	defer other.Close()
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/token" {
			jsonResponse(w, 200, map[string]string{"access_token": "issued-token"})
			return
		}
		http.Redirect(w, r, other.URL, http.StatusTemporaryRedirect)
	}))
	defer srv.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", srv.URL+"/token")
	t.Setenv("WORKFLOW_API_BASE_URL", srv.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "secret")
	status, err := workflowAction(context.Background(), "dispatch", "execution-2")
	if err == nil || status != http.StatusTemporaryRedirect || leaked {
		t.Fatalf("redirect status=%d err=%v leaked=%v", status, err, leaked)
	}
}

func TestWorkflowTokenReuseExpiryAndInvalidToken(t *testing.T) {
	var acquisitions, targets atomic.Int32
	var reject atomic.Bool
	mux := http.NewServeMux()
	mux.HandleFunc("/token", func(w http.ResponseWriter, r *http.Request) {
		n := acquisitions.Add(1)
		jsonResponse(w, 200, map[string]any{"access_token": "token-" + strconv.Itoa(int(n)), "expires_in": 3600})
	})
	mux.HandleFunc("/api/v1/actions/accepted", func(w http.ResponseWriter, r *http.Request) {
		targets.Add(1)
		if reject.Swap(false) {
			jsonResponse(w, 401, map[string]string{"error": "INVALID_TOKEN"})
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "accepted"})
	})
	srv := httptest.NewServer(mux)
	defer srv.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", srv.URL+"/token")
	t.Setenv("WORKFLOW_API_BASE_URL", srv.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "secret")
	for i := 0; i < 2; i++ {
		status, acquisition, err := workflowActionDetailed(context.Background(), "dispatch", "reuse-"+strconv.Itoa(i))
		if err != nil || status != 200 || acquisition != []string{"ACQUIRED", "REUSED"}[i] {
			t.Fatalf("call %d: status=%d acquisition=%s err=%v", i, status, acquisition, err)
		}
	}
	if acquisitions.Load() != 1 {
		t.Fatalf("cached token fetched %d times", acquisitions.Load())
	}
	reject.Store(true)
	status, acquisition, err := workflowActionDetailed(context.Background(), "dispatch", "refresh")
	if err != nil || status != 200 || acquisition != "ACQUIRED" || acquisitions.Load() != 2 || targets.Load() != 4 {
		t.Fatalf("refresh: status=%d acquisition=%s fetches=%d targets=%d err=%v", status, acquisition, acquisitions.Load(), targets.Load(), err)
	}
	workflowTokens.Lock()
	workflowTokens.expiresAt = time.Now().Add(-time.Second)
	workflowTokens.Unlock()
	_, acquisition, err = workflowActionDetailed(context.Background(), "dispatch", "expired")
	if err != nil || acquisition != "ACQUIRED" || acquisitions.Load() != 3 {
		t.Fatalf("expiry: acquisition=%s fetches=%d err=%v", acquisition, acquisitions.Load(), err)
	}
}

func TestWorkflowSecondInvalidTokenIsTerminal(t *testing.T) {
	var acquisitions, targets atomic.Int32
	mux := http.NewServeMux()
	mux.HandleFunc("/token", func(w http.ResponseWriter, r *http.Request) {
		acquisitions.Add(1)
		jsonResponse(w, 200, map[string]any{"access_token": "rejected", "expires_in": 3600})
	})
	mux.HandleFunc("/api/v1/actions/accepted", func(w http.ResponseWriter, r *http.Request) {
		targets.Add(1)
		jsonResponse(w, 401, map[string]string{"error": "INVALID_TOKEN"})
	})
	srv := httptest.NewServer(mux)
	defer srv.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", srv.URL+"/token")
	t.Setenv("WORKFLOW_API_BASE_URL", srv.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "secret")
	status, acquisition, err := workflowActionDetailed(context.Background(), "dispatch", "terminal")
	if err == nil || status != 401 || acquisition != "ACQUIRED" || acquisitions.Load() != 2 || targets.Load() != 2 {
		t.Fatalf("status=%d acquisition=%s fetches=%d targets=%d err=%v", status, acquisition, acquisitions.Load(), targets.Load(), err)
	}
}

func TestWorkflowRefreshFailureDoesNotSendAnotherTargetRequest(t *testing.T) {
	var acquisitions, targets atomic.Int32
	mux := http.NewServeMux()
	mux.HandleFunc("/token", func(w http.ResponseWriter, r *http.Request) {
		if acquisitions.Add(1) == 1 {
			jsonResponse(w, 200, map[string]any{"access_token": "revoked", "expires_in": 3600})
			return
		}
		jsonResponse(w, 401, map[string]string{"error": "INVALID_CLIENT"})
	})
	mux.HandleFunc("/api/v1/actions/accepted", func(w http.ResponseWriter, r *http.Request) {
		targets.Add(1)
		jsonResponse(w, 401, map[string]string{"error": "INVALID_TOKEN"})
	})
	srv := httptest.NewServer(mux)
	defer srv.Close()
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", srv.URL+"/token")
	t.Setenv("WORKFLOW_API_BASE_URL", srv.URL)
	t.Setenv("WORKFLOW_CLIENT_ID", "client")
	t.Setenv("WORKFLOW_CLIENT_SECRET", "secret")
	status, acquisition, err := workflowActionDetailed(context.Background(), "dispatch", "revoked")
	if err == nil || status != 401 || acquisition != "FAILED" || targets.Load() != 1 || acquisitions.Load() != 2 {
		t.Fatalf("status=%d acquisition=%s targets=%d fetches=%d err=%v", status, acquisition, targets.Load(), acquisitions.Load(), err)
	}
}
