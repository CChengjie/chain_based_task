package main

import (
	"net/http"
	"os"
)

func init() { registrations = append(registrations, registerFND01) }

func registerFND01(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-01"
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, _ *http.Request) {
		jsonResponse(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("/api/v1/system/info", func(w http.ResponseWriter, _ *http.Request) {
		configured := "false"
		if os.Getenv("DATABASE_URL") != "" {
			configured = "true"
		}
		jsonResponse(w, http.StatusOK, map[string]string{"build": s.stage, "database_configured": configured})
	})
}
