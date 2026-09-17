package main

import "net/http"

func init() { registrations = append(registrations, registerFND05) }

func registerFND05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-05"
	mux.HandleFunc("/api/v1/build/codegen", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "deterministic", "digest": "c311-def-v1"})
	})
	mux.HandleFunc("/api/v1/locale/message", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		locale := r.URL.Query().Get("locale")
		if locale == "de" {
			jsonResponse(w, 200, map[string]string{"message": "Bereit", "locale": "de"})
			return
		}
		jsonResponse(w, 200, map[string]string{"message": "Ready", "locale": "en"})
	})
	mux.HandleFunc("/assets/app.js", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/javascript")
		_, _ = w.Write([]byte("window.c311RefStage=true;"))
	})
}
