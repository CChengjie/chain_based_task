package app

// The declared data models of provision 4.3.
//
// Provision 4.3 requires "a declared data model for each kind of record the product holds" and the
// work order never says which kinds those are. The list below is read off the accepted system's own
// state: every member of CityState is one kind of record the product holds, plus the kinds this
// delivery introduces. See REPORT.md finding F-15 and decision log D-05.

import "context"

func declareProductModels(ctx context.Context, dal *DAL) error {
	for _, model := range productModels() {
		if err := dal.DeclareModel(ctx, model); err != nil {
			return err
		}
	}
	return nil
}

func productModels() []Model {
	return []Model{
		// Kinds the accepted system already holds. They are declared so that provision 4.3 is met
		// for every kind of record the product holds, and marked Managed because their storage is
		// the accepted system's singleton state rather than this layer. Moving them would rewrite
		// every operation B/current-system.md describes, which provision 1.2 protects.
		{Name: "account", Managed: true, Fields: []ModelField{
			{Name: "account_id", Type: FieldText, Required: true, Unique: true},
			{Name: "actor_type", Type: FieldText, Required: true},
			{Name: "email", Type: FieldText, Required: true, Unique: true},
			{Name: "display_name", Type: FieldText, Required: true},
			{Name: "preferred_language", Type: FieldText, Required: true},
			{Name: "active", Type: FieldBoolean, Required: true},
			{Name: "roles", Type: FieldJSON},
			{Name: "department_codes", Type: FieldJSON},
			{Name: "district_codes", Type: FieldJSON},
			{Name: "contact_category", Type: FieldText},
			{Name: "email_opt_out", Type: FieldBoolean},
		}},
		{Name: "audit_event", Managed: true, Fields: []ModelField{
			{Name: "event_id", Type: FieldText, Required: true, Unique: true},
			{Name: "entity_type", Type: FieldText, Required: true},
			{Name: "entity_id", Type: FieldText, Required: true},
			{Name: "event_type", Type: FieldText, Required: true},
			{Name: "actor_type", Type: FieldText, Required: true},
			{Name: "actor_id", Type: FieldReference},
			{Name: "occurred_at", Type: FieldDateTime, Required: true},
			{Name: "source_channel", Type: FieldText, Required: true},
			{Name: "correlation_id", Type: FieldText, Required: true},
			{Name: "before_values", Type: FieldJSON},
			{Name: "after_values", Type: FieldJSON},
		}},
		{Name: "administered_record", Managed: true, Fields: []ModelField{
			{Name: "record_key", Type: FieldText, Required: true, Unique: true},
			{Name: "kind", Type: FieldText, Required: true},
			{Name: "draft", Type: FieldJSON},
			{Name: "published", Type: FieldJSON},
			{Name: "version", Type: FieldInteger, Required: true},
		}},
		{Name: "mail_delivery", Managed: true, Fields: []ModelField{
			{Name: "delivery_id", Type: FieldText, Required: true, Unique: true},
			{Name: "delivery_key", Type: FieldText, Required: true},
			{Name: "delivery_state", Type: FieldText, Required: true},
			{Name: "attempts", Type: FieldInteger, Required: true},
		}},
		{Name: "attachment", Managed: true, Fields: []ModelField{
			{Name: "attachment_id", Type: FieldText, Required: true, Unique: true},
			{Name: "owner_id", Type: FieldReference},
			{Name: "filename", Type: FieldText, Required: true},
			{Name: "media_type", Type: FieldText, Required: true},
			{Name: "expires_at", Type: FieldDateTime, Required: true},
		}},
		{Name: "publication", Managed: true, Fields: []ModelField{
			{Name: "publication_id", Type: FieldText, Required: true, Unique: true},
			{Name: "kind", Type: FieldText, Required: true},
			{Name: "version", Type: FieldInteger, Required: true},
		}},
		{Name: "integration", Managed: true, Fields: []ModelField{
			{Name: "integration_id", Type: FieldText, Required: true, Unique: true},
			{Name: "kind", Type: FieldText, Required: true},
		}},
		{Name: "integration_client", Managed: true, Fields: []ModelField{
			{Name: "client_id", Type: FieldText, Required: true, Unique: true},
			{Name: "active", Type: FieldBoolean, Required: true},
			{Name: "granted_scopes", Type: FieldJSON, Required: true},
		}},
		{Name: "operation", Managed: true, Fields: []ModelField{
			{Name: "operation_id", Type: FieldText, Required: true, Unique: true},
			{Name: "kind", Type: FieldText, Required: true},
			{Name: "status", Type: FieldText, Required: true},
		}},
		{Name: "sink_message", Managed: true, Fields: []ModelField{
			{Name: "receipt_id", Type: FieldText, Required: true, Unique: true},
			{Name: "message_id", Type: FieldText},
			{Name: "outcome", Type: FieldText, Required: true},
		}},
		{Name: "domain_event", Managed: true, Fields: []ModelField{
			{Name: "event_id", Type: FieldText, Required: true, Unique: true},
			{Name: "resource_type", Type: FieldText, Required: true},
			{Name: "resource_id", Type: FieldText, Required: true},
			{Name: "change_kind", Type: FieldText, Required: true},
		}},

		// Kinds this delivery introduces and holds through the layer.
		{Name: "service_area", Fields: []ModelField{
			{Name: "code", Type: FieldText, Required: true, Unique: true},
			{Name: "display_name", Type: FieldText, Required: true},
			{Name: "department_code", Type: FieldReference, Required: true},
			{Name: "priority", Type: FieldInteger},
			{Name: "target_hours", Type: FieldDecimal},
			{Name: "active", Type: FieldBoolean, Required: true},
			{Name: "effective_from", Type: FieldDate},
			{Name: "reviewed_at", Type: FieldDateTime},
			{Name: "attributes", Type: FieldJSON},
		}},
	}
}
