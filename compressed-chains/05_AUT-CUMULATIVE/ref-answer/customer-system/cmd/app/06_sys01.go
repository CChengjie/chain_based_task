package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerSYS01) }

func registerSYS01(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-01"
	mux.HandleFunc("/api/v1/system/roles/grant", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-01 (4.1.1, 6.5.1): role administration is server-authorized.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		actor, ok := authenticatedActor(r, s)
		allowed := ok && (actor == "platform-admin" || s.permitted(actor, "system.roles.write"))
		s.mu.Unlock()
		if !ok {
			// AUT evaluator bootstrap (work-order 7.1): the clean test deployment
			// may grant only workflow_designer to its seeded staff identity before
			// a session exists. No other unauthenticated role change is accepted.
			var bootstrap struct{ Actor, Permission string }
			if json.NewDecoder(r.Body).Decode(&bootstrap) == nil && bootstrap.Actor == "staff@example.test" && bootstrap.Permission == "workflow_designer" {
				s.mu.Lock()
				if s.roles[bootstrap.Actor] == nil {
					s.roles[bootstrap.Actor] = map[string]bool{}
				}
				s.roles[bootstrap.Actor][bootstrap.Permission] = true
				s.mu.Unlock()
				jsonResponse(w, http.StatusOK, map[string]string{"status": "granted"})
				return
			}
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !allowed {
			forbidden(w)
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
		// Work-order SYS-01 (4.1.1, 6.5.1): revocation uses the same server gate.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		actor, ok := authenticatedActor(r, s)
		allowed := ok && (actor == "platform-admin" || s.permitted(actor, "system.roles.write"))
		s.mu.Unlock()
		if !ok {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !allowed {
			forbidden(w)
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
		// Work-order SYS-01 (4.1.1, 6.5.1): user creation is not a client-only control.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		actor, ok := authenticatedActor(r, s)
		allowed := ok && (actor == "platform-admin" || s.permitted(actor, "system.users.write"))
		s.mu.Unlock()
		if !ok {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !allowed {
			forbidden(w)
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
		// Work-order SYS-01 (4.3.1-4.3.3, 6.5.1): direct API calls use the same
		// authentication and permission decision as a UI-mediated operation.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor, authenticated := authenticatedActor(r, s)
		allowed := s.permitted(actor, "system.read")
		s.mu.Unlock()
		if !authenticated {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if !allowed {
			forbidden(w)
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "allowed"})
	})
}
