package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerSYS04) }

func registerSYS04(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-04"
	mux.HandleFunc("/api/v1/system/queues/enqueue", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := map[string]string{}
		_ = json.NewDecoder(r.Body).Decode(&input)
		actor := r.Header.Get("X-Actor")
		if actor == "" {
			actor = "system"
		}
		s.mu.Lock()
		s.queues = append(s.queues, input)
		s.recordLocked(actor, "queue", "enqueued", map[string]string{"payload": input["payload"]})
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"status": "queued"})
	})
	mux.HandleFunc("/api/v1/system/reminders", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (7.8.4, 9.3.6-9.3.7): reminder creation records an
		// append-only audit event and exposes the resulting reminder state.
		if r.Method == http.MethodPost {
			input := map[string]string{}
			_ = json.NewDecoder(r.Body).Decode(&input)
			if input["due_at"] == "" {
				jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
				return
			}
			s.mu.Lock()
			s.reminders = append(s.reminders, input)
			s.recordLocked(r.Header.Get("X-Actor"), "reminder", "created", nil)
			s.mu.Unlock()
			jsonResponse(w, 201, map[string]string{"status": "scheduled"})
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		out := append([]map[string]string{}, s.reminders...)
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"reminders": out})
	})
	mux.HandleFunc("/api/v1/system/actionlog", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (9.7.1-9.7.4): audit reads are observable, while the
		// append-only state has no mutation route.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		events := append([]auditEvent{}, s.audit...)
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"events": events})
	})
	mux.HandleFunc("/api/v1/system/smtp/check", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, 503, map[string]string{"error": "MAIL_TEMPORARILY_UNAVAILABLE"})
	})
}
