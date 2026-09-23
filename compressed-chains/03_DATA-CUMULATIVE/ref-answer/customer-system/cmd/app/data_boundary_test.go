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
