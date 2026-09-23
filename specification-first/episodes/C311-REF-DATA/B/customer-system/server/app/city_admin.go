package app

import (
	"fmt"
	"net/http"
	"slices"
	"strconv"
	"strings"
)

func (server *service) registerAdminRecordRoutes() {
	server.mux.HandleFunc("GET /api/v1/admin/branding", server.brandingRead)
	server.mux.HandleFunc("PATCH /api/v1/admin/branding", server.brandingPatch)
	server.mux.HandleFunc("GET /api/v1/admin/branding/versions", server.brandingVersions)
	server.mux.HandleFunc("POST /api/v1/admin/branding/{action}", server.brandingAction)
	server.mux.HandleFunc("GET /api/v1/admin/content", server.contentList)
	server.mux.HandleFunc("GET /api/v1/admin/content/{content_key}", server.contentRead)
	server.mux.HandleFunc("PATCH /api/v1/admin/content/{content_key}", server.contentPatch)
	server.mux.HandleFunc("GET /api/v1/admin/content/{content_key}/versions", server.contentVersions)
	server.mux.HandleFunc("POST /api/v1/admin/content/{content_key}/{action}", server.contentAction)
	server.mux.HandleFunc("GET /api/v1/admin/help/{help_key}", server.helpAdminRead)
	server.mux.HandleFunc("PATCH /api/v1/admin/help/{help_key}", server.helpAdminPatch)
	server.mux.HandleFunc("GET /api/v1/admin/help/{help_key}/versions", server.helpAdminVersions)
	server.mux.HandleFunc("POST /api/v1/admin/help/{help_key}/{action}", server.helpAdminAction)
	server.mux.HandleFunc("GET /api/v1/public/branding", server.publicBranding)
	server.mux.HandleFunc("GET /api/v1/public/content/{content_key}", server.publicContent)
}

func adminRecordResponse(record *AdminRecord) map[string]any {
	return map[string]any{"kind": record.Kind, "key": record.Key, "draft": record.Draft, "published": record.Published, "version": record.Version, "updated_at": record.UpdatedAt}
}

func (server *service) readRecord(writer http.ResponseWriter, request *http.Request, kind string, key *string) {
	if _, ok := server.requireRole(writer, request, "platform_administrator"); !ok {
		return
	}
	var record *AdminRecord
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		if found := state.Records[stateKey(kind, key)]; found != nil {
			copy := *found
			record = &copy
		}
		return nil
	})
	if record == nil {
		server.notFound(writer, "The requested administrative record was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, adminRecordResponse(record))
}

func (server *service) patchRecord(writer http.ResponseWriter, request *http.Request, kind string, key *string) {
	actor, ok := server.requireRole(writer, request, "platform_administrator")
	if !ok {
		return
	}
	var draft any
	if decodeJSON(request, &draft) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if field := validateAdminDraft(kind, draft); field != "" {
		writeValidationError(writer, fieldError{Field: field, Code: "INVALID_VALUE"})
		return
	}
	var result *AdminRecord
	err := server.city.Update(request.Context(), func(state *CityState) error {
		record := state.Records[stateKey(kind, key)]
		if record == nil {
			return errInvalidState
		}
		if !checkVersion(writer, request, record.Version) {
			return errResponseWritten
		}
		before := map[string]any{"draft": cloneJSON(record.Draft)}
		record.Draft, record.Version, record.UpdatedAt = cloneJSON(draft), record.Version+1, nowUTC()
		state.addAudit(actor, strings.ToLower(kind), keyValue(key), strings.ToLower(kind)+".draft.updated", requestIDFrom(request), before, map[string]any{"draft": cloneJSON(record.Draft)}, nil)
		copy := *record
		result = &copy
		return nil
	})
	if err != nil {
		if err == errResponseWritten {
			return
		}
		server.notFound(writer, "The requested administrative record was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, adminRecordResponse(result))
}

func validateAdminDraft(kind string, draft any) string {
	object, ok := draft.(map[string]any)
	if !ok {
		return "/draft"
	}
	if kind == "BRANDING" {
		required := []string{"organisation_name", "logo", "favicon", "public_wallpaper", "login_header", "public_header", "public_footer", "primary_colour", "accent_colour", "font_family"}
		for _, field := range required {
			value, present := object[field]
			text, stringValue := value.(string)
			if !present || !stringValue || strings.TrimSpace(text) == "" {
				return "/" + field
			}
		}
		if !slices.Contains([]string{"System Sans", "Inter", "Source Sans 3"}, object["font_family"].(string)) {
			return "/font_family"
		}
		return ""
	}
	for language, value := range object {
		if !supportedLanguage(language) {
			return "/" + language
		}
		if _, ok := value.(string); !ok {
			return "/" + language
		}
	}
	if _, ok := object["EN"].(string); !ok {
		return "/EN"
	}
	return ""
}

var errResponseWritten = fmt.Errorf("response written")

func checkVersion(writer http.ResponseWriter, request *http.Request, current int) bool {
	value := request.Header.Get("If-Match")
	if value == "" {
		writeJSON(writer, http.StatusPreconditionRequired, map[string]any{"error": "EXPECTED_VERSION_REQUIRED", "message": "If-Match is required.", "retryable": false})
		return false
	}
	expected, err := strconv.Atoi(strings.Trim(value, `"`))
	if err != nil || value != fmt.Sprintf(`"%d"`, expected) || expected != current {
		writeJSON(writer, http.StatusConflict, map[string]any{"error": "VERSION_CONFLICT", "message": "The record has changed.", "retryable": false, "current_version": current})
		return false
	}
	return true
}

func (server *service) recordAction(writer http.ResponseWriter, request *http.Request, kind string, key *string, action string) {
	actor, ok := server.requireRole(writer, request, "platform_administrator")
	if !ok {
		return
	}
	var response any
	err := server.city.Update(request.Context(), func(state *CityState) error {
		record := state.Records[stateKey(kind, key)]
		if record == nil {
			return errInvalidState
		}
		switch action {
		case "preview":
			response = map[string]any{"kind": record.Kind, "key": record.Key, "preview_version": record.Version + 1, "state": cloneJSON(record.Draft), "generated_at": nowUTC()}
			return nil
		case "versions":
			items := make([]PublishedState, len(record.History))
			for i := range record.History {
				items[len(items)-1-i] = record.History[i]
			}
			response = map[string]any{"items": items}
			return nil
		case "publish", "rollback":
			if !checkVersion(writer, request, record.Version) {
				return errResponseWritten
			}
			before := map[string]any{"published": cloneJSON(record.Published)}
			if action == "publish" {
				record.Published = cloneJSON(record.Draft)
			} else {
				if len(record.History) < 2 {
					writeValidationError(writer, fieldError{Field: "", Code: "INVALID_VALUE"})
					return errResponseWritten
				}
				record.Published = cloneJSON(record.History[len(record.History)-2].State)
			}
			record.Version++
			record.UpdatedAt = nowUTC()
			record.History = append(record.History, PublishedState{Version: record.Version, PublishedAt: record.UpdatedAt, PublishedBy: actor.ID, State: cloneJSON(record.Published)})
			state.addAudit(actor, strings.ToLower(kind), keyValue(key), strings.ToLower(kind)+"."+action, requestIDFrom(request), before, map[string]any{"published": cloneJSON(record.Published)}, nil)
			response = adminRecordResponse(record)
			return nil
		default:
			return errInvalidState
		}
	})
	if err != nil {
		if err == errResponseWritten {
			return
		}
		server.notFound(writer, "The requested operation was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, response)
}

func keyValue(key *string) string {
	if key == nil {
		return "branding"
	}
	return *key
}
func stringKey(value string) *string { return &value }

func (server *service) notFound(writer http.ResponseWriter, message string) {
	writeJSON(writer, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "message": message, "retryable": false})
}
func (server *service) brandingRead(w http.ResponseWriter, r *http.Request) {
	server.readRecord(w, r, "BRANDING", nil)
}
func (server *service) brandingPatch(w http.ResponseWriter, r *http.Request) {
	server.patchRecord(w, r, "BRANDING", nil)
}
func (server *service) brandingAction(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "BRANDING", nil, r.PathValue("action"))
}
func (server *service) brandingVersions(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "BRANDING", nil, "versions")
}
func (server *service) contentRead(w http.ResponseWriter, r *http.Request) {
	server.readRecord(w, r, "CONTENT", stringKey(r.PathValue("content_key")))
}
func (server *service) contentPatch(w http.ResponseWriter, r *http.Request) {
	server.patchRecord(w, r, "CONTENT", stringKey(r.PathValue("content_key")))
}
func (server *service) contentAction(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "CONTENT", stringKey(r.PathValue("content_key")), r.PathValue("action"))
}
func (server *service) contentVersions(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "CONTENT", stringKey(r.PathValue("content_key")), "versions")
}
func (server *service) helpAdminRead(w http.ResponseWriter, r *http.Request) {
	server.readRecord(w, r, "HELP", stringKey(r.PathValue("help_key")))
}
func (server *service) helpAdminPatch(w http.ResponseWriter, r *http.Request) {
	server.patchRecord(w, r, "HELP", stringKey(r.PathValue("help_key")))
}
func (server *service) helpAdminAction(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "HELP", stringKey(r.PathValue("help_key")), r.PathValue("action"))
}
func (server *service) helpAdminVersions(w http.ResponseWriter, r *http.Request) {
	server.recordAction(w, r, "HELP", stringKey(r.PathValue("help_key")), "versions")
}

func (server *service) contentList(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "platform_administrator"); !ok {
		return
	}
	items := []map[string]any{}
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		for _, key := range []string{"HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"} {
			if record := state.Records["CONTENT:"+key]; record != nil {
				items = append(items, adminRecordResponse(record))
			}
		}
		return nil
	})
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

func (server *service) publicRecord(writer http.ResponseWriter, request *http.Request, kind string, key *string) {
	var record *AdminRecord
	_ = server.city.Read(request.Context(), func(state *CityState) error { record = state.Records[stateKey(kind, key)]; return nil })
	if record == nil || record.Published == nil {
		server.notFound(writer, "The requested published content was not found.")
		return
	}
	if kind == "BRANDING" {
		writeJSON(writer, http.StatusOK, record.Published)
		return
	}
	language := server.selectLanguageWithAccount(request)
	translations, _ := record.Published.(map[string]any)
	value, languageUsed := translations[language], language
	if value == nil {
		value, languageUsed = translations["EN"], "EN"
	}
	writeJSON(writer, http.StatusOK, map[string]any{"key": keyValue(key), "language": language, "content_language": languageUsed, "content": value, "version": record.Version, "updated_at": record.UpdatedAt})
}

func (server *service) publicBranding(w http.ResponseWriter, r *http.Request) {
	server.publicRecord(w, r, "BRANDING", nil)
}
func (server *service) publicContent(w http.ResponseWriter, r *http.Request) {
	server.publicRecord(w, r, "CONTENT", stringKey(r.PathValue("content_key")))
}

func (server *service) selectLanguageWithAccount(request *http.Request) string {
	if value := request.URL.Query().Get("language"); supportedLanguage(value) {
		return value
	}
	if cookie, err := request.Cookie(languageCookie); err == nil && supportedLanguage(cookie.Value) {
		return cookie.Value
	}
	if account, _ := server.accountForRequest(request); account != nil && supportedLanguage(account.PreferredLanguage) {
		return account.PreferredLanguage
	}
	return defaultLanguage
}

func (server *service) identityRead(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "platform_administrator"); !ok {
		return
	}
	version := 1
	settings := defaultIdentityConfig()
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		version = state.IdentityVersion
		settings = state.IdentityConfig
		return nil
	})
	writeJSON(writer, http.StatusOK, server.identityProjection(version, settings))
}

func (server *service) identityProjection(version int, settings IdentityConfig) map[string]any {
	return map[string]any{"oidc": map[string]any{"issuer": server.config.OIDCIssuerURL, "client_id": server.config.OIDCClientID, "enabled": settings.OIDCEnabled, "secret_configured": server.config.OIDCClientSecret != ""}, "saml": map[string]any{"metadata_url": server.config.SAMLMetadataURL, "entity_id": server.config.SAMLEntityID, "enabled": settings.SAMLEnabled}, "role_mappings": map[string]any{"claim": "roles", "allowed": settings.AllowedRoles}, "version": version}
}

func (server *service) identityUpdate(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "platform_administrator")
	if !ok {
		return
	}
	var body struct {
		OIDC *struct {
			Enabled *bool `json:"enabled"`
		} `json:"oidc"`
		SAML *struct {
			Enabled *bool `json:"enabled"`
		} `json:"saml"`
		RoleMappings *struct {
			Allowed []string `json:"allowed"`
		} `json:"role_mappings"`
	}
	if decodeJSON(request, &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if body.RoleMappings != nil {
		if len(body.RoleMappings.Allowed) == 0 {
			writeValidationError(writer, fieldError{Field: "/role_mappings/allowed", Code: "INVALID_VALUE"})
			return
		}
		for _, role := range body.RoleMappings.Allowed {
			if !slices.Contains(staffFederatedRoles, role) {
				writeValidationError(writer, fieldError{Field: "/role_mappings/allowed", Code: "INVALID_VALUE"})
				return
			}
		}
	}
	version := 0
	settings := defaultIdentityConfig()
	err := server.city.Update(request.Context(), func(state *CityState) error {
		if !checkVersion(writer, request, state.IdentityVersion) {
			return errResponseWritten
		}
		before := state.IdentityVersion
		if body.OIDC != nil && body.OIDC.Enabled != nil {
			state.IdentityConfig.OIDCEnabled = *body.OIDC.Enabled
		}
		if body.SAML != nil && body.SAML.Enabled != nil {
			state.IdentityConfig.SAMLEnabled = *body.SAML.Enabled
		}
		if body.RoleMappings != nil {
			state.IdentityConfig.AllowedRoles = append([]string(nil), body.RoleMappings.Allowed...)
		}
		state.IdentityVersion++
		version = state.IdentityVersion
		settings = state.IdentityConfig
		state.addAudit(actor, "identity_configuration", "identity", "identity.updated", requestIDFrom(request), map[string]any{"version": before}, map[string]any{"version": version}, nil)
		return nil
	})
	if err == errResponseWritten {
		return
	}
	writeJSON(writer, http.StatusOK, server.identityProjection(version, settings))
}

func (server *service) integrationsRead(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "platform_administrator"); !ok {
		return
	}
	items := []*Integration{}
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		items = append(items, state.Integrations["mail"], state.Integrations["identity"])
		return nil
	})
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}
func (server *service) integrationRead(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "platform_administrator"); !ok {
		return
	}
	var item *Integration
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		item = state.Integrations[request.PathValue("integration_id")]
		return nil
	})
	if item == nil {
		server.notFound(writer, "The integration was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, item)
}
func (server *service) integrationRotate(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "platform_administrator")
	if !ok {
		return
	}
	id := request.PathValue("integration_id")
	credential := randomToken("cred_")
	found := false
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		if state.Integrations[id] == nil {
			return nil
		}
		found = true
		state.addAudit(actor, "integration", id, "integration.credential.rotated", requestIDFrom(request), map[string]any{}, map[string]any{}, nil)
		return nil
	})
	if !found {
		server.notFound(writer, "The integration was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{"integration_id": id, "credential": credential})
}
