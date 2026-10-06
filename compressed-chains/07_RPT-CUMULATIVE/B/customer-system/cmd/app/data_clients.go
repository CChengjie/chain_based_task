package main

import (
	"net/http"
	"strings"
)

func init() { registrations = append(registrations, registerDATAClients) }

func registerDATAClients(s *state, mux *http.ServeMux) {
	// DATA work-order 12.11-12.16: grants and revocation live on the server.
	admin := func(w http.ResponseWriter, r *http.Request) (string, bool) {
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return "", false
		}
		if !s.permitted(actor, "platform_administrator") && s.users[actor].ActorType != "platform_administrator" {
			apiError(w, http.StatusForbidden, "FORBIDDEN", "insufficient authority", false)
			return "", false
		}
		return actor, true
	}
	mux.HandleFunc("/api/v1/admin/integration-clients", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := admin(w, r); !ok {
			return
		}
		items := make([]integrationClient, 0, len(s.integrationClients))
		for _, entry := range s.integrationClients {
			items = append(items, entry)
		}
		dataListResponse(w, r, dataListRows(items), dataListSpec{Fields: map[string]string{"client_id": "string", "active": "boolean"}, Sortable: map[string]bool{"client_id": true, "registered_at": true}, DefaultSort: "client_id", ID: "client_id"})
	})
	mux.HandleFunc("/api/v1/admin/integration-clients/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/admin/integration-clients/"), "/")
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := admin(w, r)
		if !ok {
			return
		}
		if len(parts) != 2 || (parts[1] != "revoke" && parts[1] != "reinstate") {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "client operation not found", false)
			return
		}
		entry, exists := s.integrationClients[parts[0]]
		if !exists {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "client not found", false)
			return
		}
		entry.Active = parts[1] == "reinstate"
		s.integrationClients[parts[0]] = entry
		s.recordLocked(actor, parts[0], "integration_client."+parts[1], sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "integration_client", "after_values": sysAuditSnapshot(entry)}))
		jsonResponse(w, http.StatusOK, entry)
	})
}
