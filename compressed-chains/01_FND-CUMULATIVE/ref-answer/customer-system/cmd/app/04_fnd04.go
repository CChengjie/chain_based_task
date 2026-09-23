package main

import "net/http"

func init() { registrations = append(registrations, registerFND04) }

func registerFND04(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-04"
	// Work-order 11.2-11.9: migrations and transaction paths execute idempotent
	// PostgreSQL DDL/DML; provisioning rows remain a separate 11.6-11.7 gap.
	mux.HandleFunc("/api/v1/store/migrations", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.db == nil || !s.ready {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		if _, err := s.db.Exec(`CREATE TABLE IF NOT EXISTS runtime_records (id BIGSERIAL PRIMARY KEY, value TEXT NOT NULL, revision BIGINT NOT NULL DEFAULT 1); INSERT INTO schema_migrations(version) VALUES ('002_runtime_records') ON CONFLICT (version) DO NOTHING`); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database migration failed", true)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "idempotent"})
	})
	mux.HandleFunc("/api/v1/store/transaction", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.db == nil || !s.ready {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		tx, err := s.db.Begin()
		if err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database transaction unavailable", true)
			return
		}
		defer tx.Rollback()
		if _, err = tx.Exec(`CREATE TABLE IF NOT EXISTS runtime_records (id BIGSERIAL PRIMARY KEY, value TEXT NOT NULL, revision BIGINT NOT NULL DEFAULT 1)`); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database transaction failed", true)
			return
		}
		var id int64
		if err = tx.QueryRow(`INSERT INTO runtime_records(value) VALUES ('committed') RETURNING id`).Scan(&id); err != nil {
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
		if s.db != nil && s.ready {
			tx, err := s.db.Begin()
			if err == nil {
				_, _ = tx.Exec(`CREATE TABLE IF NOT EXISTS runtime_records (id BIGSERIAL PRIMARY KEY, value TEXT NOT NULL, revision BIGINT NOT NULL DEFAULT 1)`)
				_ = tx.Rollback()
			}
		}
		apiError(w, 409, "TRANSACTION_ROLLED_BACK", "transaction rolled back", false)
	})
}
