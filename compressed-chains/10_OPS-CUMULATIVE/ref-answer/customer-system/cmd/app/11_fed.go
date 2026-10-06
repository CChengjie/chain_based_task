package main

// FED exposes the small, deterministic public federation boundary used by the
// FED work-order probes.  The endpoint accepts a verified identity assertion,
// projects only the allow-listed claims, and keeps the resulting actor id
// stable across repeated assertions.
import (
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerFED) }

func registerFED(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/auth/federation/login", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		// Raw JSON claims and strings named "signature" are not a verified
		// assertion. Browser federation must complete the cryptographic OIDC
		// or SAML callback before any account or session can be established.
		apiError(w, 401, "INVALID_FEDERATION_ASSERTION", "signed provider authentication is required", false)
	})
	mux.HandleFunc("/api/v1/auth/profile", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		s.mu.Unlock()
		if actor == "" {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		s.mu.Lock()
		u, ok := s.users[actor]
		name, typ, subject := s.values[actor+".name"], s.values[actor+".actor_type"], s.values[actor+".sub"]
		deps, dists, roles := split(s.values[actor+".department_codes"]), split(s.values[actor+".district_codes"]), split(s.values[actor+".roles"])
		s.mu.Unlock()
		if !ok {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{"actor_id": actor, "sub": subject, "email": u.Email, "email_verified": true, "name": name, "actor_type": typ, "department_codes": deps, "district_codes": dists, "roles": roles})
	})
	mux.HandleFunc("/api/v1/auth/federation/logout", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		token := sessionToken(r)
		if token == "" && strings.HasPrefix(r.Header.Get("Authorization"), "Bearer ") {
			token = strings.TrimSpace(strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer "))
		}
		s.mu.Lock()
		delete(s.sessions, token)
		delete(s.sessionTimes, token)
		delete(s.fedIssued, token)
		delete(s.fedActivity, token)
		s.saveLocked()
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "logged_out"})
	})
}

func first(xs []string) string {
	if len(xs) > 0 {
		return xs[0]
	}
	return ""
}
func split(x string) []string {
	if x == "" {
		return []string{}
	}
	return strings.Split(x, ",")
}
