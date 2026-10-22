package main

import "strings"

// These declarations belong to the mounted handlers. HandleFunc rejects an
// undeclared handler, and dispatch, the route inventory and documentation all
// consume the same operation entries.
func dataRouteDeclarations(pattern string) ([]dataOperation, bool) {
	rows := []dataOperation{}
	add := func(methods, path, auth, request, response string, statuses ...int) {
		for _, method := range strings.Fields(methods) {
			var input map[string]any
			if request != "" {
				input = dataObjectSchema(request)
			}
			rows = append(rows, dataOperation{Method: method, Path: path, Authentication: auth, Request: input, Response: dataObjectSchema(response), Statuses: statuses})
		}
	}
	const profile = "email login_identifier display_name actor_type preferred_language contact_category email_opt_out:boolean version:integer created_at updated_at"
	const page = "items:array next_page_token total_count:integer applied_filters:array sort:array"
	switch pattern {
	case "/api/":
		return rows, true // The JSON not-found boundary has no public operation.
	case "/":
		add("GET", pattern, "none", "", "", 200)
	case "/healthz":
		add("GET", pattern, "none", "", "status database", 200, 503)
	case "/readyz":
		add("GET", pattern, "none", "", "status database migrations", 200, 503)
	case "/metrics":
		add("GET", pattern, "basic", "", "", 200, 401)
	case "/assets/app.js":
		add("GET", pattern, "none", "", "", 200)
	case "/api/v1/system/info":
		add("GET", pattern, "none", "", "build database_configured timezone seed", 200)
	case "/api/v1/runtime/sentinel":
		add("POST", pattern, "administrator", "", "status", 201, 401, 403, 503)
	case "/api/v1/runtime/sentinel/status":
		add("GET", pattern, "administrator", "", "status", 200, 401, 403, 404, 503)
	case "/api/v1/runtime/config/check":
		add("GET", pattern, "none", "", "status error_contract", 200)
	case "/api/v1/runtime/error":
		add("GET", pattern, "none", "", "error message retryable:boolean", 422)
	case "/api/v1/store/migrations":
		add("POST", pattern, "administrator", "", "status", 200, 401, 403, 503)
	case "/api/v1/store/transaction":
		add("POST", pattern, "administrator", "", "status revision:integer", 200, 401, 403, 503)
	case "/api/v1/store/transaction/fail":
		add("POST", pattern, "administrator", "", "", 401, 403, 409)
	case "/api/v1/public/help/":
		add("GET", pattern+"{help_key}", "none", "", "help_key context_key language content_language content version:integer updated_at", 200, 404)
	case "/api/v1/public/vocabularies":
		add("GET", pattern, "none", "", "language vocabularies:object", 200)
	case "/api/v1/public/branding":
		add("GET", pattern, "none", "", "accent_colour favicon font_family login_header logo organisation_name primary_colour public_footer public_header public_wallpaper", 200, 404)
	case "/api/v1/public/content/":
		add("GET", pattern+"{content_key}", "none", "", "content_key language content_language content version:integer updated_at", 200, 404)
	case "/api/v1/admin/branding", "/api/v1/admin/branding/", "/api/v1/admin/content", "/api/v1/admin/content/", "/api/v1/admin/help/":
		base := strings.TrimSuffix(pattern, "/")
		if pattern == "/api/v1/admin/content" {
			add("GET", base, "administrator", "", "items:array", 200, 401, 403)
			break
		}
		if strings.Contains(pattern, "/content/") || strings.Contains(pattern, "/help/") {
			base += "/{key}"
		}
		if pattern != "/api/v1/admin/branding/" {
			add("GET", base, "administrator", "", "kind key draft:object published:object version:integer created_at updated_at", 200, 401, 403, 404)
			add("PATCH", base, "administrator", "draft:object", "kind key draft:object published:object version:integer created_at updated_at", 200, 401, 403, 404, 409, 422, 428)
		}
		if pattern != "/api/v1/admin/branding" {
			for _, operation := range []string{"preview", "publish", "rollback"} {
				if operation == "preview" {
					add("POST", base+"/"+operation, "administrator", "", "kind key state:object preview_version:integer generated_at", 200, 401, 403, 404)
				} else {
					request := ""
					if operation == "rollback" {
						request = "version:integer"
					}
					add("POST", base+"/"+operation, "administrator", request, "kind key draft:object published:object version:integer created_at updated_at", 200, 401, 403, 404, 409, 422, 428)
				}
			}
			add("GET", base+"/versions", "administrator", "", "items:array", 200, 401, 403, 404)
		}
	case "/api/v1/build/codegen":
		add("POST", pattern, "administrator", "", "status digest", 200, 401, 403)
	case "/api/v1/locale/message":
		add("GET", pattern, "none", "", "locale message", 200)
	case "/api/v1/locale/catalogue":
		add("GET", pattern, "none", "", "locales:array fallback messages:object", 200)
	case "/api/v1/system/roles/grant", "/api/v1/system/roles/revoke":
		add("POST", pattern, "administrator", "actor permission", "status version:integer created_at updated_at", 200, 401, 403, 409, 422, 428)
	case "/api/v1/system/users":
		add("POST", pattern, "administrator", "email password department roles:array departments:array districts:array actorType loginIdentifier displayName preferredLanguage contactCategory active:boolean emailOptOut:boolean", "email", 201, 401, 403, 422, 503)
	case "/api/v1/system/protected":
		add("GET", pattern, "session", "", "status", 200, 401, 403)
	case "/api/v1/auth/login":
		add("POST", pattern, "none", "identifier password", "status", 200, 401, 403, 422)
	case "/api/v1/auth/session":
		add("GET", pattern, "session", "", "actor", 200, 401)
	case "/api/v1/auth/password/change":
		add("POST", pattern, "session", "currentPassword newPassword", "status version:integer created_at updated_at", 200, 401, 409, 422, 428)
	case "/api/v1/account/password":
		add("POST", pattern, "session", "current_password new_password", "status version:integer created_at updated_at", 200, 401, 409, 422, 428)
	case "/api/v1/account/login-identifier":
		add("POST", pattern, "session", "current_password login_identifier", "login_identifier version:integer created_at updated_at", 200, 401, 409, 422, 428)
	case "/api/v1/auth/logout":
		add("POST", pattern, "session", "", "status", 200, 401)
	case "/api/v1/auth/federation/config":
		add("GET", pattern, "administrator", "", "oidc_enabled:boolean saml_enabled:boolean client_id issuer token_endpoint", 200, 401, 403, 503)
	case "/api/v1/scim/v2/Users":
		add("GET", pattern, "administrator", "", "totalResults:integer", 200, 401, 403)
	case "/api/v1/system/settings":
		add("GET", pattern, "administrator", "", "key value version:integer created_at updated_at", 200, 401, 403, 404)
		add("PUT", pattern, "administrator", "key value", "status revision:integer version:integer created_at updated_at", 200, 401, 403, 409, 422, 428)
	case "/api/v1/system/applications":
		add("GET", pattern, "administrator", "", "applications:array", 200, 401, 403)
	case "/api/v1/system/labels":
		add("GET", pattern, "administrator", "", "label locale", 200, 401, 403)
	case "/api/v1/system/reports":
		add("GET", pattern, "session", "", "reports:array", 200, 401, 403)
	case "/api/v1/system/queues/enqueue":
		add("POST", pattern, "session", "queue payload", "status", 201, 401, 403, 422)
	case "/api/v1/system/reminders":
		add("GET", pattern, "session", "", "reminders:array", 200, 401, 403)
		add("POST", pattern, "session", "due_at channel recipient", "id status due_at channel recipient version:integer created_at updated_at", 201, 401, 403, 422)
	case "/api/v1/system/reminders/":
		add("POST PATCH", pattern+"{reminder_id}", "session", "status action", "id status due_at channel recipient version:integer created_at updated_at", 200, 401, 403, 404, 409, 422, 428)
	case "/api/v1/system/calendar/import":
		add("POST", pattern, "session", "", "updated:boolean ignored:boolean version:integer created_at updated_at", 200, 401, 403, 409, 422, 428)
	case "/api/v1/system/calendar/export":
		add("GET", pattern, "session", "", "", 200, 401, 403)
	case "/api/v1/system/actionlog":
		add("GET", pattern, "session", "", "events:array", 200, 401, 403)
	case "/api/v1/system/smtp/check":
		add("POST", pattern, "session", "", "", 401, 403, 503)
	case "/api/v1/portal/attachments":
		add("POST", pattern, "optional_session", "file", "attachment_id attachment_token filename media_type size:integer expires_at", 201, 401, 422, 503)
	case "/api/v1/portal/attachments/resolve":
		add("POST", pattern, "attachment_receipt", "attachment_token", "attachment_id filename media_type size:integer expires_at", 200, 401, 403, 404, 422, 503)
	case "/api/v1/attachments/":
		add("GET", pattern+"{attachment_id}", "session", "", "content_type content_disposition body body_encoding", 200, 401, 403, 404)
	case "/api/v1/system/attachments/":
		add("GET", pattern+"{attachment_id}", "session", "", "attachment_id name sensitivity", 200, 401, 403, 404)
	case "/api/v1/system/attachments":
		add("POST", pattern, "session", "id name owner sensitivity media_type content_base64", "attachment_id", 201, 401, 403, 409, 422)
	case "/api/v1/system/expressions/evaluate":
		add("POST", pattern, "administrator", "", "result", 200, 401, 403, 422)
	case "/api/v1/system/templates/sanitize":
		add("POST", pattern, "administrator", "html", "html", 200, 401, 403, 422)
	case "/api/v1/accounts":
		add("POST", pattern, "none", "email login_identifier password display_name preferred_language", "status", 202, 401, 403, 422, 503)
	case "/api/v1/preferences/language":
		add("PATCH", pattern, "optional_session", "language", "language version:integer created_at updated_at", 200, 401, 409, 422, 428)
	case "/api/v1/staff/audit-events":
		add("GET", pattern, "staff", "", page, 200, 400, 401, 403, 422)
	case "/api/v1/staff/audit-events/":
		add("GET", pattern+"{event_id}", "staff", "", "event_id entity_type entity_id event_type actor_type actor_id occurred_at source_channel before:object after:object correlation_id department_codes:array district_codes:array", 200, 401, 403, 404)
	case "/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export":
		add("POST", pattern, "staff", "", "", 200, 401, 403)
	case "/api/v1/admin/accounts":
		add("GET", pattern, "administrator", "", "items:array", 200, 401, 403)
	case "/api/v1/admin/accounts/":
		add("GET", pattern+"{account_id}", "administrator", "", profile+" account_id roles:array department_codes:array district_codes:array active:boolean", 200, 401, 403, 404)
		add("PATCH", pattern+"{account_id}", "administrator", "roles:array department_codes:array district_codes:array active:boolean", "account_id roles:array department_codes:array district_codes:array active:boolean version:integer created_at updated_at", 200, 401, 403, 404, 409, 422, 428)
	case "/api/v1/auth/oidc/start", "/api/v1/auth/saml/start":
		add("GET", pattern, "none", "", "", 302, 422, 503)
	case "/api/v1/auth/oidc/callback":
		add("GET", pattern, "oidc_state", "", "actor_id display_name application_roles:array", 200, 302, 401, 403, 422, 503)
	case "/api/v1/auth/saml/callback":
		add("POST", pattern, "saml_correlation", "SAMLResponse RelayState", "actor_id display_name application_roles:array", 200, 302, 401, 403, 422, 503)
	case "/api/v1/auth/account-link/confirm":
		add("POST", pattern, "link_token", "link_token", "actor_id display_name application_roles:array department_codes:array district_codes:array capabilities:array", 200, 401, 403, 422)
	case "/api/v1/auth/account-link/decline":
		add("POST", pattern, "link_token", "link_token", "status", 200, 401, 403, 422)
	case "/api/v1/admin/identity":
		add("GET", pattern, "administrator", "", "version:integer created_at updated_at oidc:object saml:object role_mappings:object", 200, 401, 403)
		add("PATCH", pattern, "administrator", "oidc:object saml:object role_mappings:object", "version:integer created_at updated_at oidc:object saml:object role_mappings:object", 200, 401, 403, 409, 422, 428)
	case "/api/v1/admin/integrations":
		add("GET", pattern, "administrator", "", "items:array", 200, 401, 403)
	case "/api/v1/admin/integrations/":
		add("GET", pattern+"{integration_id}", "administrator", "", "integration_id kind connection_status authentication_status configuration:object version:integer created_at updated_at", 200, 401, 403, 404)
		add("POST", pattern+"{integration_id}/rotate", "administrator", "", "integration_id kind credential credential_configured:boolean version:integer created_at updated_at", 200, 401, 403, 404, 409, 428)
	case "/api/v1/staff/mail/preview":
		add("POST", pattern, "staff", "subject recipients:array text_body html_body template_key", "subject sender recipients:array text_body html_body template_key", 200, 401, 403, 422)
	case "/api/v1/staff/mail":
		add("POST", pattern, "staff", "subject recipients:array text_body html_body template_key", "delivery_id delivery_key", 202, 401, 403, 409, 422)
	case "/api/v1/staff/mail/":
		add("GET", pattern+"{delivery_key}", "staff", "", "delivery_id delivery_key recipients:array delivery_state attempts:integer terminal_outcome", 200, 401, 403, 404)
	case "/api/v1/account/profile":
		add("GET", pattern, "session", "", profile, 200, 401)
		add("PATCH", pattern, "session", "display_name preferred_language contact_category email_opt_out:boolean", profile, 200, 401, 409, 422, 428)
	case "/api/v1/session":
		add("GET", pattern, "optional_session", "", "actor_id display_name application_roles:array department_codes:array district_codes:array capabilities:array csrf_token", 200)
		add("POST", pattern, "none", "login_identifier password", "actor_id display_name application_roles:array department_codes:array district_codes:array capabilities:array", 200, 401, 403)
		add("DELETE", pattern, "session", "", "status", 200, 401)
	case "/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request":
		add("POST", pattern, "none", "email", "status", 202, 401, 403, 422)
	case "/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm":
		add("POST", pattern, "reset_token", "token new_password", "status", 200, 401, 403, 422)
	case "/api/gateway/models":
		add("GET", pattern, "administrator", "", "models:array", 200, 401, 403)
	case "/api/gateway/routes":
		add("GET", pattern, "administrator", "", "routes:array", 200, 401, 403)
	case "/api/gateway/events":
		add("GET", pattern, "administrator", "", page, 200, 400, 401, 403, 422)
	case "/api/docs":
		add("GET", pattern, "none", "", "openapi info:object paths:object components:object", 200)
	case "/api/gateway/sink/":
		add("POST", pattern+"{sink_key}", "signature", "message_id export_entity generated_at row_count:integer", "message_id outcome receipt_id", 202, 401, 404, 422, 503)
		add("GET", pattern+"{sink_key}/messages", "administrator", "", page, 200, 400, 401, 403, 404, 422)
	case "/api/v1/admin/integration-clients":
		add("GET", pattern, "administrator", "", page, 200, 400, 401, 403, 422)
	case "/api/v1/admin/integration-clients/":
		for _, op := range []string{"revoke", "reinstate"} {
			add("POST", pattern+"{client_id}/"+op, "administrator", "", "client_id active:boolean granted_scopes:array registered_at version:integer", 200, 401, 403, 404, 409, 428)
		}
	case "/api/v1/admin/imports":
		add("GET", pattern, "administrator", "", page, 200, 400, 401, 403, 422)
		add("POST", pattern, "administrator", "model records:array", "operation_id kind status progress:integer created_at updated_at model record_count:integer result:object error:object", 202, 401, 403, 422, 503)
	case "/api/v1/operations/":
		add("GET", pattern+"{operation_id}", "session", "", "operation_id kind status progress:integer created_at updated_at model record_count:integer result:object error:object", 200, 401, 403, 404)
	case "/api/v1/export/":
		add("GET", pattern+"{entity}", "bearer", "", "items:array next_page_token generated_at", 200, 400, 401, 403, 404, 422, 429, 503)
		rows[len(rows)-1].RateLimited = true
	default:
		return nil, false
	}
	for i := range rows {
		op := &rows[i]
		enrichDATAOperationSchema(op)
		enrichSYSOperationSchema(op)
		if dataServedRoot(op.Path) && !dataContainsStatus(op.Statuses, 503) {
			op.Statuses = append(op.Statuses, 503)
		}
		switch op.Path {
		case "/":
			op.ResponseMediaType = "text/html"
			op.Response = map[string]any{"type": "string"}
		case "/metrics":
			op.ResponseMediaType = "text/plain"
			op.Response = map[string]any{"type": "string"}
		case "/assets/app.js":
			op.ResponseMediaType = "application/javascript"
			op.Response = map[string]any{"type": "string"}
		case "/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export":
			op.ResponseMediaType = "text/csv"
			op.Response = map[string]any{"type": "string"}
		case "/api/v1/system/calendar/export":
			op.ResponseMediaType = "text/calendar"
			op.Response = map[string]any{"type": "string"}
		case "/api/v1/system/calendar/import":
			op.RequestMediaType = "text/calendar"
			op.Request = map[string]any{"type": "string"}
		case "/api/v1/portal/attachments":
			op.RequestMediaType = "multipart/form-data"
			op.Request = map[string]any{"type": "object", "required": []string{"file"}, "properties": map[string]any{"file": map[string]string{"type": "string", "format": "binary"}}}
		case "/api/v1/auth/saml/callback":
			op.RequestMediaType = "application/x-www-form-urlencoded"
		}
	}
	return rows, true
}
