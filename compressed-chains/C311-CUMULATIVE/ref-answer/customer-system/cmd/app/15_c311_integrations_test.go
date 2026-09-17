package main

import (
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestC311GeocodeProxyAndOutage(t *testing.T) {
	fixture := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/map/v1/geocode" || r.URL.Query().Get("q") != "  1 Main St  " {
			t.Fatalf("unexpected map request: %s", r.URL.String())
		}
		if r.Header.Get("Authorization") != "Bearer map-token" || r.Header.Get("X-Benchmark-Run-Id") != "run-1" {
			t.Fatal("missing fixture headers")
		}
		w.Header().Set("Content-Type", "application/json")
		io.WriteString(w, `{"address":"1 Main St","latitude":40.7128,"longitude":-74.006}`)
	}))
	defer fixture.Close()
	t.Setenv("MAP_API_BASE_URL", fixture.URL)
	t.Setenv("MAP_API_TOKEN", "map-token")
	t.Setenv("CUSTOMER_MOCK_RUN_ID", "run-1")
	mux := http.NewServeMux()
	registerC311Integrations(nil, mux)
	req := httptest.NewRequest(http.MethodPost, "/api/v1/geocode", strings.NewReader(`{"address":"  1 Main St  "}`))
	req.Header.Set("Authorization", "Bearer resident")
	res := httptest.NewRecorder()
	mux.ServeHTTP(res, req)
	if res.Code != http.StatusOK || !strings.Contains(res.Body.String(), "latitude") {
		t.Fatalf("geocode: %d %s", res.Code, res.Body.String())
	}

	broken := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(http.StatusServiceUnavailable) }))
	defer broken.Close()
	t.Setenv("MAP_API_BASE_URL", broken.URL)
	req = httptest.NewRequest(http.MethodPost, "/api/v1/geocode", strings.NewReader(`{"address":"1 Main St"}`))
	req.Header.Set("Authorization", "Bearer resident")
	res = httptest.NewRecorder()
	mux.ServeHTTP(res, req)
	if res.Code != http.StatusServiceUnavailable || !strings.Contains(res.Body.String(), "MAP_UNAVAILABLE") {
		t.Fatalf("outage: %d %s", res.Code, res.Body.String())
	}
}

func TestC311CalendarAndAttachmentProxy(t *testing.T) {
	fixture := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if strings.HasPrefix(r.URL.Path, "/calendar/") {
			w.Header().Set("Content-Type", "text/calendar")
			io.WriteString(w, "BEGIN:VCALENDAR\r\nUID:fixed-1\r\nEND:VCALENDAR\r\n")
			return
		}
		if r.URL.Path == "/attachments/v1/work-orders/WO-1/attachments" && r.Method == http.MethodPost {
			w.WriteHeader(http.StatusCreated)
			io.WriteString(w, `{"id":"ATT-1","filename":"a.txt"}`)
			return
		}
		http.NotFound(w, r)
	}))
	defer fixture.Close()
	t.Setenv("CALENDAR_API_BASE_URL", fixture.URL)
	t.Setenv("CIVICWORKS_BASE_URL", fixture.URL)
	mux := http.NewServeMux()
	registerC311Integrations(nil, mux)
	req := httptest.NewRequest(http.MethodGet, "/api/v1/calendar/events", nil)
	req.Header.Set("Authorization", "Bearer x")
	res := httptest.NewRecorder()
	mux.ServeHTTP(res, req)
	if res.Code != http.StatusOK || !strings.Contains(res.Body.String(), "UID:fixed-1") {
		t.Fatalf("calendar: %d %s", res.Code, res.Body.String())
	}
	req = httptest.NewRequest(http.MethodPost, "/api/v1/civicworks/work-orders/WO-1/attachments", strings.NewReader(`{"filename":"a.txt","content_base64":"YQ=="}`))
	req.Header.Set("Authorization", "Bearer x")
	res = httptest.NewRecorder()
	mux.ServeHTTP(res, req)
	if res.Code != http.StatusCreated || !strings.Contains(res.Body.String(), "ATT-1") {
		t.Fatalf("attachment: %d %s", res.Code, res.Body.String())
	}
}
