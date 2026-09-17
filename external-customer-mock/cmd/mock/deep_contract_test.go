package main

import (
	"encoding/csv"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
)

func TestOpen311RejectsMissingAndNonStringFields(t *testing.T) {
	s := fixture(t)
	for _, body := range []string{`null`, `{}`, `{"service_code":"TREE"}`, `{"service_code":null,"description":"branch"}`, `{"service_code":12,"description":"branch"}`, `{"service_code":"TREE","description":{}}`} {
		w := call(s.open311Requests, "POST", "/open311/v2/requests", body, "", false)
		if w.Code != 422 {
			t.Errorf("%s: %d", body, w.Code)
		}
	}
	if len(s.Open311) != 0 {
		t.Fatal("invalid input changed state")
	}
	if w := call(s.open311Requests, "POST", "/open311/v2/requests", `{"service_code":"TREE","description":"branch"}`, "", false); w.Code != 201 {
		t.Fatal(w.Body.String())
	}
}

func TestExportCSVRoundTrip(t *testing.T) {
	s := fixture(t)
	source := "case,\"quoted\"\nsecond line"
	s.Orders["WO-000001"] = workOrder{ID: "WO-000001", SourceCaseID: source, Status: "ASSIGNED"}
	w := call(s.exportWorkOrders, "GET", "/export/v1/work-orders?format=csv", "", "", false)
	rows, err := csv.NewReader(w.Body).ReadAll()
	if err != nil || len(rows) != 2 || rows[1][1] != source {
		t.Fatalf("CSV corrupt: %v %v", rows, err)
	}
}

const validOrder = `{"source_case_id":"deep-case","service_request_number":"SR-DEEP","service_type":"TREE","summary":"branch","department_code":"PARKS"}`

func fixture(t *testing.T) *state {
	t.Helper()
	t.Setenv("MOCK_DATA_PATH", t.TempDir())
	s := &state{}
	s.load()
	return s
}

func call(handler http.HandlerFunc, method, path, body, key string, control bool) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	token := consumerToken
	if control {
		token = controlToken
	}
	r.Header.Set("Authorization", "Bearer "+token)
	r.Header.Set("X-Benchmark-Run-Id", runID)
	r.Header.Set("Content-Type", "application/json")
	if key != "" {
		r.Header.Set("Idempotency-Key", key)
	}
	w := httptest.NewRecorder()
	handler(w, r)
	return w
}

func TestReadCannotResetOrMutateFixture(t *testing.T) {
	s := fixture(t)
	if w := call(s.workOrders, "POST", "/api/v1/work-orders", validOrder, "one", false); w.Code != 201 {
		t.Fatal(w.Body.String())
	}
	for _, test := range []struct {
		handler    http.HandlerFunc
		path, body string
	}{
		{s.reset, "/__fixture/v1/reset", ""},
		{s.advance, "/__fixture/v1/work-orders/WO-000001/status", `{"status":"COMPLETED"}`},
		{s.faults, "/__fixture/v1/faults", `{"civicworks":true}`},
		{s.outage, "/__fixture/v1/outage", `{"enabled":true}`},
	} {
		if w := call(test.handler, "GET", test.path, test.body, "", true); w.Code != 405 {
			t.Fatalf("%s: %d", test.path, w.Code)
		}
	}
	if len(s.Orders) != 1 || s.Orders["WO-000001"].Status != "ASSIGNED" || len(s.Events) != 0 || len(s.Faults) != 0 {
		t.Fatal("rejected read changed state")
	}
	if w := call(s.snapshot, "POST", "/__fixture/v1/snapshot", "{}", "", true); w.Code != 405 {
		t.Fatal("snapshot accepted POST")
	}
}

func TestDeterministicValidationAndMediaType(t *testing.T) {
	s := fixture(t)
	for i := 0; i < 100; i++ {
		w := call(s.workOrders, "POST", "/api/v1/work-orders", "{}", "key", false)
		var e map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &e); err != nil {
			t.Fatal(err)
		}
		if w.Code != 422 || e["message"] != "source_case_id is required" {
			t.Fatal(w.Body.String())
		}
	}
	for _, tc := range []struct {
		media string
		valid bool
	}{{"application/json", true}, {"application/json; charset=utf-8", true}, {"application/jsonp", false}, {"application/json-invalid", false}, {"application/json; broken", false}} {
		r := httptest.NewRequest("POST", "/", nil)
		r.Header.Set("Content-Type", tc.media)
		if requireJSON(r) != tc.valid {
			t.Errorf("media %q", tc.media)
		}
	}
}

func TestConcurrentReplayAndRestart(t *testing.T) {
	s := fixture(t)
	var wg sync.WaitGroup
	var created atomic.Int32
	for i := 0; i < 20; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			w := call(s.workOrders, "POST", "/api/v1/work-orders", validOrder, "shared", false)
			if w.Code == 201 {
				created.Add(1)
			} else if w.Code != 200 {
				t.Errorf("replay: %d %s", w.Code, w.Body.String())
			}
		}()
	}
	wg.Wait()
	if created.Load() != 1 || len(s.Orders) != 1 {
		t.Fatal("duplicate create")
	}
	recovered := &state{}
	recovered.load()
	if w := call(recovered.workOrders, "POST", "/api/v1/work-orders", validOrder, "shared", false); w.Code != 200 {
		t.Fatal("lost replay after restart", w.Body.String())
	}
	if w := call(recovered.workOrders, "POST", "/api/v1/work-orders", strings.Replace(validOrder, "branch", "changed", 1), "shared", false); w.Code != 409 {
		t.Fatal("lost conflict after restart")
	}
}

func TestEveryLifecycleEdgeAndTerminalState(t *testing.T) {
	s := fixture(t)
	allowed := map[string]map[string]bool{"ASSIGNED": {"IN_PROGRESS": true, "COMPLETED": true}, "IN_PROGRESS": {"PARTIALLY_COMPLETED": true, "COMPLETED": true}, "PARTIALLY_COMPLETED": {"IN_PROGRESS": true, "COMPLETED": true}}
	for _, from := range []string{"ASSIGNED", "IN_PROGRESS", "PARTIALLY_COMPLETED", "COMPLETED"} {
		for _, to := range []string{"ASSIGNED", "IN_PROGRESS", "PARTIALLY_COMPLETED", "COMPLETED"} {
			s.Orders["WO-000001"] = workOrder{ID: "WO-000001", SourceCaseID: "case", Status: from, Version: 10, UpdatedAt: clock}
			w := call(s.advance, "POST", "/__fixture/v1/work-orders/WO-000001/status", `{"status":"`+to+`"}`, "", true)
			expected := 409
			if allowed[from][to] {
				expected = 200
			}
			if w.Code != expected {
				t.Errorf("%s -> %s: %d", from, to, w.Code)
			}
			wantVersion := 10
			if expected == 200 {
				wantVersion++
			}
			if s.Orders["WO-000001"].Version != wantVersion {
				t.Fatal("wrong version")
			}
		}
	}
}

func TestCallbackRedirectIsFailure(t *testing.T) {
	s := fixture(t)
	var redirected, attempts atomic.Int32
	destination := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { redirected.Add(1); w.WriteHeader(204) }))
	defer destination.Close()
	origin := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		attempts.Add(1)
		w.Header().Set("Location", destination.URL)
		w.WriteHeader(302)
	}))
	defer origin.Close()
	result := s.deliver(statusEvent{EventID: "EVT-REDIRECT", OccurredAt: clock}, origin.URL)
	if result.Acknowledged || result.Attempts != 3 || result.Status != 302 || attempts.Load() != 3 || redirected.Load() != 0 {
		t.Fatalf("redirect acknowledged or followed: %+v, hits %d", result, redirected.Load())
	}
}

func TestChatbotDefaultChannelAndCTIMethod(t *testing.T) {
	s := fixture(t)
	w := call(s.chat, "POST", "/chatbot/v1/sessions", `{"customer":"resident"}`, "", false)
	var session chatSession
	if err := json.Unmarshal(w.Body.Bytes(), &session); err != nil {
		t.Fatal(err)
	}
	if w.Code != 201 || session.Channel != "chatbot" {
		t.Fatal(w.Body.String())
	}
	s.Calls["CALL-000001"] = callSession{ID: "CALL-000001"}
	if w := call(s.cti, "DELETE", "/cti/v1/calls/CALL-000001", "", "", false); w.Code != 405 {
		t.Fatal("CTI accepted DELETE")
	}
}
