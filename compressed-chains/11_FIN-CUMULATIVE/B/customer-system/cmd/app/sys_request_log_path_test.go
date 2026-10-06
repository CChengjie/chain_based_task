package main

import (
	"bytes"
	"encoding/json"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCompletionLogsUseActualServerRouteWithoutCallerSecrets(t *testing.T) {
	var output bytes.Buffer
	original := slog.Default()
	slog.SetDefault(slog.New(slog.NewJSONHandler(&output, nil)))
	defer slog.SetDefault(original)
	mux := http.NewServeMux()
	mux.HandleFunc("/api/v1/attachments/{id}", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(200) })
	mux.HandleFunc("/api/", func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(404) })
	handler := requestID(mux)
	for _, path := range []string{"/api/v1/attachments/secret-canary?token=secret-canary", "/api/v1/secret-canary?password=secret-canary"} {
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, httptest.NewRequest("GET", path, nil))
	}
	if strings.Contains(output.String(), "secret-canary") {
		t.Fatal("completion logs exposed caller path/query data")
	}
	lines := strings.Split(strings.TrimSpace(output.String()), "\n")
	if len(lines) != 2 {
		t.Fatal("missing correlated request logs")
	}
	for i, line := range lines {
		var event map[string]any
		if err := json.Unmarshal([]byte(line), &event); err != nil {
			t.Fatal(err)
		}
		expected := []string{"/api/v1/attachments/{id}", "unmatched"}[i]
		if event["path"] != expected || event["request_id"] == "" || event["event"] != "request_completed" {
			t.Fatal("incorrect structured completion", event)
		}
	}
}
