package main

import (
	"crypto/sha256"
	"encoding/hex"
	"net/http"
	"time"
)

type serviceRequest struct {
	ID                  string         `json:"id"`
	Requester           map[string]any `json:"requester"`
	ServiceType         string         `json:"service_type"`
	Summary             string         `json:"summary"`
	Status              string         `json:"status"`
	ExternalWorkOrderID string         `json:"external_work_order_id,omitempty"`
	ExternalStatusURL   string         `json:"external_status_url,omitempty"`
	ExternalVersion     int            `json:"external_version,omitempty"`
	Version             int            `json:"version"`
	UpdatedAt           string         `json:"updated_at"`
	CustomFields        map[string]any `json:"custom_fields,omitempty"`
}

type idempotencyRecord struct {
	Fingerprint string `json:"fingerprint"`
	RequestID   string `json:"request_id"`
}

type integrationClient struct {
	ID           string   `json:"client_id"`
	Scopes       []string `json:"granted_scopes"`
	Active       bool     `json:"active"`
	RegisteredAt string   `json:"registered_at"`
}

func requestFingerprint(body []byte) string {
	sum := sha256.Sum256(body)
	return hex.EncodeToString(sum[:])
}

func (s *state) persisted() persistedState {
	return persistedState{
		DomainEvents: s.domainEvents, DomainFingerprints: s.domainFingerprints, DomainCursorKey: s.domainCursorKey,
		Values: s.values, Roles: s.roles, Sessions: s.sessions, FedIssued: s.fedIssued, FedActivity: s.fedActivity, SessionTimes: s.sessionTimes,
		Users: s.users, ResetTokens: s.resetTokens, Attachments: s.attachments,
		Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision,
		ServiceRequests: s.serviceRequests, Idempotency: s.idempotency,
		NextRequest: s.nextRequest, EventVersions: s.eventVersions,
		IntegrationClients: s.integrationClients,
		Imports:            s.imports, ImportedEmails: s.importedEmails,
		SinkReceipts: s.sinkReceipts,
		CMPRequests:  s.cmpRequests, CMPFields: s.cmpFields, Namespaces: s.namespaces,
		Pages: s.pages, Charts: s.charts, Comments: s.comments, Categories: s.categories,
		Modules: s.modules, Records: s.records, Revisions: s.revisions,
		Workflows: s.workflows, Executions: s.executions,
	}
}

func (s *state) lookupIntegrationClient(id string) (bool, []string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	entry, ok := s.integrationClients[id]
	return ok && entry.Active, append([]string(nil), entry.Scopes...)
}

func (s *state) ensureIntegrationClient() {
	if s.integrationClients == nil {
		s.integrationClients = map[string]integrationClient{}
	}
	if len(s.integrationClients) == 0 {
		s.integrationClients["city311-records-office"] = integrationClient{ID: "city311-records-office", Scopes: []string{"crm.export"}, Active: true, RegisteredAt: time.Now().UTC().Format(time.RFC3339)}
	}
}

// Compatibility name used by the DATA API boundary tests.
func registerDATANotFound(mux *http.ServeMux) { registerSYSUnknownAPI(mux) }
