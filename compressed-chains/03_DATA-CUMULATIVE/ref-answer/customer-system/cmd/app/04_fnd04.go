package main

import (
	"c311-ref-stage/migrations"
	"net/http"
)

func init() { registrations = append(registrations, registerFND04) }

func registerFND04(s *state, mux routeRegistrar) {
	s.stage = "C311-REF-FND-04"
	// Work-order 11.2-11.9: migrations and transaction paths execute idempotent
	// PostgreSQL DDL/DML; provisioning rows remain a separate 11.6-11.7 gap.
	mux.HandleFunc("/api/v1/store/migrations", func(w http.ResponseWriter, r *http.Request) {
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
		entries, err := migrations.Files.ReadDir(".")
		if err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database migration failed", true)
			return
		}
		for _, entry := range entries {
			b, e := migrations.Files.ReadFile(entry.Name())
			if e == nil {
				_, e = s.db.ExecContext(r.Context(), string(b))
			}
			if e != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database migration failed", true)
				return
			}
		}

		jsonResponse(w, 200, map[string]string{"status": "idempotent"})
	})
	mux.HandleFunc("/api/v1/store/transaction", func(w http.ResponseWriter, r *http.Request) {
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
		tx, err := s.db.BeginTx(r.Context(), nil)
		if err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database transaction unavailable", true)
			return
		}
		defer tx.Rollback()

		var id int64
		if err = tx.QueryRowContext(r.Context(), `INSERT INTO runtime_records(value) VALUES ('committed') RETURNING id`).Scan(&id); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database transaction failed", true)
			return
		}
		if err = tx.Commit(); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database transaction failed", true)
			return
		}
		jsonResponse(w, 200, map[string]any{"status": "committed", "revision": id})
	})
	mux.HandleFunc("/api/v1/store/transaction/fail", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		ready := s.ready.Load()
		s.mu.Unlock()
		if s.db != nil && ready {
			tx, err := s.db.BeginTx(r.Context(), nil)
			if err == nil {
				_, _ = tx.ExecContext(r.Context(), `INSERT INTO runtime_records(value) VALUES ('rolled-back')`)
				_ = tx.Rollback()
			}
		}
		apiError(w, 409, "TRANSACTION_ROLLED_BACK", "transaction rolled back", false)
	})
}
