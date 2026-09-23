package main

import (
	"encoding/json"
	"mime"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestUnknownAPIRouteUsesTypedJSONError(t *testing.T) {
	mux := http.NewServeMux()
	registerSYSUnknownAPI(mux)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/api/not-present", nil))
	mediaType, _, err := mime.ParseMediaType(w.Header().Get("Content-Type"))
	if w.Code != http.StatusNotFound || err != nil || mediaType != "application/json" {
		t.Fatalf("status=%d content-type=%q", w.Code, w.Header().Get("Content-Type"))
	}
	var body struct {
		Error     string `json:"error"`
		Message   string `json:"message"`
		Retryable bool   `json:"retryable"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body.Error != "NOT_FOUND" || body.Message == "" || body.Retryable {
		t.Fatalf("invalid error envelope: %s (%v)", w.Body.String(), err)
	}
}

func TestRequestIDSelection(t *testing.T) {
	handler := requestID(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusNoContent)
	}))
	request := func(input string) string {
		t.Helper()
		r := httptest.NewRequest(http.MethodGet, "/healthz", nil)
		if input != "" {
			r.Header.Set("X-Request-Id", input)
		}
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w.Header().Get("X-Request-Id")
	}
	if got := request("ops-reuse.A_9-z"); got != "ops-reuse.A_9-z" {
		t.Fatalf("valid caller ID changed to %q", got)
	}
	first, second := request("invalid/identifier"), request("")
	if !validRequestID.MatchString(first) || !validRequestID.MatchString(second) || first == second || first == "invalid/identifier" {
		t.Fatalf("invalid IDs were not replaced independently: %q, %q", first, second)
	}
}
