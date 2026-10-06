package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestPublicHelpSubmissionHasUTCInstant(t *testing.T) {
	mux := http.NewServeMux()
	registerFND05(&state{}, mux)
	r := httptest.NewRequest(http.MethodGet, "/api/v1/public/help/public_request_submission", nil)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != http.StatusOK {
		t.Fatalf("status=%d body=%s", w.Code, w.Body.String())
	}
	var body struct {
		UpdatedAt string `json:"updated_at"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil {
		t.Fatal(err)
	}
	got, err := time.Parse(time.RFC3339, body.UpdatedAt)
	if err != nil || got.Location() != time.UTC {
		t.Fatalf("updated_at=%q err=%v", body.UpdatedAt, err)
	}
}

func TestPublicHelpKeepsInheritedLanguages(t *testing.T) {
	mux := http.NewServeMux()
	registerFND05(&state{}, mux)
	for _, language := range []string{"EN", "ES", "VI"} {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/public/help/public_request_submission?language="+language, nil)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var body struct {
			Language string `json:"language"`
			Content  string `json:"content"`
		}
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != 200 || body.Language != language || body.Content == "" {
			t.Fatalf("language=%s status=%d body=%s err=%v", language, w.Code, w.Body.String(), err)
		}
	}
}
