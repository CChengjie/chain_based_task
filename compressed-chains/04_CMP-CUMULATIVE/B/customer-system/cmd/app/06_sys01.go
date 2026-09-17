package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerSYS01) }

func registerSYS01(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-01"
	mux.HandleFunc("/api/v1/system/roles/grant", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct{ Actor, Permission string }{}
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.Actor == "" || input.Permission == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		if s.roles[input.Actor] == nil {
			s.roles[input.Actor] = map[string]bool{}
		}
		s.roles[input.Actor][input.Permission] = true
		s.recordLocked("platform-admin", input.Actor, "role.granted", map[string]string{"permission": input.Permission})
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]string{"status": "granted"})
	})
	mux.HandleFunc("/api/v1/system/roles/revoke", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct{ Actor, Permission string }{}
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.Actor == "" || input.Permission == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		delete(s.roles[input.Actor], input.Permission)
		s.recordLocked("platform-admin", input.Actor, "role.revoked", map[string]string{"permission": input.Permission})
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]string{"status": "revoked"})
	})
	mux.HandleFunc("/api/v1/system/users", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := user{}
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.Email == "" || input.Password == "" || input.Department == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		s.users[input.Email] = input
		s.recordLocked("platform-admin", input.Email, "user.created", nil)
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"email": input.Email})
	})
	mux.HandleFunc("/api/v1/system/protected", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		allowed := s.permitted(actorFrom(r, s), "system.read")
		s.mu.Unlock()
		if !allowed {
			forbidden(w)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "allowed"})
	})
}
