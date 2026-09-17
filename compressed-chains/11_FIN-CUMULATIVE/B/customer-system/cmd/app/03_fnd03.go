package main

import "net/http"

func init() { registrations = append(registrations, registerFND03) }

func registerFND03(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-03"
	mux.HandleFunc("/metrics", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/plain")
		_, _ = w.Write([]byte("c311_requests_total 1\n"))
	})
	mux.HandleFunc("/api/v1/runtime/config/check", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "valid", "error_contract": "typed"})
	})
	mux.HandleFunc("/api/v1/runtime/error", func(w http.ResponseWriter, _ *http.Request) {
		jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
	})
}
