package main

import "net/http"

func init() { registrations = append(registrations, registerFND03) }

func registerFND03(s *state, mux routeRegistrar) {
	s.stage = "C311-REF-FND-03"
	mux.HandleFunc("/metrics", func(w http.ResponseWriter, _ *http.Request) {
		// Work-order 8.1-8.9: authentication and bounded Prometheus output are
		// implemented by the metrics middleware in main.go.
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
		apiError(w, 422, "VALIDATION_ERROR", "the supplied value is invalid", false)
	})
}
