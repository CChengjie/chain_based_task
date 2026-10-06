package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestDATAServedRootsDoNotFallThrough(t *testing.T) {
	mux := http.NewServeMux()
	registerDATARoots(nil, mux)
	registerSYSUnknownAPI(mux)
	for _, route := range []string{"/api/v1", "/api/gateway"} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, route, nil))
		var body struct {
			Error     string `json:"error"`
			Message   string `json:"message"`
			Retryable *bool  `json:"retryable"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != 401 || body.Error != "UNAUTHENTICATED" || body.Message == "" || body.Retryable == nil || *body.Retryable {
			t.Fatalf("%s: status=%d body=%s err=%v", route, w.Code, w.Body.String(), err)
		}
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/api/docs", nil))
	var doc struct {
		OpenAPI string         `json:"openapi"`
		Paths   map[string]any `json:"paths"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &doc); err != nil || w.Code != 200 || doc.OpenAPI == "" || doc.Paths["/api/docs"] == nil {
		t.Fatalf("documentation: status=%d body=%s err=%v", w.Code, w.Body.String(), err)
	}
	for _, route := range []string{"/api/system", "/api/compose", "/api/automation", "/api/federation", "/api/discovery"} {
		w = httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, route, nil))
		if w.Code != 404 {
			t.Fatalf("unserved root %s: status=%d body=%s", route, w.Code, w.Body.String())
		}
	}
}
