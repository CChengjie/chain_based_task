package main

import (
	"context"
	"net/http"
	"os"
	"time"
)

func init() { registrations = append(registrations, registerFND01) }

func registerFND01(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-01"
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, r *http.Request) {
		ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
		defer cancel()
		// The same deadline bounds both state access and the real database ping.
		// A database writer may be holding the state lock during an outage.
		for !s.mu.TryLock() {
			select {
			case <-ctx.Done():
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
				return
			case <-time.After(5 * time.Millisecond):
			}
		}
		ready, db := s.ready, s.db
		s.mu.Unlock()
		if !ready || db == nil || db.PingContext(ctx) != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		// Work-order 2.6: health is deliberately free of build identity.
		jsonResponse(w, http.StatusOK, map[string]string{"status": "ok", "database": "ok"})
	})
	mux.HandleFunc("/readyz", func(w http.ResponseWriter, _ *http.Request) {
		if !s.ready {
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
