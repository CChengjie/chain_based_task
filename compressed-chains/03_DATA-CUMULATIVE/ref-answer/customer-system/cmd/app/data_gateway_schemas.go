package main

// These schemas describe public projections only. They intentionally do not
// derive fields from persisted account, token, or operation state.
func dataSchemaArray(item map[string]any) map[string]any {
	return map[string]any{"type": "array", "items": item}
}
func dataSchemaNullable(schema map[string]any) map[string]any {
	schema["nullable"] = true
	return schema
}
func dataSchemaProperties(schema map[string]any) map[string]any {
	return schema["properties"].(map[string]any)
}
func dataValidationIssueSchema() map[string]any {
	schema := dataObjectSchema("field code")
	schema["required"] = []string{"field", "code"}
	dataSchemaProperties(schema)["code"].(map[string]any)["enum"] = dataStableValidationCodes
	return schema
}
func dataPublicAuditSchema() map[string]any {
	schema := dataObjectSchema("event_id entity_type entity_id event_type actor_type actor_id occurred_at source_channel correlation_id before_values:object after_values:object")
	schema["required"] = []string{"event_id", "entity_type", "entity_id", "event_type", "actor_type", "actor_id", "occurred_at", "source_channel", "correlation_id", "before_values", "after_values"}
	properties := dataSchemaProperties(schema)
	properties["actor_id"] = dataSchemaNullable(map[string]any{"type": "string"})
	for _, key := range []string{"before_values", "after_values"} {
		properties[key] = map[string]any{"type": "object", "additionalProperties": true, "description": "The public changed-field values after secret exclusions."}
	}
	return schema
}
func dataPublicClientSchema() map[string]any {
	schema := dataObjectSchema("id client_id granted_scopes:array active:boolean registered_at version:integer")
	schema["required"] = []string{"client_id", "granted_scopes", "active", "registered_at", "version"}
	dataSchemaProperties(schema)["granted_scopes"] = dataSchemaArray(map[string]any{"type": "string"})
	return schema
}
func dataPublicOperationSchema() map[string]any {
	schema := dataObjectSchema("operation_id kind status progress:integer created_at updated_at model record_count:integer result:object error:object")
	schema["required"] = []string{"operation_id", "kind", "status", "progress", "created_at", "updated_at", "model", "record_count", "result", "error"}
	properties := dataSchemaProperties(schema)
	properties["result"] = dataSchemaNullable(dataObjectSchema("record_count:integer"))
	failure := dataObjectSchema("error message retryable:boolean errors:array")
	dataSchemaProperties(failure)["errors"] = dataSchemaArray(dataValidationIssueSchema())
	properties["error"] = dataSchemaNullable(failure)
	return schema
}
func dataPublicEventSchema() map[string]any {
	schema := dataObjectSchema("event_id resource_type resource_id change_kind actor occurred_at")
	schema["required"] = []string{"event_id", "resource_type", "resource_id", "change_kind", "actor", "occurred_at"}
	dataSchemaProperties(schema)["actor"] = dataSchemaNullable(map[string]any{"type": "string"})
	return schema
}
func dataPublicReceiptSchema() map[string]any {
	schema := dataObjectSchema("receipt_id sink_key message_id received_at outcome status_code:integer issue:object")
	schema["required"] = []string{"receipt_id", "sink_key", "message_id", "received_at", "outcome", "status_code"}
	properties := dataSchemaProperties(schema)
	properties["message_id"] = dataSchemaNullable(map[string]any{"type": "string"})
	properties["issue"] = dataValidationIssueSchema()
	return schema
}
func dataPublicAccountExportSchema() map[string]any {
	schema := dataObjectSchema("account_id email login_identifier display_name actor_type preferred_language active:boolean roles:array department_codes:array district_codes:array contact_category email_opt_out:boolean created_at updated_at")
	schema["required"] = []string{"account_id", "email", "login_identifier", "display_name", "actor_type", "preferred_language", "active", "roles", "department_codes", "district_codes", "contact_category", "email_opt_out", "created_at", "updated_at"}
	properties := dataSchemaProperties(schema)
	for _, key := range []string{"roles", "department_codes", "district_codes"} {
		properties[key] = dataSchemaArray(map[string]any{"type": "string"})
	}
	for _, key := range []string{"login_identifier", "contact_category", "email_opt_out"} {
		properties[key] = dataSchemaNullable(properties[key].(map[string]any))
	}
	return schema
}
func dataPublicPageSchema(item map[string]any, resumableEvents bool) map[string]any {
	schema := dataObjectSchema("items:array next_page_token total_count:integer applied_filters:array sort:array")
	schema["required"] = []string{"items", "next_page_token", "total_count", "applied_filters", "sort"}
	properties := dataSchemaProperties(schema)
	properties["items"] = dataSchemaArray(item)
	if !resumableEvents {
		properties["next_page_token"] = dataSchemaNullable(map[string]any{"type": "string"})
	}
	properties["sort"] = dataSchemaArray(map[string]any{"type": "string"})
	filter := dataObjectSchema("field op value")
	scalar := map[string]any{"oneOf": []any{map[string]any{"type": "string"}, map[string]any{"type": "boolean"}, map[string]any{"type": "number"}}}
	dataSchemaProperties(filter)["value"] = map[string]any{"oneOf": []any{scalar, dataSchemaArray(scalar)}}
	properties["applied_filters"] = dataSchemaArray(filter)
	return schema
}

func enrichDATAOperationSchema(op *dataOperation) {
	switch op.Path {
	case "/api/gateway/models":
		model := dataObjectSchema("key fields:array")
		dataSchemaProperties(model)["fields"] = dataSchemaArray(dataObjectSchema("name type required:boolean unique:boolean"))
		op.Response = dataObjectSchema("models:array")
		dataSchemaProperties(op.Response)["models"] = dataSchemaArray(model)
	case "/api/gateway/events":
		op.Response = dataPublicPageSchema(dataPublicEventSchema(), true)
	case "/api/v1/staff/audit-events":
		op.Response = dataPublicPageSchema(dataPublicAuditSchema(), false)
	case "/api/v1/admin/integration-clients":
		op.Response = dataPublicPageSchema(dataPublicClientSchema(), false)
	case "/api/v1/admin/integration-clients/{client_id}/revoke", "/api/v1/admin/integration-clients/{client_id}/reinstate":
		op.Response = dataPublicClientSchema()
	case "/api/gateway/sink/{sink_key}/messages":
		op.Response = dataPublicPageSchema(dataPublicReceiptSchema(), false)
	case "/api/gateway/sink/{sink_key}":
		op.Request = dataObjectSchema("message_id export_entity generated_at row_count:integer")
		op.Request["required"] = []string{"message_id", "export_entity", "generated_at", "row_count"}
		op.Response = dataObjectSchema("message_id outcome receipt_id")
	case "/api/v1/admin/imports":
		if op.Method == "GET" {
			op.Response = dataPublicPageSchema(dataPublicOperationSchema(), false)
		} else {
			op.Response = dataPublicOperationSchema()
			resident := dataObjectSchema("email login_identifier display_name contact_category preferred_language email_opt_out:boolean")
			resident["required"] = []string{"email", "login_identifier", "display_name", "contact_category"}
			resident["additionalProperties"] = false
			dataSchemaProperties(resident)["preferred_language"].(map[string]any)["enum"] = []string{"EN", "ES", "VI"}
			op.Request = dataObjectSchema("model records:array")
			op.Request["required"] = []string{"model", "records"}
			op.Request["additionalProperties"] = false
			dataSchemaProperties(op.Request)["model"].(map[string]any)["enum"] = []string{"resident_account"}
			records := dataSchemaArray(resident)
			records["maxItems"] = 10000
			dataSchemaProperties(op.Request)["records"] = records
		}
	case "/api/v1/operations/{operation_id}":
		op.Response = dataPublicOperationSchema()
	case "/api/v1/export/{entity}":
		op.Response = dataObjectSchema("items:array next_page_token generated_at")
		properties := dataSchemaProperties(op.Response)
		properties["items"] = dataSchemaArray(map[string]any{"oneOf": []any{dataPublicAccountExportSchema(), dataPublicAuditSchema()}})
		properties["next_page_token"] = dataSchemaNullable(map[string]any{"type": "string"})
	}
}
