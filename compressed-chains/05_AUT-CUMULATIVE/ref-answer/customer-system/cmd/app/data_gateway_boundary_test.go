package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestDATAFrontDoorCORSAndCorrelationBeforeDenial(t *testing.T) {
	t.Setenv("APP_BASE_URL", "https://city.example.test/subpath")
	calls := 0
	h := requestID(dataGatewayBoundary(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
	})))
	for _, origin := range []string{"https://city.example.test", "https://city.example.test.evil", "https://other.test"} {
		r := httptest.NewRequest("OPTIONS", "/api/v1/accounts", nil)
		r.Header.Set("Origin", origin)
		r.Header.Set("Access-Control-Request-Method", "GET")
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != 204 || calls != 0 {
			t.Fatalf("preflight status=%d calls=%d", w.Code, calls)
		}
		expected := ""
		if origin == "https://city.example.test" {
			expected = origin
		}
		if w.Header().Get("Access-Control-Allow-Origin") != expected {
			t.Fatalf("origin %s admitted incorrectly", origin)
		}
	}
	r := httptest.NewRequest("GET", "/api/v1/export/accounts", nil)
	r.Header.Set("X-Correlation-ID", "caller-before-auth")
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	if w.Code != 401 || w.Header().Get("X-Correlation-ID") != "caller-before-auth" {
		t.Fatalf("denial lost correlation: %d %s", w.Code, w.Header())
	}
	r = httptest.NewRequest("GET", "/api/v1/export/accounts", nil)
	r.Header.Set("X-Correlation-ID", "invalid space")
	w = httptest.NewRecorder()
	h.ServeHTTP(w, r)
	if !validRequestID.MatchString(w.Header().Get("X-Correlation-ID")) {
		t.Fatal("invalid caller correlation not replaced")
	}
}
