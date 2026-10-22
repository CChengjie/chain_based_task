package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestUnsupportedLanguageFallsBackToSession(t *testing.T) {
	s := &state{}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	for _, path := range []string{
		"/api/v1/public/help/staff_triage?language=unsupported",
		"/api/v1/public/vocabularies?language=unsupported",
	} {
		r := httptest.NewRequest(http.MethodGet, path, nil)
		r.AddCookie(&http.Cookie{Name: "city311_language", Value: "ES"})
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var result struct {
			Language string `json:"language"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil || w.Code != 200 || result.Language != "ES" {
			t.Fatalf("%s: status=%d language=%q err=%v", path, w.Code, result.Language, err)
		}
	}
}

func TestLocaleQueryDoesNotOverrideDefaultLanguage(t *testing.T) {
	s := &state{}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	for _, path := range []string{
		"/api/v1/public/help/staff_triage?locale=VI",
		"/api/v1/public/vocabularies?locale=VI",
	} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(http.MethodGet, path, nil))
		var result struct {
			Language string `json:"language"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil || w.Code != 200 || result.Language != "EN" {
			t.Fatalf("%s: status=%d language=%q err=%v", path, w.Code, result.Language, err)
		}
	}
}

func TestMetricsUseRoutePatternForDynamicAndUnknownPaths(t *testing.T) {
	s := &state{config: config{MetricsUser: "metrics", MetricsPassword: "secret", MetricsName: "city311"}, requests: map[metricKey]uint64{}}
	mux := http.NewServeMux()
	mux.HandleFunc("/api/v1/public/help/", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(200) })
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(404) })
	handler := metrics(s, mux)
	for _, path := range []string{"/api/v1/public/help/secret-identifier", "/OpsPathSentinel_83c27_?token=private"} {
		handler.ServeHTTP(httptest.NewRecorder(), httptest.NewRequest(http.MethodGet, path, nil))
	}
	r := httptest.NewRequest(http.MethodGet, "/metrics", nil)
	r.SetBasicAuth("metrics", "secret")
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, r)
	if w.Code != 200 || !strings.Contains(w.Body.String(), `path="/api/v1/public/help/"`) || !strings.Contains(w.Body.String(), `path="unmatched"`) || strings.Contains(w.Body.String(), "secret-identifier") || strings.Contains(w.Body.String(), "OpsPathSentinel") || strings.Contains(w.Body.String(), "private") {
		t.Fatalf("unexpected metrics response: %d %s", w.Code, w.Body.String())
	}
}
