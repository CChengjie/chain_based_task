package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestReportDistributionStoresObjectAndSendsMail(t *testing.T) {
	var objectCalls, mailCalls int
	fixture := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch {
		case strings.Contains(r.URL.Path, "/work-orders"):
			json.NewEncoder(w).Encode(map[string]any{"items": []map[string]string{{"service_request_number": "SR-1", "status": "ASSIGNED", "service_type": "POTHOLE", "department_code": "PW", "updated_at": "2026-01-01T00:00:00Z"}}})
		case r.Method == http.MethodPut:
			objectCalls++
			w.WriteHeader(http.StatusCreated)
			_, _ = w.Write([]byte(`{"status":"stored"}`))
		case r.Method == http.MethodPost:
			mailCalls++
			w.WriteHeader(http.StatusCreated)
			_, _ = w.Write([]byte(`{"status":"DELIVERED"}`))
		default:
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer fixture.Close()
	t.Setenv("CIVICWORKS_BASE_URL", fixture.URL)
	t.Setenv("CIVICWORKS_API_TOKEN", "token")
	t.Setenv("BENCHMARK_RUN_ID", "run")
	t.Setenv("OBJECT_API_BASE_URL", fixture.URL)
	t.Setenv("OBJECT_API_TOKEN", "token")
	t.Setenv("MAIL_API_BASE_URL", fixture.URL)
	t.Setenv("MAIL_API_TOKEN", "token")
	mux := http.NewServeMux()
	registerRPT(rptLegacyTestState(t), mux)
	req := httptest.NewRequest(http.MethodPost, "/api/v1/reports/service-requests/distribute", nil)
	req.Header.Set("Authorization", "Bearer rpt-legacy-test")
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, req)
	if rec.Code != http.StatusAccepted || objectCalls != 1 || mailCalls != 1 || !strings.Contains(rec.Body.String(), `"object_stored":true`) {
		t.Fatalf("status=%d calls=%d/%d body=%s", rec.Code, objectCalls, mailCalls, rec.Body.String())
	}
}
