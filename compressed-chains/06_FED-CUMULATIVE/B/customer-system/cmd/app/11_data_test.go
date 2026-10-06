package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCivicWorksAssignUsesConsumerContract(t *testing.T) {
	var calls int
	external := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		if r.URL.Path != "/civicworks/api/v1/work-orders" {
			t.Errorf("path = %q", r.URL.Path)
		}
		if got := r.Header.Get("Authorization"); got != "Bearer runtime-token" {
			t.Errorf("Authorization = %q", got)
		}
		if got := r.Header.Get("X-Benchmark-Run-Id"); got != "runtime-run" {
			t.Errorf("X-Benchmark-Run-Id = %q", got)
		}
		if got := r.Header.Get("Idempotency-Key"); got != "civicworks-assignment:case-1" {
			t.Errorf("Idempotency-Key = %q", got)
		}
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Fatal(err)
		}
		for _, key := range []string{"source_case_id", "service_request_number", "service_type", "summary", "department_code"} {
			if body[key] == "" || body[key] == nil {
				t.Errorf("missing required external field %s", key)
			}
		}
		status := http.StatusCreated
		if calls > 1 {
			status = http.StatusOK
		}
		w.Header().Set("Content-Type", "application/json")
		w.Header().Set("X-Request-ID", "external-request")
		w.WriteHeader(status)
		_, _ = w.Write([]byte(`{"work_order_id":"WO-000001","status":"ASSIGNED","version":1}`))
	}))
	defer external.Close()

	c := &civicWorksClient{baseURL: external.URL + "/civicworks", token: "runtime-token", runID: "runtime-run", client: external.Client()}
	for i, expected := range []int{http.StatusCreated, http.StatusOK} {
		req := httptest.NewRequest(http.MethodPost, "/api/v1/civicworks/assign", strings.NewReader(`{"request_id":"case-1"}`))
		res := httptest.NewRecorder()
		c.assign(res, req)
		if res.Code != expected {
			t.Fatalf("call %d status = %d, want %d: %s", i+1, res.Code, expected, res.Body.String())
		}
		if res.Header().Get("X-CivicWorks-Request-ID") != "external-request" {
			t.Fatal("external request id was not exposed as the namespaced response header")
		}
	}
}

func TestCivicWorksAssignPropagatesExternalError(t *testing.T) {
	external := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusServiceUnavailable)
		_, _ = w.Write([]byte(`{"error":"TEMPORARILY_UNAVAILABLE","message":"fixture outage","retryable":true}`))
	}))
	defer external.Close()

	c := &civicWorksClient{baseURL: external.URL, token: "token", runID: "run", client: external.Client()}
	req := httptest.NewRequest(http.MethodPost, "/api/v1/civicworks/assign", strings.NewReader(`{"source_case_id":"case-2"}`))
	res := httptest.NewRecorder()
	c.assign(res, req)
	if res.Code != http.StatusServiceUnavailable || !strings.Contains(res.Body.String(), "TEMPORARILY_UNAVAILABLE") {
		t.Fatalf("external error was not propagated: status=%d body=%s", res.Code, res.Body.String())
	}
}

func TestCivicWorksAssignRejectsMissingRuntimeConfiguration(t *testing.T) {
	c := &civicWorksClient{client: http.DefaultClient}
	req := httptest.NewRequest(http.MethodPost, "/api/v1/civicworks/assign", strings.NewReader(`{"request_id":"case-3"}`))
	res := httptest.NewRecorder()
	c.assign(res, req)
	if res.Code != http.StatusServiceUnavailable || !strings.Contains(res.Body.String(), "CIVICWORKS_NOT_CONFIGURED") {
		t.Fatalf("status=%d body=%s", res.Code, res.Body.String())
	}
}
