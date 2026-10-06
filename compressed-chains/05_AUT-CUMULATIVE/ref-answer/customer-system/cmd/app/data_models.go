package main

import "net/http"

type dataModelField struct {
	Name     string `json:"name"`
	Type     string `json:"type"`
	Required bool   `json:"required"`
	Unique   bool   `json:"unique"`
}

type dataModel struct {
	Key    string           `json:"key"`
	Fields []dataModelField `json:"fields"`
}

func dataField(name, kind string, required, unique bool) dataModelField {
	return dataModelField{Name: name, Type: kind, Required: required, Unique: unique}
}

// DATA work-order 4.3-4.5, 4.17: published schemas for the ten required record kinds.
// The current state store does not yet enforce these schemas; the DAL remains partial.
func declaredDATAModels() []dataModel {
	return []dataModel{
		{Key: "account", Fields: []dataModelField{
			dataField("account_id", "TEXT", true, true), dataField("email", "TEXT", true, true),
			dataField("display_name", "TEXT", true, false), dataField("actor_type", "TEXT", true, false),
			dataField("active", "BOOLEAN", true, false), dataField("roles", "JSON", false, false),
		}},
		{Key: "audit_event", Fields: []dataModelField{
			dataField("event_id", "TEXT", true, true), dataField("actor_id", "REFERENCE", false, false),
			dataField("object", "TEXT", true, false), dataField("action", "TEXT", true, false),
			dataField("occurred_at", "DATETIME", true, false), dataField("metadata", "JSON", false, false),
		}},
		{Key: "publication", Fields: []dataModelField{
			dataField("publication_id", "TEXT", true, true), dataField("kind", "TEXT", true, false),
			dataField("version", "INTEGER", true, false), dataField("content", "JSON", false, false),
		}},
		{Key: "integration", Fields: []dataModelField{
			dataField("integration_id", "TEXT", true, true), dataField("kind", "TEXT", true, false),
			dataField("configuration", "JSON", false, false),
		}},
		{Key: "integration_client", Fields: []dataModelField{
			dataField("client_id", "TEXT", true, true), dataField("active", "BOOLEAN", true, false),
			dataField("granted_scopes", "JSON", true, false),
		}},
		{Key: "mail_delivery", Fields: []dataModelField{
			dataField("delivery_id", "TEXT", true, true), dataField("recipient", "TEXT", true, false),
			dataField("status", "TEXT", true, false), dataField("attempts", "INTEGER", true, false),
		}},
		{Key: "attachment", Fields: []dataModelField{
			dataField("attachment_id", "TEXT", true, true), dataField("owner_id", "REFERENCE", false, false),
			dataField("filename", "TEXT", true, false), dataField("media_type", "TEXT", true, false),
		}},
		{Key: "operation", Fields: []dataModelField{
			dataField("operation_id", "TEXT", true, true), dataField("kind", "TEXT", true, false),
			dataField("status", "TEXT", true, false), dataField("created_at", "DATETIME", true, false),
		}},
		{Key: "sink_message", Fields: []dataModelField{
			dataField("receipt_id", "TEXT", true, true), dataField("message_id", "TEXT", false, false),
			dataField("outcome", "TEXT", true, false), dataField("received_at", "DATETIME", true, false),
		}},
		{Key: "domain_event", Fields: []dataModelField{
			dataField("event_id", "TEXT", true, true), dataField("resource_type", "TEXT", true, false),
			dataField("resource_id", "TEXT", true, false), dataField("change_kind", "TEXT", true, false),
			dataField("occurred_at", "DATETIME", true, false),
		}},
	}
}

func init() { registrations = append(registrations, registerDATAModels) }

func registerDATAModels(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/gateway/models", func(w http.ResponseWriter, r *http.Request) {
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
		jsonResponse(w, http.StatusOK, map[string]any{"models": declaredDATAModels()})
	})
}
