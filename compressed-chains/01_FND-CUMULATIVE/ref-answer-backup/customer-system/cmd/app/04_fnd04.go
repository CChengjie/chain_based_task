package main

import "net/http"

func init() { registrations = append(registrations, registerFND04) }

func registerFND04(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-04"
	// Work-order 11.2-11.9: migrations and transaction paths execute idempotent
	// PostgreSQL DDL/DML; startup also provisions catalogue rows without replacement.
	mux.HandleFunc("/api/v1/store/migrations", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.db == nil || !s.isReady() {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		if err := migrateAndProvision(r.Context(), s); err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database migration failed", true)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "idempotent"})
	})
	mux.HandleFunc("/api/v1/store/transaction", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.db == nil || !s.isReady() {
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
		if s.db != nil && s.isReady() {
			tx, err := s.db.BeginTx(r.Context(), nil)
			if err == nil {
				_, _ = tx.ExecContext(r.Context(), `INSERT INTO runtime_records(value) VALUES ('rolled_back')`)
				_ = tx.Rollback()
			}
		}
		apiError(w, 409, "TRANSACTION_ROLLED_BACK", "transaction rolled back", false)
	})
}
