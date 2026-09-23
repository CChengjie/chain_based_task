package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestUnservedDataBoundariesReturnTypedNotFound(t *testing.T) {
	mux := http.NewServeMux()
	registerDATANotFound(mux)
	for _, path := range []string{"/api/system", "/api/compose", "/api/automation", "/api/federation", "/api/discovery"} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, path, nil))
		var body struct {
			Error     string `json:"error"`
			Message   string `json:"message"`
			Retryable bool   `json:"retryable"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != 404 || body.Error != "NOT_FOUND" || body.Message == "" || body.Retryable {
			t.Fatalf("%s: status=%d body=%s err=%v", path, w.Code, w.Body.String(), err)
		}
	}
}

func TestDATAErrorEnvelope(t *testing.T) {
	w := httptest.NewRecorder()
	jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
	var body struct {
		Error     string `json:"error"`
		Message   string `json:"message"`
		Retryable *bool  `json:"retryable"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != http.StatusUnauthorized || body.Error != "UNAUTHENTICATED" || body.Message == "" || body.Retryable == nil || *body.Retryable {
		t.Fatalf("status=%d body=%s err=%v", w.Code, w.Body.String(), err)
	}
}

func TestDATARequestIDSelection(t *testing.T) {
	handler := requestID(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusNoContent)
	}))
	withID := httptest.NewRequest(http.MethodGet, "/healthz", nil)
	withID.Header.Set("X-Request-Id", "caller-123")
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, withID)
	if got := w.Header().Get("X-Request-Id"); got != "caller-123" {
		t.Fatalf("caller ID was not preserved: %q", got)
	}
	ids := map[string]bool{}
	for _, input := range []string{"", "bad id", ""} {
		r := httptest.NewRequest(http.MethodGet, "/healthz", nil)
		r.Header.Set("X-Request-Id", input)
		w = httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		id := w.Header().Get("X-Request-Id")
		if !validDATARequestID.MatchString(id) || id == input || ids[id] {
			t.Fatalf("invalid or duplicate generated ID: %q", id)
		}
		ids[id] = true
	}
}
