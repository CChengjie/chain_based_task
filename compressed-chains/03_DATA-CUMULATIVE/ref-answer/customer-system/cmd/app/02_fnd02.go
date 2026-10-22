package main

import (
	"net/http"
)

func init() { registrations = append(registrations, registerFND02) }

func registerFND02(s *state, mux routeRegistrar) {
	s.stage = "C311-REF-FND-02"
	// Work-order 10.1 and 11.1-11.5: sentinel state is persisted in PostgreSQL
	// and migrations are applied before readiness. Work-order 11.6-11.7 still
	// require catalogue provisioning evidence beyond this sentinel.
	mux.HandleFunc("/api/v1/runtime/sentinel", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		ready := s.ready.Load()
		s.mu.Unlock()
		if s.db == nil || !ready {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		if _, err := s.db.ExecContext(r.Context(), `INSERT INTO runtime_sentinel(id, value) VALUES (1, 'present') ON CONFLICT (id) DO UPDATE SET value = EXCLUDED.value`); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		jsonResponse(w, 201, map[string]string{"status": "stored"})
	})
	mux.HandleFunc("/api/v1/runtime/sentinel/status", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		ready := s.ready.Load()
		s.mu.Unlock()
		if s.db == nil || !ready {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		var value string
		if err := s.db.QueryRowContext(r.Context(), `SELECT value FROM runtime_sentinel WHERE id = 1`).Scan(&value); err != nil {
			apiError(w, 404, "NOT_FOUND", "sentinel record not found", false)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "present"})
	})
}
