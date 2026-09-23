package app

// The one registration point of provision 8.1.
//
// Every HTTP operation the application serves is declared here, including the ones the accepted
// system already served: they were registered individually on the mux before, and they are now
// registered through the gateway so that one pipeline applies to all of them (provision 8.2), one
// table answers the route listing (provision 9.10), and one table generates the description
// (provision 16.1).

import "net/http"

// roles used in route declarations.
var (
	staffReaders = []string{"service_agent", "supervisor", "department_manager", "platform_administrator"}
	exporters    = []string{"department_manager", "platform_administrator"}
	admins       = []string{"platform_administrator"}
)

func (server *service) registerRoutes() {
	gateway := server.gateway

	// --- The foundation's own operations -----------------------------------------------------
	// Neither is below a root the table in provision 8.3 names. They are registered here because
	// provision 8.1 says every operation is, and provisions 2.4 and 1.2 require them to keep working.
	gateway.register(Route{Method: "GET", Path: "/healthz", Root: "", Auth: authPublic,
		Summary: "Public health.", Response: "Status", Statuses: []int{200, 503}, Handler: server.health})
	gateway.register(Route{Method: "GET", Path: "/metrics", Root: "", Auth: authBasic,
		Summary: "Request metrics.", Statuses: []int{200, 401}, Handler: server.metrics.ServeHTTP})

	// --- The accepted system's public and account operations ---------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/public/help/{help_key}", Auth: authPublic,
		Summary: "Published help.", Response: "Any", Statuses: []int{200, 404, 503}, Handler: server.help})
	gateway.register(Route{Method: "GET", Path: "/api/v1/public/vocabularies", Auth: authPublic,
		Summary: "Public vocabularies.", Response: "Any", Statuses: []int{200}, Handler: server.vocabularies})
	gateway.register(Route{Method: "GET", Path: "/api/v1/public/branding", Auth: authPublic,
		Summary: "Published brand.", Response: "Any", Statuses: []int{200, 404}, Handler: server.publicBranding})
	gateway.register(Route{Method: "GET", Path: "/api/v1/public/content/{content_key}", Auth: authPublic,
		Summary: "Published public content.", Response: "Any", Statuses: []int{200, 404}, Handler: server.publicContent})
	gateway.register(Route{Method: "PATCH", Path: "/api/v1/preferences/language", Auth: authPublic,
		StateChanging: true, Summary: "Choose a language.", Request: "Any", Response: "Any",
		Statuses: []int{200, 401, 422}, Handler: server.setLanguage})

	gateway.register(Route{Method: "POST", Path: "/api/v1/accounts", Auth: authPublic, StateChanging: true,
		Summary: "Register a resident account.", Request: "Any", Response: "Status",
		Statuses: []int{202, 422}, Handler: server.registerAccount})
	gateway.register(Route{Method: "GET", Path: "/api/v1/session", Auth: authPublic,
		Summary: "The current actor's projection.", Response: "Session", Statuses: []int{200}, Handler: server.sessionRead})
	gateway.register(Route{Method: "POST", Path: "/api/v1/session", Auth: authPublic, StateChanging: true,
		Summary: "Sign in.", Request: "Any", Response: "Session", Statuses: []int{200, 401}, Handler: server.sessionCreate})
	gateway.register(Route{Method: "DELETE", Path: "/api/v1/session", Auth: authSession, StateChanging: true,
		Summary: "Sign out.", Response: "Status", Statuses: []int{200, 401}, Handler: server.sessionDelete})
	gateway.register(Route{Method: "GET", Path: "/api/v1/csrf-token", Auth: authSession,
		Summary: "The caller's cross-site request forgery token.", Response: "CSRFToken",
		Statuses: []int{200, 401}, Handler: server.issueCSRFToken})

	gateway.register(Route{Method: "GET", Path: "/api/v1/account/profile", Auth: authSession,
		Summary: "The caller's profile.", Response: "Any", Statuses: []int{200, 401}, Handler: server.profileRead})
	gateway.register(Route{Method: "PATCH", Path: "/api/v1/account/profile", Auth: authSession, StateChanging: true,
		Summary: "Change the caller's profile.", Request: "Any", Response: "Any",
		Statuses: []int{200, 401, 422}, Handler: server.profileUpdate})
	gateway.register(Route{Method: "POST", Path: "/api/v1/account/password", Auth: authSession, StateChanging: true,
		Summary: "Change the caller's password.", Request: "Any", Response: "Status",
		Statuses: []int{200, 401, 403, 422}, Handler: server.passwordChange})
	gateway.register(Route{Method: "POST", Path: "/api/v1/account/login-identifier", Auth: authSession, StateChanging: true,
		Summary: "Change the caller's login identifier.", Request: "Any", Response: "Any",
		Statuses: []int{200, 401, 403, 422}, Handler: server.identifierChange})
	gateway.register(Route{Method: "POST", Path: "/api/v1/auth/password-reset/request", Auth: authPublic, StateChanging: true,
		Summary: "Ask for a password reset.", Request: "Any", Response: "Status",
		Statuses: []int{202}, Handler: server.passwordResetRequest})
	gateway.register(Route{Method: "POST", Path: "/api/v1/auth/password-reset/confirm", Auth: authPublic, StateChanging: true,
		Summary: "Complete a password reset.", Request: "Any", Response: "Status",
		Statuses: []int{200, 422}, Handler: server.passwordResetConfirm})

	gateway.register(Route{Method: "GET", Path: "/api/v1/auth/{provider}/start", Auth: authPublic,
		Summary: "Begin a federated sign-in.", Statuses: []int{302, 404, 503}, Handler: server.federatedStart})
	gateway.register(Route{Method: "GET", Path: "/api/v1/auth/oidc/callback", Auth: authPublic,
		Summary: "Complete an OIDC sign-in.", Response: "Any", Statuses: []int{200, 401, 422, 503}, Handler: server.oidcCallback})
	gateway.register(Route{Method: "POST", Path: "/api/v1/auth/saml/callback", Auth: authPublic, StateChanging: true,
		Summary: "Consume a SAML assertion.", Response: "Any", Statuses: []int{200, 401, 422, 503}, Handler: server.samlCallback})
	gateway.register(Route{Method: "POST", Path: "/api/v1/auth/account-link/confirm", Auth: authPublic, StateChanging: true,
		Summary: "Confirm an account link.", Request: "Any", Response: "Any", Statuses: []int{200, 422}, Handler: server.accountLinkConfirm})
	gateway.register(Route{Method: "POST", Path: "/api/v1/auth/account-link/decline", Auth: authPublic, StateChanging: true,
		Summary: "Decline an account link.", Request: "Any", Response: "Any", Statuses: []int{200, 422}, Handler: server.accountLinkDecline})

	// --- Administration -----------------------------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/identity", Auth: authSession, Roles: admins,
		Summary: "The identity configuration.", Response: "Any", Statuses: []int{200, 401, 403}, Handler: server.identityRead})
	gateway.register(Route{Method: "PATCH", Path: "/api/v1/admin/identity", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Change the identity configuration.", Request: "Any", Response: "Any",
		Statuses: []int{200, 401, 403, 409, 422, 428}, Handler: server.identityUpdate})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/integrations", Auth: authSession, Roles: admins,
		Summary: "The configured integrations.", Response: "Any", Statuses: []int{200, 401, 403}, Handler: server.integrationsRead})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/integrations/{integration_id}", Auth: authSession, Roles: admins,
		Summary: "One configured integration.", Response: "Any", Statuses: []int{200, 401, 403, 404}, Handler: server.integrationRead})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/integrations/{integration_id}/rotate", Auth: authSession,
		Roles: admins, StateChanging: true, Summary: "Rotate an integration credential.", Response: "Any",
		Statuses: []int{200, 401, 403, 404}, Handler: server.integrationRotate})

	for _, entry := range []struct {
		path    string
		handler map[string]http.HandlerFunc
	}{
		{"/api/v1/admin/branding", map[string]http.HandlerFunc{"GET": server.brandingRead, "PATCH": server.brandingPatch}},
		{"/api/v1/admin/content/{content_key}", map[string]http.HandlerFunc{"GET": server.contentRead, "PATCH": server.contentPatch}},
		{"/api/v1/admin/help/{help_key}", map[string]http.HandlerFunc{"GET": server.helpAdminRead, "PATCH": server.helpAdminPatch}},
	} {
		gateway.register(Route{Method: "GET", Path: entry.path, Auth: authSession, Roles: admins,
			Summary: "An administered record.", Response: "AdminRecord",
			Statuses: []int{200, 401, 403, 404}, Handler: entry.handler["GET"]})
		gateway.register(Route{Method: "PATCH", Path: entry.path, Auth: authSession, Roles: admins,
			StateChanging: true, Summary: "Change an administered record's draft.", Request: "Any",
			Response: "AdminRecord", Statuses: []int{200, 401, 403, 404, 409, 422, 428}, Handler: entry.handler["PATCH"]})
	}
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/content", Auth: authSession, Roles: admins,
		Summary: "The administered public content records.", Response: "ListResponse",
		Statuses: []int{200, 401, 403}, Handler: server.contentList})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/branding/versions", Auth: authSession, Roles: admins,
		Summary: "The brand's published versions.", Response: "Any", Statuses: []int{200, 401, 403}, Handler: server.brandingVersions})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/content/{content_key}/versions", Auth: authSession, Roles: admins,
		Summary: "A content record's published versions.", Response: "Any", Statuses: []int{200, 401, 403, 404}, Handler: server.contentVersions})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/help/{help_key}/versions", Auth: authSession, Roles: admins,
		Summary: "A help record's published versions.", Response: "Any", Statuses: []int{200, 401, 403, 404}, Handler: server.helpAdminVersions})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/branding/{action}", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Preview, publish or roll back the brand.", Response: "AdminRecord",
		Statuses: []int{200, 401, 403, 404, 409, 422, 428}, Handler: server.brandingAction})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/content/{content_key}/{action}", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Preview, publish or roll back a content record.", Response: "AdminRecord",
		Statuses: []int{200, 401, 403, 404, 409, 422, 428}, Handler: server.contentAction})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/help/{help_key}/{action}", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Preview, publish or roll back a help record.", Response: "AdminRecord",
		Statuses: []int{200, 401, 403, 404, 409, 422, 428}, Handler: server.helpAdminAction})

	// --- Audit, mail and attachments ----------------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/staff/audit-events", Auth: authSession, Roles: staffReaders,
		Summary: "Audit events within the caller's scope.", Response: "ListResponse",
		Statuses: []int{200, 400, 401, 403, 422}, Handler: server.auditRead})
	gateway.register(Route{Method: "POST", Path: "/api/v1/staff/audit-events/export", Auth: authSession, Roles: exporters,
		StateChanging: true, Summary: "Export audit events as CSV.", Statuses: []int{200, 401, 403}, Handler: server.auditExport})
	gateway.register(Route{Method: "POST", Path: "/api/v1/staff/contact-email-export", Auth: authSession, Roles: exporters,
		StateChanging: true, Summary: "Export resident contacts as CSV.", Statuses: []int{200, 401, 403}, Handler: server.contactExport})
	gateway.register(Route{Method: "POST", Path: "/api/v1/staff/mail/preview", Auth: authSession, Roles: staffReaders,
		StateChanging: true, Summary: "Preview a message.", Request: "Any", Response: "Any",
		Statuses: []int{200, 401, 403, 422}, Handler: server.mailPreview})
	gateway.register(Route{Method: "POST", Path: "/api/v1/staff/mail", Auth: authSession, Roles: staffReaders,
		StateChanging: true, Summary: "Send a message.", Request: "Any", Response: "Any",
		Statuses: []int{202, 401, 403, 409, 422}, Handler: server.mailSend})
	gateway.register(Route{Method: "GET", Path: "/api/v1/staff/mail/{delivery_id}", Auth: authSession, Roles: staffReaders,
		Summary: "One delivery.", Response: "Any", Statuses: []int{200, 401, 403, 404}, Handler: server.mailRead})
	gateway.register(Route{Method: "POST", Path: "/api/v1/portal/attachments", Auth: authPublic, StateChanging: true,
		Summary: "Stage an attachment.", Response: "Any", Statuses: []int{201, 422}, Handler: server.attachmentStage})
	gateway.register(Route{Method: "GET", Path: "/api/v1/attachments/{attachment_id}", Auth: authSession,
		Summary: "Release a staged attachment to the account that staged it.", Response: "Any",
		Statuses: []int{200, 401, 403, 404}, Handler: server.attachmentRead})

	// --- The data-access layer: Sections 4, 5, 6 and 14 ---------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/data/models", Auth: authSession, Roles: admins,
		Summary: "The declared data models.", Response: "ListResponse",
		Statuses: []int{200, 401, 403}, Handler: server.modelList})
	gateway.register(Route{Method: "POST", Path: "/api/v1/data/models", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Declare a data model.", Request: "Model", Response: "Model",
		Statuses: []int{201, 401, 403, 422}, Handler: server.modelDeclare})
	gateway.register(Route{Method: "GET", Path: "/api/v1/data/models/{model}", Auth: authSession, Roles: admins,
		Summary: "One declared data model.", Response: "Model",
		Statuses: []int{200, 401, 403, 404}, Handler: server.modelRead})
	gateway.register(Route{Method: "PATCH", Path: "/api/v1/data/models/{model}", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Add, widen or deactivate a field.", Request: "ModelAlteration",
		Response: "Model", Statuses: []int{200, 401, 403, 404, 422}, Handler: server.modelAlter})

	gateway.register(Route{Method: "GET", Path: "/api/v1/data/models/{model}/records", Auth: authSession, Roles: staffReaders,
		Summary: "The records of one data model.", Response: "ListResponse",
		Statuses: []int{200, 400, 401, 403, 404, 422}, Handler: server.recordList})
	gateway.register(Route{Method: "POST", Path: "/api/v1/data/models/{model}/records", Auth: authSession, Roles: staffReaders,
		StateChanging: true, Summary: "Store a record.", Request: "RecordValues", Response: "Record",
		Statuses: []int{201, 401, 403, 404, 422}, Handler: server.recordCreate})
	gateway.register(Route{Method: "GET", Path: "/api/v1/data/models/{model}/records/{id}", Auth: authSession, Roles: staffReaders,
		Summary: "One record.", Response: "Record", Statuses: []int{200, 401, 403, 404}, Handler: server.recordRead})
	gateway.register(Route{Method: "PATCH", Path: "/api/v1/data/models/{model}/records/{id}", Auth: authSession, Roles: staffReaders,
		StateChanging: true, Summary: "Change a record.", Request: "RecordValues", Response: "Record",
		Statuses: []int{200, 401, 403, 404, 409, 422, 428}, Handler: server.recordUpdate})
	gateway.register(Route{Method: "DELETE", Path: "/api/v1/data/models/{model}/records/{id}", Auth: authSession, Roles: staffReaders,
		StateChanging: true, Summary: "Remove a record.", Response: "Status",
		Statuses: []int{200, 401, 403, 404, 409, 428}, Handler: server.recordDelete})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/imports", Auth: authSession, Roles: admins,
		StateChanging: true, Summary: "Import resident accounts from the City's migration document.", Request: "ImportDocument",
		Response: "Accepted", Statuses: []int{202, 401, 403, 422}, Handler: server.importHandler})
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/imports", Auth: authSession, Roles: admins,
		Summary: "List resident-account imports.", Response: "ListResponse",
		Statuses: []int{200, 401, 403}, Handler: server.importList})

	// --- Asynchronous operations: Section 7 ---------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/operations/{operation_id}", Auth: authSession,
		Summary: "The state of an operation the caller started.", Response: "Operation",
		Statuses: []int{200, 401, 403, 404}, Handler: server.operationRead})

	// --- The export API: Section 13 -----------------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/export/{entity}", Auth: authBearer,
		Scopes: []string{"crm.export"}, RateLimited: true,
		Summary: "The paged export the City's other systems read.", Response: "ExportResponse",
		Statuses: []int{200, 400, 401, 403, 404, 422, 429}, Handler: server.exportHandler})

	// --- Integration clients: Section 12 ------------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/v1/admin/integration-clients", Auth: authSession, Roles: admins,
		Summary: "The registered integration clients.", Response: "ListResponse",
		Statuses: []int{200, 401, 403}, Handler: server.clientList})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/integration-clients/{client_id}/revoke", Auth: authSession,
		Roles: admins, StateChanging: true, Summary: "Revoke an integration client.",
		Response: "IntegrationClient", Statuses: []int{200, 401, 403, 404}, Handler: server.clientRevoke})
	gateway.register(Route{Method: "POST", Path: "/api/v1/admin/integration-clients/{client_id}/reinstate", Auth: authSession,
		Roles: admins, StateChanging: true, Summary: "Reinstate an integration client.",
		Response: "IntegrationClient", Statuses: []int{200, 401, 403, 404}, Handler: server.clientReinstate})

	// --- The gateway root: Sections 9, 10 and 11 ----------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/gateway/routes", Auth: authSession, Roles: admins,
		Summary: "Every registered route.", Response: "ListResponse",
		Statuses: []int{200, 401, 403}, Handler: server.routeListing})
	gateway.register(Route{Method: "POST", Path: "/api/gateway/sink/{sink_key}", Auth: authSignature, StateChanging: true,
		Summary: "Receive a signed message from one of the City's other systems.",
		Request: "SinkMessage", Response: "SinkReceipt",
		Statuses: []int{202, 401, 404, 422, 503}, Handler: server.sinkReceive})
	gateway.register(Route{Method: "GET", Path: "/api/gateway/sink/{sink_key}/messages", Auth: authSession, Roles: admins,
		Summary: "The messages a sink has received.", Response: "ListResponse",
		Statuses: []int{200, 401, 403, 404, 503}, Handler: server.sinkMessages})
	gateway.register(Route{Method: "GET", Path: "/api/gateway/events", Auth: authSession, Roles: admins,
		Summary: "The published domain events.", Response: "ListResponse",
		Statuses: []int{200, 401, 403, 503}, Handler: server.eventList})
	gateway.register(Route{Method: "POST", Path: "/api/gateway/events/{event_id}/redeliver", Auth: authSession,
		Roles: admins, StateChanging: true, Summary: "Redeliver a published event, reusing its identifier.",
		Response: "Any", Statuses: []int{200, 401, 403, 404}, Handler: server.eventRedeliver})

	// --- The generated description: Section 16 ------------------------------------------------
	gateway.register(Route{Method: "GET", Path: "/api/docs", Auth: authPublic,
		Summary:  "The generated description of the operations this application serves.",
		Response: "Any", Statuses: []int{200}, Handler: server.apiDescription})

	// --- Record composition: work order CMP -------------------------------------------------
	server.registerComposeRoutes()

	// The catch-all. An unmatched request below /api/ answers 404 NOT_FOUND, which is what
	// B/current-system.md describes and what provision 8.4 requires of an unserved root.
	// It is registered through the gateway, not beside it, so provision 8.1 still holds.
	gateway.mux.HandleFunc("/", func(writer http.ResponseWriter, request *http.Request) {
		server.routeNotFound(writer, request)
	})
}
