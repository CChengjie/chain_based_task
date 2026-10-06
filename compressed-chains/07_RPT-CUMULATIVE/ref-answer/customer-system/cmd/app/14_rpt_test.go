package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestReportUsesConfiguredCivicWorks(t *testing.T) {
	fixture := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Authorization") != "Bearer token" || r.Header.Get("X-Benchmark-Run-Id") != "run-1" {
			t.Errorf("missing runtime credentials")
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": []map[string]string{{"work_order_id": "WO-1", "service_request_number": "SR-1", "status": "ASSIGNED", "service_type": "POTHOLE", "department_code": "PW", "updated_at": "2026-01-01T00:00:00Z"}}})
	}))
	defer fixture.Close()
	t.Setenv("CIVICWORKS_BASE_URL", fixture.URL)
	t.Setenv("CIVICWORKS_API_TOKEN", "token")
	t.Setenv("BENCHMARK_RUN_ID", "run-1")
	s := rptLegacyTestState(t)
	mux := http.NewServeMux()
	registerRPT(s, mux)

	req := httptest.NewRequest(http.MethodGet, "/api/v1/reports/service-requests", nil)
	req.Header.Set("Authorization", "Bearer rpt-legacy-test")
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"total":1`) {
		t.Fatalf("report: %d %s", rec.Code, rec.Body.String())
	}

	req = httptest.NewRequest(http.MethodGet, "/api/v1/reports/service-requests.csv", nil)
	req.Header.Set("Authorization", "Bearer rpt-legacy-test")
	rec = httptest.NewRecorder()
	mux.ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), "SR-1,ASSIGNED") || !strings.Contains(rec.Body.String(), "\r\n") {
		t.Fatalf("csv: %d %q", rec.Code, rec.Body.String())
	}
}

func rptLegacyTestState(t *testing.T) *state {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["rpt-admin"] = user{ID: "rpt-admin", ActorType: "staff", Active: true}
	s.roles["rpt-admin"] = map[string]bool{"platform_administrator": true}
	s.sessions["rpt-legacy-test"] = "rpt-admin"
	s.sessionTimes["rpt-legacy-test"] = sessionLifetime{CreatedAt: time.Now().UTC(), LastUsed: time.Now().UTC()}
	return s
}
func TestLegacyReportRejectsUnverifiedBearer(t *testing.T) {
	mux := http.NewServeMux()
	registerRPT(rptLegacyTestState(t), mux)
	r := httptest.NewRequest("GET", "/api/v1/reports/service-requests", nil)
	r.Header.Set("Authorization", "Bearer fabricated")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 401 {
		t.Fatalf("fabricated bearer accepted: %d", w.Code)
	}
}
