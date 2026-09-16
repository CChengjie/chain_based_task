package main

import "net/http"

func init() { registrations = append(registrations, registerFND04) }

func registerFND04(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-04"
	mux.HandleFunc("/api/v1/store/migrations", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "idempotent"})
	})
	mux.HandleFunc("/api/v1/store/transaction", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		s.revision++
		s.recordLocked("system", "store", "commit", nil)
		revision := s.revision
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"status": "committed", "revision": revision})
	})
	mux.HandleFunc("/api/v1/store/transaction/fail", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, 409, map[string]string{"error": "TRANSACTION_ROLLED_BACK"})
	})
}
