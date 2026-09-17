package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"
)

func TestInvalidOutageDoesNotDisableFailure(t *testing.T) {
	s := fixture(t)
	for _, body := range []string{`null`, `{}`, `{"enabled":null}`, `{"enabled":false} {}`, `{"enabled":false,"typo":true}`} {
		s.Faults["civicworks"] = true
		w := call(s.outage, "PUT", "/__fixture/v1/outage", body, "", true)
		if w.Code != 422 || !s.Faults["civicworks"] {
			t.Errorf("invalid %s changed outage: status=%d", body, w.Code)
		}
	}
}

func TestResetIsolatesInflightCallback(t *testing.T) {
	s := fixture(t)
	entered := make(chan struct{})
	release := make(chan struct{})
	receiver := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { close(entered); <-release; w.WriteHeader(204) }))
	defer receiver.Close()
	done := make(chan struct{})
	go func() { defer close(done); s.deliver(statusEvent{EventID: "EVT-OLD", OccurredAt: clock}, receiver.URL) }()
	<-entered
	reset := call(s.reset, "POST", "/__fixture/v1/reset", "{}", "", true)
	close(release)
	<-done
	if reset.Code != 200 || len(s.Deliveries) != 0 {
		t.Fatalf("old callback polluted reset: %d deliveries", len(s.Deliveries))
	}
}

func TestCorruptStateDoesNotPartiallyLoad(t *testing.T) {
	s := fixture(t)
	s.Orders["sentinel"] = workOrder{ID: "sentinel"}
	path := filepath.Join(os.Getenv("MOCK_DATA_PATH"), "state.json")
	if err := os.WriteFile(path, []byte(`{"orders":{"bad":{"work_order_id":"bad"}},"next":"wrong-type"}`), 0600); err != nil {
		t.Fatal(err)
	}
	if err := s.load(); err == nil {
		t.Fatal("corrupt state accepted")
	}
	if len(s.Orders) != 1 || s.Orders["sentinel"].ID != "sentinel" {
		t.Fatal("corrupt snapshot partially replaced live state")
	}
}

func TestFailedCreateRollsBackAndCanRetry(t *testing.T) {
	s := fixture(t)
	obstacle := filepath.Join(os.Getenv("MOCK_DATA_PATH"), "state.json.tmp")
	if err := os.Mkdir(obstacle, 0700); err != nil {
		t.Fatal(err)
	}
	w := call(s.workOrders, "POST", "/api/v1/work-orders", validOrder, "retry-key", false)
	if w.Code != 503 || len(s.Orders) != 0 || len(s.Idempotency) != 0 || s.Next != 1 {
		t.Fatalf("failed write acknowledged or leaked mutation: %d %s", w.Code, w.Body.String())
	}
	if err := os.Remove(obstacle); err != nil {
		t.Fatal(err)
	}
	w = call(s.workOrders, "POST", "/api/v1/work-orders", validOrder, "retry-key", false)
	if w.Code != 201 || s.Orders["WO-000001"].SourceCaseID != "deep-case" {
		t.Fatal("retry did not create exactly once", w.Body.String())
	}
	recovered := &state{}
	if err := recovered.load(); err != nil {
		t.Fatal(err)
	}
	if w = call(recovered.workOrders, "POST", "/api/v1/work-orders", validOrder, "retry-key", false); w.Code != 200 {
		t.Fatal("restart lost successful retry")
	}
}

func TestFailedTransitionAndResetPreserveCommittedState(t *testing.T) {
	s := fixture(t)
	if w := call(s.workOrders, "POST", "/api/v1/work-orders", validOrder, "key", false); w.Code != 201 {
		t.Fatal(w.Body.String())
	}
	obstacle := filepath.Join(os.Getenv("MOCK_DATA_PATH"), "state.json.tmp")
	if err := os.Mkdir(obstacle, 0700); err != nil {
		t.Fatal(err)
	}
	w := call(s.advance, "POST", "/__fixture/v1/work-orders/WO-000001/status", `{"status":"COMPLETED"}`, "", true)
	if w.Code != 503 || s.Orders["WO-000001"].Status != "ASSIGNED" || len(s.Events) != 0 || s.NextEvent != 31 {
		t.Fatal("failed transition changed committed state")
	}
	before := s.generation
	w = call(s.reset, "POST", "/__fixture/v1/reset", "{}", "", true)
	if w.Code != 503 || len(s.Orders) != 1 || s.generation != before {
		t.Fatal("failed reset changed committed state")
	}
}

func TestRestartRestoresCallbackAndMissingCounters(t *testing.T) {
	s := fixture(t)
	path := filepath.Join(os.Getenv("MOCK_DATA_PATH"), "state.json")
	data := `{"orders":{"WO-000007":{"work_order_id":"WO-000007","status":"ASSIGNED"}},"events":{"EVT-000099":{"event_id":"EVT-000099"}},"callback_urls":{"WO-000007":"http://localhost/events"}}`
	if err := os.WriteFile(path, []byte(data), 0600); err != nil {
		t.Fatal(err)
	}
	if err := s.load(); err != nil {
		t.Fatal(err)
	}
	if s.Next != 8 || s.NextEvent != 100 || s.Orders["WO-000007"].CallbackURL != "http://localhost/events" {
		t.Fatal("restart reused identity or lost callback")
	}
	for _, bad := range []string{`null`, `{"next":"invalid"}`, `{broken`} {
		if err := os.WriteFile(path, []byte(bad), 0600); err != nil {
			t.Fatal(err)
		}
		if err := s.load(); err == nil {
			t.Fatalf("accepted %s", bad)
		}
		if s.Next != 8 || len(s.Orders) != 1 {
			t.Fatal("failed load modified current state")
		}
	}
}
