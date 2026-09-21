package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerSYS03) }

func registerSYS03(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-03"
	mux.HandleFunc("/api/v1/system/settings", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPut {
			// Work-order SYS-03 (7.1, 10.7): settings writes are server-authorized;
			// versioning is exposed so callers can detect stale writes.
			input := struct{ Key, Value string }{}
			if json.NewDecoder(r.Body).Decode(&input) != nil || input.Key == "" {
				jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
				return
			}
			s.mu.Lock()
			actor := actorFrom(r, s)
			if actor != "platform-admin" && !s.permitted(actor, "system.settings.write") {
				s.mu.Unlock()
				forbidden(w)
				return
			}
			s.values[input.Key] = input.Value
			s.revision++
			s.recordLocked(actor, input.Key, "setting.updated", nil)
			revision := s.revision
			s.mu.Unlock()
			jsonResponse(w, 200, map[string]any{"status": "stored", "revision": revision})
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		key := r.URL.Query().Get("key")
		s.mu.Lock()
		value := s.values[key]
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]string{"key": key, "value": value})
	})
	mux.HandleFunc("/api/v1/system/applications", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]any{"applications": []string{"one", "admin"}})
	})
	mux.HandleFunc("/api/v1/system/labels", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-03 (6.7.1-6.7.3): locale selection has an explicit English fallback.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		locale := r.URL.Query().Get("locale")
		if locale == "de" {
			jsonResponse(w, 200, map[string]string{"label": "Systemverwaltung", "locale": "de"})
			return
		}
		jsonResponse(w, 200, map[string]string{"label": "System", "locale": "en"})
	})
}
