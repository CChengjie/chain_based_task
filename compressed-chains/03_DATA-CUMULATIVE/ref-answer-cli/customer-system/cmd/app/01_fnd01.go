package main

import (
	"net/http"
	"os"
)

func init() { registrations = append(registrations, registerFND01) }

func registerFND01(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-01"
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		ready := s.ready
		s.mu.Unlock()
		ctx, cancel := s.operationContext()
		defer cancel()
		if !ready || s.db == nil || s.db.PingContext(ctx) != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		// Work-order 2.6: health is deliberately free of build identity.
		jsonResponse(w, http.StatusOK, map[string]string{"status": "ok", "database": "ok"})
	})
	mux.HandleFunc("/readyz", func(w http.ResponseWriter, _ *http.Request) {
		s.mu.Lock()
		ready := s.ready
		s.mu.Unlock()
		if !ready {
			apiError(w, 503, "NOT_READY", "service is not ready", true)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "ready", "database": "ok", "migrations": "ok"})
	})
	mux.HandleFunc("/api/v1/system/info", func(w http.ResponseWriter, _ *http.Request) {
		configured := "false"
		if os.Getenv("DATABASE_URL") != "" {
			configured = "true"
		}
		jsonResponse(w, http.StatusOK, map[string]string{"build": s.config.Build, "database_configured": configured, "timezone": s.config.Timezone, "seed": s.config.Seed})
	})
}
