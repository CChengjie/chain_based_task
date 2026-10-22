package main

import (
	"encoding/json"
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerSYS03) }

func registerSYS03(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-03"
	mux.HandleFunc("/api/v1/system/settings", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPut {
			// Work-order SYS-03 (7.1, 10.7): settings writes are server-authorized;
			// versioning is exposed so callers can detect stale writes.
			input := struct {
				Key, Value string
				Version    *int
			}{}
			if json.NewDecoder(r.Body).Decode(&input) != nil || input.Key == "" {
				jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
				return
			}
			s.mu.Lock()
			actor := actorFrom(r, s)
			if actor == "" {
				s.mu.Unlock()
				apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
				return
			}
			if !s.hasRole(actor, "platform_administrator") {
				s.mu.Unlock()
				forbidden(w)
				return
			}
			if input.Version != nil && *input.Version != s.revision {
				current := s.revision
				s.mu.Unlock()
				jsonResponse(w, http.StatusConflict, map[string]any{"error": "VERSION_CONFLICT", "current_version": current, "retryable": false})
				return
			}
			s.values["legacy-setting/"+input.Key] = input.Value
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
		if _, ok := requireRoleLocked(w, r, s, "platform_administrator"); !ok {
			s.mu.Unlock()
			return
		}
		if !safeAuditField(key) {
			s.mu.Unlock()
			apiError(w, 404, "NOT_FOUND", "setting not found", false)
			return
		}
		value := s.values["legacy-setting/"+key]
		if value == "" && !strings.Contains(key, "/") {
			value = s.values[key]
		}
		s.mu.Unlock()
		s.mu.Lock()
		revision := s.revision
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"key": key, "value": value, "version": revision})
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
		if locale == "es" {
			jsonResponse(w, 200, map[string]string{"label": "Administracion del sistema", "locale": "es"})
			return
		}
		if locale == "vi" {
			jsonResponse(w, 200, map[string]string{"label": "Quan tri he thong", "locale": "vi"})
			return
		}
		if locale == "de" {
			jsonResponse(w, 200, map[string]string{"label": "Systemverwaltung", "locale": "de"})
			return
		}
		jsonResponse(w, 200, map[string]string{"label": "System", "locale": "en"})
	})
}
