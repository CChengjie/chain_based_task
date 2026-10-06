package main

import (
	"encoding/json"
	"net/http"
	"sort"
	"strings"
	"time"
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
		if r.Method != http.MethodGet && r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodGet)
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		registrationActor, authorized := admin(w, r)
		if !authorized {
			return
		}
		if r.Method == http.MethodPost {
			var body struct {
				ClientID  string   `json:"client_id"`
				Scopes    []string `json:"granted_scopes"`
				AccountID string   `json:"scope_account_id"`
			}
			if json.NewDecoder(http.MaxBytesReader(w, r.Body, 1048576)).Decode(&body) != nil || body.ClientID == "" || strings.ContainsAny(body.ClientID, "/ ") || len(body.Scopes) == 0 {
				apiError(w, 422, "VALIDATION_ERROR", "invalid client registration", false)
				return
			}
			if _, exists := s.integrationClients[body.ClientID]; exists {
				apiError(w, 409, "CONFLICT", "client already registered", false)
				return
			}
			account, exists := rptPrivacyAccount(s, body.AccountID)
			if !exists || !s.users[account].Active || !rptAuthor(s, account) {
				apiError(w, 422, "VALIDATION_ERROR", "authorized scope account required", false)
				return
			}
			for _, scope := range body.Scopes {
				if scope != "crm.export" && scope != "service_requests.write" {
					apiError(w, 422, "VALIDATION_ERROR", "unsupported registered scope", false)
					return
				}
			}
			entry := integrationClient{ID: body.ClientID, Scopes: body.Scopes, Active: true, RegisteredAt: time.Now().UTC().Format(time.RFC3339)}
			s.integrationClients[body.ClientID] = entry
			s.values["rpt.integration.scope."+body.ClientID] = account
			s.recordLocked(registrationActor, body.ClientID, "integration_client.registered", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "integration_client"}))
			if _, durable := s.integrationClients[body.ClientID]; !durable {
				apiError(w, 503, "COMMIT_FAILED", "client registration failed", true)
				return
			}
			jsonResponse(w, 201, entry)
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
		if len(parts) != 2 || (parts[1] != "revoke" && parts[1] != "reinstate" && parts[1] != "scope" && parts[1] != "grants") {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "client operation not found", false)
			return
		}
		entry, exists := s.integrationClients[parts[0]]
		if !exists {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "client not found", false)
			return
		}

		if parts[1] == "grants" {
			var body struct {
				Scopes []string `json:"granted_scopes"`
			}
			decoder := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1048576))
			decoder.DisallowUnknownFields()
			if decoder.Decode(&body) != nil || len(body.Scopes) == 0 || len(body.Scopes) > 2 {
				apiError(w, 422, "VALIDATION_ERROR", "supported grants required", false)
				return
			}
			seen := map[string]bool{}
			for _, scope := range body.Scopes {
				if (scope != "crm.export" && scope != "service_requests.write") || seen[scope] {
					apiError(w, 422, "VALIDATION_ERROR", "unsupported or duplicate grant", false)
					return
				}
				seen[scope] = true
			}
			snapshot, _ := json.Marshal(s.persisted())
			entry.Scopes = append([]string{}, body.Scopes...)
			sort.Strings(entry.Scopes)
			s.integrationClients[entry.ID] = entry
			s.recordLocked(actor, entry.ID, "integration_client.grants.updated", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "integration_client", "after_values": sysAuditSnapshot(entry)}))
			if s.dbErr != nil {
				var prior persistedState
				if json.Unmarshal(snapshot, &prior) == nil {
					s.restore(prior)
				}
				apiError(w, 503, "COMMIT_FAILED", "grant update failed", true)
				return
			}
			jsonResponse(w, 200, entry)
			return
		}
		if parts[1] == "scope" {
			var body struct {
				AccountID string `json:"scope_account_id"`
			}
			if json.NewDecoder(http.MaxBytesReader(w, r.Body, 1048576)).Decode(&body) != nil {
				apiError(w, 422, "VALIDATION_ERROR", "scope account required", false)
				return
			}
			account, valid := rptPrivacyAccount(s, body.AccountID)
			if !valid || !s.users[account].Active || !rptAuthor(s, account) {
				apiError(w, 422, "VALIDATION_ERROR", "authorized scope account required", false)
				return
			}
			s.values["rpt.integration.scope."+parts[0]] = account
			s.recordLocked(actor, parts[0], "integration_client.scope.updated", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "integration_client"}))
			jsonResponse(w, 200, entry)
			return
		}
		entry.Active = parts[1] == "reinstate"
		s.integrationClients[parts[0]] = entry
		s.recordLocked(actor, parts[0], "integration_client."+parts[1], sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "integration_client", "after_values": sysAuditSnapshot(entry)}))
		jsonResponse(w, http.StatusOK, entry)
	})
}
