package main

import (
	"bytes"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestBaseURLMustBeOrigin(t *testing.T) {
	t.Setenv("APP_BASE_URL", "http://localhost:8080/extra")
	t.Setenv("HTTP_ADDR", "127.0.0.1:8080")
	t.Setenv("DATABASE_URL", "postgres://user:password@localhost:5432/city")
	t.Setenv("LOG_LEVEL", "info")
	t.Setenv("HTTP_METRICS", "true")
	t.Setenv("HTTP_METRICS_NAME", "city311")
	t.Setenv("HTTP_METRICS_USERNAME", "metrics")
	t.Setenv("HTTP_METRICS_PASSWORD", "secret")
	_, bad := loadConfig()
	for _, name := range bad {
		if name == "APP_BASE_URL" {
			return
		}
	}
	t.Fatalf("APP_BASE_URL with a path should be rejected: %v", bad)
}

func TestRequestCompletionLogDoesNotExposePathSecret(t *testing.T) {
	var output bytes.Buffer
	previous := slog.Default()
	slog.SetDefault(slog.New(slog.NewJSONHandler(&output, nil)))
	t.Cleanup(func() { slog.SetDefault(previous) })
	mux := http.NewServeMux()
	mux.HandleFunc("/api/v1/public/help/", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusOK) })
	mux.HandleFunc("/", func(w http.ResponseWriter, _ *http.Request) { w.WriteHeader(http.StatusNotFound) })
	for _, path := range []string{"/api/v1/public/help/PathSecret_619", "/PathSecret_619"} {
		requestID(mux).ServeHTTP(httptest.NewRecorder(), httptest.NewRequest(http.MethodGet, path, nil))
	}
	if strings.Contains(output.String(), "PathSecret_619") {
		t.Fatalf("request completion log exposed path secret: %s", output.String())
	}
	if !strings.Contains(output.String(), `"path":"/api/v1/public/help/"`) || !strings.Contains(output.String(), `"path":"unmatched"`) {
		t.Fatalf("request completion log lacks bounded routes: %s", output.String())
	}
}
