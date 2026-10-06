package main

import (
	"encoding/json"
	"net/http"
	"sort"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYSSession) }

func registerSYSSession(s *state, mux *http.ServeMux) {
	// SYS work-order 8.6-8.10 and 9.1-9.14: the canonical session API.
	mux.HandleFunc("/api/v1/session", func(w http.ResponseWriter, r *http.Request) {
		switch r.Method {
		case http.MethodGet:
			s.mu.Lock()
			actor := actorFrom(r, s)
			projection := s.sessionProjection(actor)
			if actor != "" {
				projection["csrf_token"] = sessionCSRF(sessionToken(r))
			}
			s.mu.Unlock()
			jsonResponse(w, http.StatusOK, projection)
		case http.MethodPost:
			var input struct {
				Identifier string `json:"login_identifier"`
				Password   string `json:"password"`
			}
			if json.NewDecoder(r.Body).Decode(&input) != nil {
				jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
				return
			}
			s.mu.Lock()
			var account user
			for _, candidate := range s.users {
				if strings.EqualFold(candidate.Email, input.Identifier) || candidate.LoginIdentifier == strings.ToLower(input.Identifier) {
					account = candidate
					break
				}
			}
			if !account.Active || !passwordMatches(account, input.Password) {
				s.mu.Unlock()
				jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
				return
			}
			token, err := newSessionToken()
			if err != nil {
				s.mu.Unlock()
				apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "session unavailable", true)
				return
			}
			now := time.Now()
			s.sessions[token] = account.Email
			s.sessionTimes[token] = sessionLifetime{CreatedAt: now, LastUsed: now}
			projection := s.sessionProjection(account.Email)
			projection["csrf_token"] = sessionCSRF(token)
			s.recordLocked(account.Email, "session", "created", sysRequestAuditMetadata(w, r, nil))
			if s.dbErr != nil {
				s.mu.Unlock()
				apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "session persistence unavailable", true)
				return
			}
			s.mu.Unlock()
			http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: token, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
			jsonResponse(w, http.StatusOK, projection)
		case http.MethodDelete:
			s.mu.Lock()
			actor := actorFrom(r, s)
			if actor == "" {
				s.mu.Unlock()
				jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
				return
			}
			token := sessionToken(r)
			delete(s.sessions, token)
			delete(s.sessionTimes, token)
			s.recordLocked(actor, "session", "revoked", sysRequestAuditMetadata(w, r, nil))
			if s.dbErr != nil {
				s.mu.Unlock()
				apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "session persistence unavailable", true)
				return
			}
			s.mu.Unlock()
			http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: "", Path: "/", MaxAge: -1, HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
			jsonResponse(w, http.StatusOK, map[string]string{"status": "revoked"})
		default:
			w.Header().Set("Allow", "GET, POST, DELETE")
			jsonResponse(w, http.StatusMethodNotAllowed, map[string]string{"error": "METHOD_NOT_ALLOWED"})
		}
	})
}

func (s *state) sessionProjection(actor string) map[string]any {
	if actor == "" {
		return map[string]any{"actor_id": nil, "display_name": "Public visitor", "application_roles": []string{"public_visitor"}, "department_codes": []string{}, "district_codes": []string{}, "capabilities": []string{}}
	}
	account := s.users[actor]
	roles := []string{}
	for _, role := range []string{"constituent", "service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer"} {
		if s.roles[actor][role] || (role == "constituent" && account.ActorType == "constituent") {
			roles = append(roles, role)
		}
	}
	capabilities := []string{}
	for permission, allowed := range s.roles[actor] {
		if allowed {
			capabilities = append(capabilities, permission)
		}
	}
	sort.Strings(capabilities)
	departments := append([]string{}, account.DepartmentCodes...)
	if len(departments) == 0 && account.Department != "" {
		departments = append(departments, account.Department)
	}
	id := account.ID
	if id == "" {
		id = account.Email
	}
	return map[string]any{"actor_id": id, "display_name": account.DisplayName, "application_roles": roles, "department_codes": departments, "district_codes": append([]string{}, account.DistrictCodes...), "capabilities": capabilities}
}
