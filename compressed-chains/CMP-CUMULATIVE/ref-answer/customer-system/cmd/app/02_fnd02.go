package main

import (
	"net/http"
	"os"
	"path/filepath"
)

func init() { registrations = append(registrations, registerFND02) }

func registerFND02(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-02"
	mux.HandleFunc("/readyz", func(w http.ResponseWriter, _ *http.Request) {
		jsonResponse(w, http.StatusOK, map[string]string{"database": "configured"})
	})
	mux.HandleFunc("/api/v1/runtime/sentinel", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if err := os.MkdirAll(s.dataPath, 0o755); err != nil {
			jsonResponse(w, 503, map[string]string{"error": "RUNTIME_UNAVAILABLE"})
			return
		}
		if err := os.WriteFile(filepath.Join(s.dataPath, "sentinel"), []byte("present"), 0o600); err != nil {
			jsonResponse(w, 503, map[string]string{"error": "RUNTIME_UNAVAILABLE"})
			return
		}
		jsonResponse(w, 201, map[string]string{"status": "stored"})
	})
	mux.HandleFunc("/api/v1/runtime/sentinel/status", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if _, err := os.Stat(filepath.Join(s.dataPath, "sentinel")); err != nil {
			jsonResponse(w, 404, map[string]string{"error": "NOT_FOUND"})
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "present"})
	})
}
