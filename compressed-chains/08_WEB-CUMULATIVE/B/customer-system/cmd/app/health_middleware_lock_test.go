package main

import (
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

// Exercise the delivered middleware composition, not the bare health mux.
func TestHealthCookieThroughMiddlewareRemainsBoundedWithStateWriter(t *testing.T) {
	s := &state{ready: true, requests: map[metricKey]uint64{}, config: config{MetricsUser: "metrics", MetricsPassword: "private-metrics-password", MetricsName: "city311"}}
	mux := http.NewServeMux()
	registerFND01(s, mux)
	server := httptest.NewServer(requestID(dataGatewayBoundary(metrics(s, mux, dataRequestSecurity(s, mux)))))
	defer server.Close()
	s.mu.Lock()
	locked := true
	defer func() {
		if locked {
			s.mu.Unlock()
		}
	}()
	request, _ := http.NewRequest("GET", server.URL+"/healthz", nil)
	request.AddCookie(&http.Cookie{Name: "city311_session", Value: "aut-designer-cookie-private"})
	started := time.Now()
	client := &http.Client{Timeout: 3 * time.Second}
	response, err := client.Do(request)
	if err != nil {
		s.mu.Unlock()
		locked = false
		t.Fatalf("full middleware health timed out while state writer held lock: %v", err)
	}
	body, err := io.ReadAll(response.Body)
	response.Body.Close()
	elapsed := time.Since(started)
	if err != nil || response.StatusCode != 503 || elapsed > 2500*time.Millisecond {
		s.mu.Unlock()
		locked = false
		t.Fatalf("status=%d elapsed=%s body_read=%v", response.StatusCode, elapsed, err)
	}
	for _, secret := range []string{"aut-designer-cookie-private", "private-metrics-password", "postgres://"} {
		if strings.Contains(string(body), secret) {
			t.Fatalf("health leaked secret %s", secret)
		}
	}
	// A real authenticated scrape must also work while the unrelated state writer
	// holds its lock, and must retain the observed failed-health counter.
	request, _ = http.NewRequest("GET", server.URL+"/metrics", nil)
	request.SetBasicAuth("metrics", "private-metrics-password")
	response, err = client.Do(request)
	if err != nil {
		s.mu.Unlock()
		locked = false
		t.Fatal(err)
	}
	body, err = io.ReadAll(response.Body)
	response.Body.Close()
	if err != nil || response.StatusCode != 200 || !strings.Contains(string(body), `chi_requests_total{code="503",method="GET",path="/healthz",service="city311"} 1`) {
		t.Fatalf("real scrape lost health counter status=%d err=%v body=%s", response.StatusCode, err, body)
	}
}
