package main

import (
	"encoding/json"
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerSYS05) }

func registerSYS05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-05"
	mux.HandleFunc("/api/v1/system/attachments", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-05 (7.7.1, 9.4.1-9.4.4): attachment metadata is validated
		// before it is associated, and downloads are checked at request time.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := attachment{}
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.ID == "" || input.Name == "" || input.Owner == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		s.attachments[input.ID] = input
		s.recordLocked(actorFrom(r, s), input.ID, "attachment.created", map[string]string{"name": input.Name})
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"attachment_id": input.ID})
	})
	mux.HandleFunc("/api/v1/system/attachments/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/system/attachments/")
		s.mu.Lock()
		item, ok := s.attachments[id]
		actor := actorFrom(r, s)
		s.mu.Unlock()
		if !ok || (actor != item.Owner && actor != "platform-admin") {
			forbidden(w)
			return
		}
		jsonResponse(w, 200, map[string]string{"attachment_id": item.ID, "name": item.Name, "sensitivity": item.Sensitivity})
	})
	mux.HandleFunc("/api/v1/system/expressions/evaluate", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-05 (6.5.3): reject host/network escape expressions before evaluation.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		expression := r.URL.Query().Get("expression")
		if strings.Contains(expression, "os.") || strings.Contains(expression, "exec") || strings.Contains(expression, "http") {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		jsonResponse(w, 200, map[string]string{"result": "safe"})
	})
	mux.HandleFunc("/api/v1/system/reports", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		allowed := actor == "platform-admin" || s.permitted(actor, "system.reports.read")
		s.mu.Unlock()
		if !allowed {
			forbidden(w)
			return
		}
		jsonResponse(w, 200, map[string]any{"reports": []string{"system-summary"}})
	})
}
