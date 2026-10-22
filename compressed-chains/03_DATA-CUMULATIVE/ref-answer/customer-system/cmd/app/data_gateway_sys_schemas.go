package main

import "strings"

func dataStringMapSchema() map[string]any {
	return map[string]any{"type": "object", "additionalProperties": map[string]any{"type": "string"}}
}

func dataSYSIdentitySchema() map[string]any {
	schema := dataObjectSchema("version:integer created_at updated_at oidc:object saml:object role_mappings:object")
	props := dataSchemaProperties(schema)
	props["oidc"] = dataObjectSchema("issuer_url client_id enabled:boolean client_secret_configured:boolean")
	props["saml"] = dataObjectSchema("metadata_url entity_id enabled:boolean metadata_credentials_configured:boolean")
	props["role_mappings"] = dataStringMapSchema()
	return schema
}

func enrichSYSOperationSchema(op *dataOperation) {
	if op.Path == "/api/v1/system/reports" {
		report := dataObjectSchema("name fields:array")
		dataSchemaProperties(report)["fields"] = dataSchemaArray(map[string]any{"type": "string"})
		dataSchemaProperties(op.Response)["reports"] = dataSchemaArray(report)
		op.AlternateResponses = map[string]map[string]any{"text/csv": {"type": "string"}}
	}
	if op.Path == "/api/v1/admin/accounts" {
		account := dataObjectSchema("account_id email login_identifier display_name actor_type preferred_language contact_category email_opt_out:boolean version:integer created_at updated_at roles:array department_codes:array district_codes:array active:boolean")
		for _, field := range []string{"roles", "department_codes", "district_codes"} {
			dataSchemaProperties(account)[field] = dataSchemaNullable(dataSchemaArray(map[string]any{"type": "string"}))
		}
		dataSchemaProperties(op.Response)["items"] = dataSchemaArray(account)
	}
	if op.Path == "/api/v1/admin/identity" {
		op.Response = dataSYSIdentitySchema()
		if op.Request != nil {
			props := dataSchemaProperties(op.Request)
			props["oidc"] = dataObjectSchema("issuer_url client_id enabled:boolean client_secret")
			props["saml"] = dataObjectSchema("metadata_url entity_id enabled:boolean")
			props["role_mappings"] = dataStringMapSchema()
		}
	}
	if op.Path == "/api/v1/admin/integrations" || op.Path == "/api/v1/admin/integrations/{integration_id}" {
		integration := dataObjectSchema("integration_id kind connection_status authentication_status configuration:object version:integer created_at updated_at")
		identity := dataSYSIdentitySchema()
		identity["required"] = []string{"oidc", "saml"}
		mail := dataObjectSchema("smtp_addr sender username_configured:boolean password_configured:boolean")
		mail["required"] = []string{"smtp_addr", "sender"}
		dataSchemaProperties(integration)["configuration"] = map[string]any{"oneOf": []any{identity, mail}}
		if op.Path == "/api/v1/admin/integrations" {
			dataSchemaProperties(op.Response)["items"] = dataSchemaArray(integration)
		} else {
			op.Response = integration
		}
	}
	if strings.HasPrefix(op.Path, "/api/v1/admin/content") || strings.HasPrefix(op.Path, "/api/v1/admin/help") || strings.HasPrefix(op.Path, "/api/v1/admin/branding") {
		if op.Path == "/api/v1/admin/content" {
			item := dataObjectSchema("kind key draft:object published:object version:integer updated_at")
			for _, name := range []string{"draft", "published"} {
				dataSchemaProperties(item)[name] = dataSchemaNullable(dataStringMapSchema())
			}
			dataSchemaProperties(op.Response)["items"] = dataSchemaArray(item)
		}
		for _, schema := range []map[string]any{op.Request, op.Response} {
			if schema == nil {
				continue
			}
			props := dataSchemaProperties(schema)
			for _, name := range []string{"draft", "published", "state"} {
				if _, exists := props[name]; exists {
					props[name] = dataSchemaNullable(dataStringMapSchema())
				}
			}
			if _, exists := props["key"]; exists {
				props["key"] = dataSchemaNullable(map[string]any{"type": "string"})
			}
		}
		if strings.HasSuffix(op.Path, "/versions") {
			item := dataObjectSchema("version:integer published_at published_by state:object")
			dataSchemaProperties(item)["state"] = dataStringMapSchema()
			dataSchemaProperties(op.Response)["items"] = dataSchemaArray(item)
		}
	}
	if strings.HasPrefix(op.Path, "/api/v1/system/reminders") {
		reminder := dataObjectSchema("id status due_at channel recipient version:integer created_at updated_at uid summary dtstart dtend description rrule last-modified")
		reminder["additionalProperties"] = map[string]any{"type": "string"}
		if op.Method == "GET" {
			dataSchemaProperties(op.Response)["reminders"] = dataSchemaArray(reminder)
		} else {
			op.Response = reminder
		}
		if op.Path == "/api/v1/system/reminders" && op.Request != nil {
			op.Request["additionalProperties"] = map[string]any{"type": "string"}
		}
	}
	if op.Path == "/api/v1/staff/audit-events/{event_id}" {
		for _, field := range []string{"before", "after"} {
			dataSchemaProperties(op.Response)[field] = map[string]any{"type": "object", "nullable": true, "additionalProperties": true, "description": "Changed public field values after secret exclusions."}
		}
	}
	if op.Path == "/api/v1/auth/oidc/callback" || op.Path == "/api/v1/auth/saml/callback" {
		session := dataObjectSchema("actor_id display_name application_roles:array department_codes:array district_codes:array capabilities:array")
		for _, name := range []string{"application_roles", "department_codes", "district_codes", "capabilities"} {
			dataSchemaProperties(session)[name] = dataSchemaArray(map[string]any{"type": "string"})
		}
		session["required"] = []string{"actor_id"}
		pending := dataObjectSchema("link_pending:boolean link_token display_name")
		pending["required"] = []string{"link_pending", "link_token"}
		op.Response = map[string]any{"oneOf": []any{session, pending}}
	}
	for _, schema := range []map[string]any{op.Request, op.Response} {
		if schema == nil {
			continue
		}
		props, _ := schema["properties"].(map[string]any)
		for _, name := range []string{"roles", "departments", "districts", "department_codes", "district_codes", "application_roles", "capabilities", "recipients", "locales"} {
			if _, exists := props[name]; exists {
				props[name] = dataSchemaArray(map[string]any{"type": "string"})
				if name == "department_codes" || name == "district_codes" {
					props[name] = dataSchemaNullable(props[name].(map[string]any))
				}
			}
		}
		if strings.HasPrefix(op.Path, "/api/v1/staff/mail") {
			for _, name := range []string{"html_body", "template_key"} {
				if _, exists := props[name]; exists {
					props[name] = dataSchemaNullable(map[string]any{"type": "string"})
				}
			}
		}
	}
}
