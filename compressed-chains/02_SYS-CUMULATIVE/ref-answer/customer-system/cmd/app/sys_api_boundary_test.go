package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestUnknownAPIRouteUsesTypedJSONError(t *testing.T) {
	mux := http.NewServeMux()
	registerSYSUnknownAPI(mux)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/api/not-present", nil))
	if w.Code != http.StatusNotFound || w.Header().Get("Content-Type") != "application/json" {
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
