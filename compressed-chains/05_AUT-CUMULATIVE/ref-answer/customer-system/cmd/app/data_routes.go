package main

import "net/http"

type dataRoute struct {
	Method      string `json:"method"`
	Path        string `json:"path"`
	AuthMode    string `json:"authentication_mode"`
	RateLimited bool   `json:"rate_limited"`
}

func init() { registrations = append(registrations, registerDATARoutes) }

func registerDATARoutes(s *state, mux *http.ServeMux) {
	// DATA work-order 9.10-9.11: the catalog itself is administrator-only.
	// This inventory is limited to DATA routes until inherited route registration
	// is centralized; the response explicitly reports that limitation.
	mux.HandleFunc("/api/gateway/routes", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !s.permitted(actor, "platform_administrator") && s.users[actor].ActorType != "platform_administrator" {
			apiError(w, http.StatusForbidden, "FORBIDDEN", "insufficient authority", false)
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{
			"complete": false,
			"routes": []dataRoute{
				{Method: http.MethodGet, Path: "/api/docs", AuthMode: "public"},
				{Method: http.MethodGet, Path: "/api/gateway/models", AuthMode: "platform_administrator_session"},
				{Method: http.MethodGet, Path: "/api/gateway/routes", AuthMode: "platform_administrator_session"},
				{Method: http.MethodPost, Path: "/api/gateway/sink/{sink_key}", AuthMode: "signed_message"},
				{Method: http.MethodGet, Path: "/api/gateway/sink/{sink_key}/messages", AuthMode: "platform_administrator_session"},
				{Method: http.MethodGet, Path: "/api/v1/staff/audit-events", AuthMode: "staff_session"},
				{Method: http.MethodGet, Path: "/api/v1/export/accounts", AuthMode: "integration_bearer", RateLimited: true},
				{Method: http.MethodGet, Path: "/api/v1/export/audit-events", AuthMode: "integration_bearer", RateLimited: true},
				{Method: http.MethodGet, Path: "/api/v1/admin/integration-clients", AuthMode: "platform_administrator_session"},
				{Method: http.MethodGet, Path: "/api/v1/admin/imports", AuthMode: "platform_administrator_session"},
				{Method: http.MethodPost, Path: "/api/v1/admin/imports", AuthMode: "platform_administrator_session"},
				{Method: http.MethodGet, Path: "/api/v1/operations/{operation_id}", AuthMode: "session"},
				{Method: http.MethodPost, Path: "/api/v1/admin/integration-clients/{client_id}/revoke", AuthMode: "platform_administrator_session"},
				{Method: http.MethodPost, Path: "/api/v1/admin/integration-clients/{client_id}/reinstate", AuthMode: "platform_administrator_session"},
			},
		})
	})
}
