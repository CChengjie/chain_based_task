package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestC311MailObserverReadsActualCaptureAndGuardsAuthority(t *testing.T) {
	s := fixture(t)
	reads := 0
	capture := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		reads++
		switch r.URL.Path {
		case "/api/v1/search":
			if r.URL.Query().Get("query") != "to:actual@example.test" {
				t.Error("recipient not bound")
			}
			jsonOut(w, 200, map[string]any{"messages": []map[string]any{{"ID": "actual-capture", "Created": "2026-10-05T01:02:03Z"}}})
		case "/api/v1/message/actual-capture":
			jsonOut(w, 200, map[string]any{"From": map[string]string{"Address": "noreply@city.example"}, "To": []map[string]string{{"Address": "actual@example.test"}}, "Subject": "Captured subject", "Text": "Captured actual bytes", "HTML": "", "Attachments": []any{}})
		case "/api/v1/message/actual-capture/raw":
			w.Write([]byte("From: noreply@city.example\r\nTo: actual@example.test\r\nX-City311-Delivery-Key: actual-key\r\n\r\nCaptured actual bytes\r\n"))
		default:
			t.Error("unexpected capture endpoint", r.URL.Path)
			w.WriteHeader(404)
		}
	}))
	defer capture.Close()
	t.Setenv("C311_MAILPIT_BASE_URL", capture.URL)
	mux := http.NewServeMux()
	registerC311MailObserver(s, mux)
	call := func(path string, authorized bool) *httptest.ResponseRecorder {
		r := httptest.NewRequest("GET", path, nil)
		if authorized {
			r.Header.Set("Authorization", "Bearer "+controlToken)
			r.Header.Set("X-Benchmark-Run-Id", runID)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	if w := call("/api/v1/messages?recipient=actual@example.test", false); w.Code != 401 || reads != 0 {
		t.Fatal(w.Code, reads)
	}
	if w := call("/api/v1/messages?recipient=actual@example.test&recipient=other@example.test", true); w.Code != 422 || reads != 0 {
		t.Fatal(w.Code, reads)
	}
	w := call("/api/v1/messages?recipient=actual@example.test", true)
	var result struct {
		Items []map[string]any `json:"items"`
	}
	json.Unmarshal(w.Body.Bytes(), &result)
	if w.Code != 200 || reads != 3 || len(result.Items) != 1 {
		t.Fatal(w.Code, w.Body.String(), reads)
	}
	item := result.Items[0]
	if item["message_id"] != "actual-capture" || item["delivery_key"] != "actual-key" || item["text"] != "Captured actual bytes" || item["subject"] != "Captured subject" || item["accepted_at"] != "2026-10-05T01:02:03Z" {
		t.Fatal(item)
	}
	capture.Close()
	if w := call("/api/v1/messages?recipient=actual@example.test", true); w.Code != 503 {
		t.Fatal("missing backend must not become success", w.Code)
	}
}
