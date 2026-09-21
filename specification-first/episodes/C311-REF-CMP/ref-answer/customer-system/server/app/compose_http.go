package app

// The compose boundary root (CMP 18.1) and the administration operations of CMP Sections 15 and 16.
// Every operation is registered on the gateway (CMP 18.2), so correlation, authentication, the
// cross-site request forgery check and the typed-error boundary apply unchanged.

import (
	"context"
	"database/sql"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"mime"
	"net/http"
	"reflect"
	"slices"
	"sort"
	"strings"
	"time"
)

func (server *service) registerComposeRoutes() {
	gateway := server.gateway
	reg := func(method, path string, roles []string, summary, response string, statuses []int, handler http.HandlerFunc) {
		gateway.register(Route{Method: method, Path: path, Auth: authSession, Roles: roles,
			StateChanging: method != "GET", Summary: summary, Request: map[bool]string{true: "Any", false: ""}[method != "GET" && method != "DELETE"],
			Response: response, Statuses: statuses, Handler: handler})
	}
	ns := "/api/compose/namespaces/{namespace_id}"
	mod := ns + "/modules/{module_id}"
	rec := mod + "/records/{record_id}"
	reg("GET", "/api/compose/namespaces", staffRoles, "The namespaces.", "Any", []int{200, 401, 403}, server.cmpNamespaceList)
	reg("POST", "/api/compose/namespaces", admins, "Create a namespace.", "Any", []int{201, 401, 403, 422}, server.cmpNamespaceCreate)
	reg("GET", ns, admins, "One namespace.", "Any", []int{200, 401, 403, 404}, server.cmpNamespaceRead)
	reg("PATCH", ns, admins, "Change a namespace.", "Any", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpNamespacePatch)
	reg("DELETE", ns, admins, "Remove a namespace.", "Status", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpNamespaceDelete)
	reg("GET", ns+"/export", admins, "Export a namespace's definitions as one document.", "Any", []int{200, 401, 403, 404}, server.cmpNamespaceExport)
	reg("POST", ns+"/import", admins, "Import a namespace document.", "Any", []int{200, 401, 403, 404, 422}, server.cmpNamespaceImport)
	reg("GET", "/api/compose/applications", nil, "The applications the caller may open.", "Any", []int{200, 401}, server.cmpApplicationList)

	reg("GET", ns+"/modules", admins, "The modules of a namespace.", "Any", []int{200, 401, 403, 404}, server.cmpModuleList)
	reg("POST", ns+"/modules", admins, "Create a module.", "Any", []int{201, 401, 403, 404, 422}, server.cmpModuleCreate)
	reg("GET", mod, admins, "One module.", "Any", []int{200, 401, 403, 404}, server.cmpModuleRead)
	reg("PATCH", mod, admins, "Change a module.", "Any", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpModulePatch)
	reg("DELETE", mod, admins, "Remove a module.", "Status", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpModuleDelete)
	reg("GET", mod+"/permissions", admins, "A module's permission rules.", "Any", []int{200, 401, 403, 404}, server.cmpPermissionsRead)
	reg("PATCH", mod+"/permissions", admins, "Change a module's permission rules.", "Any", []int{200, 401, 403, 404, 422}, server.cmpPermissionsPatch)

	reg("GET", mod+"/records", nil, "The records of a module.", "ListResponse", []int{200, 400, 401, 403, 404, 422}, server.cmpRecordList)
	reg("POST", mod+"/records", nil, "Create a record.", "Any", []int{201, 401, 403, 404, 422}, server.cmpRecordCreate)
	reg("GET", rec, nil, "One record.", "Any", []int{200, 401, 403, 404}, server.cmpRecordRead)
	reg("PATCH", rec, nil, "Change a record.", "Record", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpRecordPatch)
	reg("DELETE", rec, nil, "Remove a record.", "Status", []int{200, 401, 403, 404, 409, 428}, server.cmpRecordDelete)
	reg("GET", rec+"/revisions", nil, "A record's revisions.", "Any", []int{200, 401, 403, 404}, server.cmpRevisionList)
	reg("GET", rec+"/comments", nil, "A record's comments.", "Any", []int{200, 401, 403, 404}, server.cmpCommentList)
	reg("POST", rec+"/comments", nil, "Add a comment to a record.", "Any", []int{201, 401, 403, 404, 422}, server.cmpCommentCreate)
	reg("GET", "/api/compose/attachments/{attachment_id}", nil, "Download a record attachment.", "Any", []int{200, 401, 403, 404}, server.cmpAttachmentRead)

	reg("GET", ns+"/pages", admins, "The pages of a namespace.", "Any", []int{200, 401, 403, 404}, server.cmpPageList)
	reg("POST", ns+"/pages", admins, "Create a page.", "Any", []int{201, 401, 403, 404, 422}, server.cmpPageCreate)
	reg("GET", ns+"/pages/{page_id}", staffRoles, "One page.", "Any", []int{200, 401, 403, 404}, server.cmpPageRead)
	reg("PATCH", ns+"/pages/{page_id}", admins, "Change a page.", "Any", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpPagePatch)
	reg("DELETE", ns+"/pages/{page_id}", admins, "Remove a page.", "Status", []int{200, 401, 403, 404, 409, 428}, server.cmpPageDelete)
	reg("GET", ns+"/navigation", staffRoles, "The navigation tree the caller may open.", "Any", []int{200, 401, 403, 404}, server.cmpNavigation)

	reg("GET", ns+"/charts", admins, "The charts of a namespace.", "Any", []int{200, 401, 403, 404}, server.cmpChartList)
	reg("POST", ns+"/charts", admins, "Create a chart.", "Any", []int{201, 401, 403, 404, 422}, server.cmpChartCreate)
	reg("GET", ns+"/charts/{chart_id}", admins, "One chart.", "Any", []int{200, 401, 403, 404}, server.cmpChartRead)
	reg("PATCH", ns+"/charts/{chart_id}", admins, "Change a chart.", "Any", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpChartPatch)
	reg("DELETE", ns+"/charts/{chart_id}", admins, "Remove a chart.", "Status", []int{200, 401, 403, 404, 409, 428}, server.cmpChartDelete)
	reg("GET", ns+"/charts/{chart_id}/report", nil, "A chart's report over the caller's scope.", "Any", []int{200, 401, 403, 404, 422}, server.cmpChartReport)

	reg("GET", "/api/v1/admin/custom-fields", admins, "The custom-field definitions.", "Any", []int{200, 401, 403}, server.cmpCustomFieldList)
	reg("POST", "/api/v1/admin/custom-fields", admins, "Define a custom field.", "Any", []int{201, 401, 403, 422}, server.cmpCustomFieldCreate)
	reg("PATCH", "/api/v1/admin/custom-fields/{field_key}", admins, "Change a custom field.", "Any", []int{200, 401, 403, 404, 409, 422, 428}, server.cmpCustomFieldPatch)
	reg("GET", "/api/v1/admin/contact-categories", admins, "The contact categories.", "Any", []int{200, 401, 403}, server.cmpCategoryList)
	reg("POST", "/api/v1/admin/contact-categories", admins, "Add a contact category.", "Any", []int{201, 401, 403, 422}, server.cmpCategoryCreate)
	reg("PATCH", "/api/v1/admin/contact-categories/{category_code}", admins, "Change a contact category.", "Any", []int{200, 401, 403, 404, 422}, server.cmpCategoryPatch)
}

// ---------------------------------------------------------------------------
// Shared helpers.

func callerAccount(request *http.Request) *Account {
	if principal := principalFrom(request); principal != nil {
		return principal.Account
	}
	return nil
}

func isStaffAccount(account *Account) bool {
	return account != nil && account.ActorType == "staff"
}

func rfc(value time.Time) string { return value.UTC().Format(time.RFC3339) }

func writeExpectedVersionRequired(writer http.ResponseWriter) {
	writeJSON(writer, http.StatusPreconditionRequired, map[string]any{
		"error": "EXPECTED_VERSION_REQUIRED", "message": "If-Match is required.", "retryable": false})
}

func writeVersionConflict(writer http.ResponseWriter, current int) {
	writeJSON(writer, http.StatusConflict, map[string]any{
		"error": "VERSION_CONFLICT", "message": "The resource has changed.", "retryable": false, "current_version": current})
}

// requireIfMatch applies the accepted concurrency rule. A malformed value counts as missing
// (CMP/CS, "Data services and the API gateway").
func requireIfMatch(writer http.ResponseWriter, request *http.Request) (int, bool) {
	version, present := expectedVersion(request)
	if !present || version < 1 {
		writeExpectedVersionRequired(writer)
		return 0, false
	}
	return version, true
}

func decodeBody(request *http.Request, limit int64, target any) error {
	decoder := json.NewDecoder(io.LimitReader(request.Body, limit))
	decoder.DisallowUnknownFields()
	return decoder.Decode(target)
}

func (server *service) composeAudit(request *http.Request, entityType, entityID, eventType string, before, after map[string]any) {
	account := callerAccount(request)
	if before == nil {
		before = map[string]any{}
	}
	if after == nil {
		after = map[string]any{}
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		state.addAudit(account, entityType, entityID, eventType, requestIDFrom(request), before, after, nil)
		return nil
	})
}

func (server *service) composeUnavailable(writer http.ResponseWriter, event string, err error) {
	server.logger.Event("warn", "compose", event, map[string]any{"error_type": errorType(err)})
	writeUnavailable(writer)
}

// namespaceFor resolves the namespace path value. requireEnabled applies CMP 4.8 and 7.10.
func (server *service) namespaceFor(writer http.ResponseWriter, request *http.Request, requireEnabled bool) (*ComposeNamespace, bool) {
	namespace, err := server.compose.Namespace(request.Context(), server.compose.db, request.PathValue("namespace_id"))
	if err != nil || (requireEnabled && !namespace.Enabled) {
		server.notFound(writer, "The namespace was not found.")
		return nil, false
	}
	return namespace, true
}

func (server *service) moduleFor(writer http.ResponseWriter, request *http.Request, requireEnabled bool) (*ComposeNamespace, *ComposeModule, bool) {
	namespace, ok := server.namespaceFor(writer, request, requireEnabled)
	if !ok {
		return nil, nil, false
	}
	module, err := server.compose.Module(request.Context(), server.compose.db, namespace.NamespaceID, request.PathValue("module_id"))
	if err != nil {
		server.notFound(writer, "The module was not found.")
		return nil, nil, false
	}
	return namespace, module, true
}

// ---------------------------------------------------------------------------
// Record-level permissions (CMP Section 9).

type permissionAction string

const (
	actCreate permissionAction = "create"
	actRead   permissionAction = "read"
	actUpdate permissionAction = "update"
	actDelete permissionAction = "delete"
)

func (rule RoleRule) grants(action permissionAction) bool {
	switch action {
	case actCreate:
		return rule.Create
	case actRead:
		return rule.Read
	case actUpdate:
		return rule.Update
	case actDelete:
		return rule.Delete
	}
	return false
}

// mayAtAll reports whether any of the caller's roles grants the action on some record of the module.
func mayAtAll(module *ComposeModule, account *Account, action permissionAction) bool {
	if !isStaffAccount(account) {
		return false
	}
	for _, role := range account.Roles {
		if rule, ok := module.Definition.Permissions[role]; ok && rule.grants(action) {
			return true
		}
	}
	return false
}

// mayOn is the effective access decision for one record (CMP 9.4). A role without a rule has no
// authority (CMP 9.7). Roles are read from the session on every request (CMP 9.8).
func mayOn(module *ComposeModule, account *Account, action permissionAction, values map[string]any, createdBy string) bool {
	if !isStaffAccount(account) {
		return false
	}
	for _, role := range account.Roles {
		rule, ok := module.Definition.Permissions[role]
		if !ok || !rule.grants(action) {
			continue
		}
		if rule.Condition == nil || conditionHolds(*rule.Condition, account, values, createdBy) {
			return true
		}
	}
	return false
}

func conditionHolds(condition RecordCondition, account *Account, values map[string]any, createdBy string) bool {
	switch condition.Kind {
	case "creator":
		return createdBy != "" && createdBy == account.ID
	case "department", "district":
		allowed := account.DepartmentCodes
		if condition.Kind == "district" {
			allowed = account.DistrictCodes
		}
		value, ok := values[condition.Field]
		if !ok || value == nil {
			return false
		}
		candidates := []any{value}
		if list, ok := value.([]any); ok {
			candidates = list
		}
		for _, candidate := range candidates {
			if slices.Contains(allowed, fmt.Sprint(candidate)) {
				return true
			}
		}
	}
	return false
}

// ---------------------------------------------------------------------------
// Representations fixed by the Compose interface annex.

func namespaceJSON(namespace *ComposeNamespace) map[string]any {
	apps := namespace.ApplicationIDs
	if apps == nil {
		apps = []string{}
	}
	return map[string]any{"namespace_id": namespace.NamespaceID, "slug": namespace.Slug, "name": namespace.Name,
		"enabled": namespace.Enabled, "version": namespace.Version, "application_ids": apps,
		"created_at": rfc(namespace.CreatedAt), "updated_at": rfc(namespace.UpdatedAt)}
}

func fieldJSON(field ComposeField, language string) map[string]any {
	out := map[string]any{"handle": field.Handle, "label": composeLabel(field.Labels, language, field.Label),
		"type": field.Type, "required": field.Required, "unique": field.Unique, "multi": field.Multi, "active": field.Active}
	if len(field.Labels) > 0 {
		out["labels"] = field.Labels
	}
	if len(field.Options) > 0 {
		out["options"] = field.Options
	}
	if field.RefModule != "" {
		out["ref_module_id"] = field.RefModule
	}
	for name, value := range map[string]any{"min_length": field.MinLength, "max_length": field.MaxLength, "min": field.Min, "max": field.Max} {
		if !reflect.ValueOf(value).IsNil() {
			out[name] = value
		}
	}
	if field.Default != nil {
		out["default"] = field.Default
	}
	if field.MaxItems > 0 {
		out["max_items"] = field.MaxItems
	}
	if field.CustomKey != "" {
		out["custom_field_key"] = field.CustomKey
	}
	return out
}

func (server *service) moduleJSON(ctx context.Context, module *ComposeModule, language string) map[string]any {
	fields, err := server.compose.EffectiveFields(ctx, module)
	if err != nil {
		fields = module.Definition.Fields
	}
	rendered := make([]map[string]any, 0, len(fields))
	for _, field := range fields {
		rendered = append(rendered, fieldJSON(field, language))
	}
	return map[string]any{"module_id": module.ModuleID, "namespace_id": module.NamespaceID, "handle": module.Handle,
		"name": composeLabel(module.Definition.Labels, language, module.Definition.Name), "labels": module.Definition.Labels,
		"fields": rendered, "version": module.Version, "created_at": rfc(module.CreatedAt), "updated_at": rfc(module.UpdatedAt)}
}

func (server *service) attachmentMeta(ctx context.Context, ids []any) []map[string]any {
	out := []map[string]any{}
	for _, id := range ids {
		var meta struct {
			id, filename, media, uploader, sensitivity string
			size                                       int64
			uploaded                                   time.Time
		}
		err := server.compose.db.QueryRowContext(ctx, `SELECT attachment_id, filename, media_type, size, uploaded_by, uploaded_at, sensitivity
			FROM compose_attachment WHERE attachment_id = $1`, fmt.Sprint(id)).Scan(&meta.id, &meta.filename, &meta.media, &meta.size, &meta.uploader, &meta.uploaded, &meta.sensitivity)
		if err != nil {
			continue
		}
		out = append(out, map[string]any{"attachment_id": meta.id, "filename": meta.filename, "media_type": meta.media,
			"size": meta.size, "uploaded_by": meta.uploader, "uploaded_at": rfc(meta.uploaded), "sensitivity": meta.sensitivity})
	}
	return out
}

// recordJSON returns the active fields' values and any inactive field that holds a value (CMP 7.7).
func (server *service) recordJSON(ctx context.Context, record *ComposeRecord, fields []ComposeField) map[string]any {
	values := map[string]any{}
	for _, field := range fields {
		value, ok := record.Values[field.Handle]
		if !ok || value == nil {
			continue
		}
		if field.Type == "FILE" {
			if list, ok := value.([]any); ok {
				values[field.Handle] = server.attachmentMeta(ctx, list)
				continue
			}
		}
		values[field.Handle] = value
	}
	return map[string]any{"record_id": record.RecordID, "namespace_id": record.NamespaceID, "module_id": record.ModuleID,
		"values": values, "version": record.Version, "created_at": rfc(record.CreatedAt), "updated_at": rfc(record.UpdatedAt),
		"created_by": record.CreatedBy, "updated_by": record.UpdatedBy}
}

// ---------------------------------------------------------------------------
// Namespaces and applications (CMP Section 4).

func (server *service) cmpNamespaceList(writer http.ResponseWriter, request *http.Request) {
	namespaces, err := server.compose.Namespaces(request.Context())
	if err != nil {
		server.composeUnavailable(writer, "namespace_list_failed", err)
		return
	}
	items := []map[string]any{}
	for _, namespace := range namespaces {
		items = append(items, namespaceJSON(namespace))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

type namespaceInput struct {
	Slug           *string   `json:"slug"`
	Name           *string   `json:"name"`
	Enabled        *bool     `json:"enabled"`
	ApplicationIDs *[]string `json:"application_ids"`
}

func (server *service) validateNamespaceInput(ctx context.Context, input namespaceInput, create bool, selfID string) []fieldError {
	failures := []fieldError{}
	if input.Slug == nil {
		if create {
			failures = append(failures, fieldError{Field: "/slug", Code: "REQUIRED"})
		}
	} else if !slugPattern.MatchString(*input.Slug) {
		failures = append(failures, fieldError{Field: "/slug", Code: "INVALID_FORMAT"}) // CMP 4.4
	} else {
		var other string
		if err := server.compose.db.QueryRowContext(ctx, `SELECT namespace_id FROM compose_namespace WHERE slug = $1`, *input.Slug).Scan(&other); err == nil && other != selfID {
			failures = append(failures, fieldError{Field: "/slug", Code: "DUPLICATE"}) // CMP 4.3
		}
	}
	if input.Name == nil {
		if create {
			failures = append(failures, fieldError{Field: "/name", Code: "REQUIRED"})
		}
	} else if strings.TrimSpace(*input.Name) == "" || len(*input.Name) > 120 {
		failures = append(failures, fieldError{Field: "/name", Code: "INVALID_FORMAT"})
	}
	if input.ApplicationIDs != nil {
		if len(*input.ApplicationIDs) == 0 {
			failures = append(failures, fieldError{Field: "/application_ids", Code: "REQUIRED"}) // CMP 4.9
		}
		for index, id := range *input.ApplicationIDs {
			var found string
			if server.compose.db.QueryRowContext(ctx, `SELECT application_id FROM compose_application WHERE application_id = $1`, id).Scan(&found) != nil {
				failures = append(failures, fieldError{Field: fmt.Sprintf("/application_ids/%d", index), Code: "INVALID_VALUE"})
			}
		}
	}
	return failures
}

func (server *service) cmpNamespaceCreate(writer http.ResponseWriter, request *http.Request) {
	var input namespaceInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if failures := server.validateNamespaceInput(request.Context(), input, true, ""); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	enabled := true
	if input.Enabled != nil {
		enabled = *input.Enabled
	}
	apps := []string{"app_staff"}
	if input.ApplicationIDs != nil {
		apps = *input.ApplicationIDs
	}
	payload, _ := json.Marshal(apps)
	now := time.Now().UTC()
	id := randomToken("ns_")
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_namespace (namespace_id, slug, name, enabled, version, application_ids, created_at, updated_at)
		VALUES ($1,$2,$3,$4,1,$5,$6,$6)`, id, *input.Slug, *input.Name, enabled, payload, now); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/slug", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "namespace_create_failed", err)
		return
	}
	namespace, _ := server.compose.Namespace(request.Context(), server.compose.db, id)
	server.composeAudit(request, "compose_namespace", id, "namespace.created", nil, map[string]any{"slug": *input.Slug, "name": *input.Name, "enabled": enabled})
	writeJSON(writer, http.StatusCreated, namespaceJSON(namespace))
}

func (server *service) cmpNamespaceRead(writer http.ResponseWriter, request *http.Request) {
	if namespace, ok := server.namespaceFor(writer, request, false); ok {
		writeJSON(writer, http.StatusOK, namespaceJSON(namespace))
	}
}

func (server *service) cmpNamespacePatch(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	var input namespaceInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if version != namespace.Version {
		writeVersionConflict(writer, namespace.Version)
		return
	}
	if failures := server.validateNamespaceInput(request.Context(), input, false, namespace.NamespaceID); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	before := namespaceJSON(namespace)
	if input.Slug != nil {
		namespace.Slug = *input.Slug
	}
	if input.Name != nil {
		namespace.Name = *input.Name
	}
	if input.Enabled != nil {
		namespace.Enabled = *input.Enabled
	}
	if input.ApplicationIDs != nil {
		namespace.ApplicationIDs = *input.ApplicationIDs
	}
	apps, _ := json.Marshal(namespace.ApplicationIDs)
	result, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_namespace SET slug=$2, name=$3, enabled=$4, application_ids=$5,
		version=version+1, updated_at=now() WHERE namespace_id=$1 AND version=$6`, namespace.NamespaceID, namespace.Slug, namespace.Name, namespace.Enabled, apps, version)
	if err != nil {
		server.composeUnavailable(writer, "namespace_update_failed", err)
		return
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		current, _ := server.compose.Namespace(request.Context(), server.compose.db, namespace.NamespaceID)
		writeVersionConflict(writer, current.Version)
		return
	}
	updated, _ := server.compose.Namespace(request.Context(), server.compose.db, namespace.NamespaceID)
	server.composeAudit(request, "compose_namespace", namespace.NamespaceID, "namespace.updated",
		map[string]any{"slug": before["slug"], "name": before["name"], "enabled": before["enabled"]},
		map[string]any{"slug": updated.Slug, "name": updated.Name, "enabled": updated.Enabled})
	writeJSON(writer, http.StatusOK, namespaceJSON(updated))
}

func (server *service) cmpNamespaceDelete(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	if version != namespace.Version {
		writeVersionConflict(writer, namespace.Version)
		return
	}
	var count int
	_ = server.compose.db.QueryRowContext(request.Context(), `SELECT count(*) FROM compose_record WHERE namespace_id = $1`, namespace.NamespaceID).Scan(&count)
	if count > 0 {
		// CMP 4.7.
		writeValidationError(writer, fieldError{Field: "", Code: "CONFLICT"})
		return
	}
	tx, err := server.compose.db.BeginTx(request.Context(), nil)
	if err != nil {
		server.composeUnavailable(writer, "namespace_delete_failed", err)
		return
	}
	defer tx.Rollback()
	for _, table := range []string{"compose_page", "compose_chart", "compose_module", "compose_namespace"} {
		if _, err := tx.ExecContext(request.Context(), `DELETE FROM `+table+` WHERE namespace_id = $1`, namespace.NamespaceID); err != nil {
			server.composeUnavailable(writer, "namespace_delete_failed", err)
			return
		}
	}
	if err := tx.Commit(); err != nil {
		server.composeUnavailable(writer, "namespace_delete_failed", err)
		return
	}
	server.composeAudit(request, "compose_namespace", namespace.NamespaceID, "namespace.deleted", map[string]any{"slug": namespace.Slug}, nil)
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"})
}

func (server *service) cmpApplicationList(writer http.ResponseWriter, request *http.Request) {
	account := callerAccount(request)
	rows, err := server.compose.db.QueryContext(request.Context(), `SELECT application_id, handle, name, roles FROM compose_application ORDER BY position`)
	if err != nil {
		server.composeUnavailable(writer, "application_list_failed", err)
		return
	}
	defer rows.Close()
	namespaces, _ := server.compose.Namespaces(request.Context())
	items := []map[string]any{}
	for rows.Next() {
		var id, handle, name string
		var rolesJSON []byte
		if rows.Scan(&id, &handle, &name, &rolesJSON) != nil {
			continue
		}
		var roles []string
		_ = json.Unmarshal(rolesJSON, &roles)
		if !isStaffAccount(account) || !hasRole(account, roles...) {
			continue // CMP 4.11
		}
		associated := []string{}
		for _, namespace := range namespaces {
			if slices.Contains(namespace.ApplicationIDs, id) {
				associated = append(associated, namespace.NamespaceID)
			}
		}
		items = append(items, map[string]any{"application_id": id, "handle": handle, "name": name, "namespace_ids": associated})
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

// ---------------------------------------------------------------------------
// Modules and fields (CMP Section 5).

type fieldInput struct {
	Handle    string            `json:"handle"`
	Label     string            `json:"label"`
	Labels    map[string]string `json:"labels"`
	Type      string            `json:"type"`
	Required  bool              `json:"required"`
	Unique    bool              `json:"unique"`
	Multi     bool              `json:"multi"`
	Active    *bool             `json:"active"`
	Options   json.RawMessage   `json:"options"`
	RefModule string            `json:"ref_module_id"`
	MinLength *int              `json:"min_length"`
	MaxLength *int              `json:"max_length"`
	Min       *float64          `json:"min"`
	Max       *float64          `json:"max"`
	Default   any               `json:"default"`
	MaxItems  int               `json:"max_items"`
}

func parseOptions(raw json.RawMessage) ([]ChoiceValue, bool) {
	if len(raw) == 0 || string(raw) == "null" {
		return nil, true
	}
	var objects []ChoiceValue
	if json.Unmarshal(raw, &objects) == nil {
		// An object without an explicit active member is active.
		var probe []map[string]any
		_ = json.Unmarshal(raw, &probe)
		for index := range objects {
			if _, has := probe[index]["active"]; !has {
				objects[index].Active = true
			}
		}
		return objects, true
	}
	var plain []string
	if json.Unmarshal(raw, &plain) != nil {
		return nil, false
	}
	return choices(plain...), true
}

// buildFields validates a module's field list (CMP 5.4-5.9) and returns it in declared order.
func (server *service) buildFields(ctx context.Context, namespaceID string, inputs []fieldInput, prefix string) ([]ComposeField, []fieldError) {
	fields := []ComposeField{}
	failures := []fieldError{}
	seen := map[string]bool{}
	for index, input := range inputs {
		pointer := fmt.Sprintf("%s/%d", prefix, index)
		field := ComposeField{Handle: input.Handle, Label: input.Label, Labels: input.Labels, Type: input.Type, Required: input.Required,
			Unique: input.Unique, Multi: input.Multi, Active: input.Active == nil || *input.Active, RefModule: input.RefModule,
			MinLength: input.MinLength, MaxLength: input.MaxLength, Min: input.Min, Max: input.Max, Default: input.Default, MaxItems: input.MaxItems}
		if !handlePattern.MatchString(input.Handle) {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "INVALID_FORMAT"})
		} else if seen[input.Handle] {
			failures = append(failures, fieldError{Field: pointer + "/handle", Code: "DUPLICATE"}) // CMP 5.6
		}
		seen[input.Handle] = true
		if field.Label == "" && len(field.Labels) > 0 {
			field.Label = field.Labels["EN"]
		}
		if strings.TrimSpace(field.Label) == "" {
			failures = append(failures, fieldError{Field: pointer + "/label", Code: "REQUIRED"})
		}
		if !slices.Contains(composeFieldTypes, input.Type) {
			failures = append(failures, fieldError{Field: pointer + "/type", Code: "INVALID_VALUE"}) // CMP 5.7
		}
		options, ok := parseOptions(input.Options)
		if !ok {
			failures = append(failures, fieldError{Field: pointer + "/options", Code: "INVALID_FORMAT"})
		}
		field.Options = options
		if input.Type == "SELECT" && len(options) == 0 {
			failures = append(failures, fieldError{Field: pointer + "/options", Code: "REQUIRED"}) // CMP 5.8
		}
		if input.Type == "RECORD" {
			if input.RefModule == "" {
				failures = append(failures, fieldError{Field: pointer + "/ref_module_id", Code: "REQUIRED"}) // CMP 5.9
			} else if _, err := server.compose.Module(ctx, server.compose.db, namespaceID, input.RefModule); err != nil {
				failures = append(failures, fieldError{Field: pointer + "/ref_module_id", Code: "INVALID_VALUE"})
			}
		}
		if input.Type == "FILE" && (input.MaxItems < 0 || input.MaxItems > 5) {
			failures = append(failures, fieldError{Field: pointer + "/max_items", Code: "OUT_OF_RANGE"}) // CMP 13.7
		}
		if input.Type == "FILE" && input.Unique {
			failures = append(failures, fieldError{Field: pointer + "/unique", Code: "INVALID_VALUE"})
		}
		fields = append(fields, field)
	}
	return fields, failures
}

func (server *service) cmpModuleList(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	modules, err := server.compose.Modules(request.Context(), namespace.NamespaceID)
	if err != nil {
		server.composeUnavailable(writer, "module_list_failed", err)
		return
	}
	language := selectLanguage(request)
	items := []map[string]any{}
	for _, module := range modules {
		items = append(items, server.moduleJSON(request.Context(), module, language))
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items})
}

type moduleInput struct {
	Handle      *string              `json:"handle"`
	Name        *string              `json:"name"`
	Labels      map[string]string    `json:"labels"`
	Fields      *[]fieldInput        `json:"fields"`
	Permissions *map[string]RoleRule `json:"permissions"`
}

func (server *service) cmpModuleCreate(writer http.ResponseWriter, request *http.Request) {
	namespace, ok := server.namespaceFor(writer, request, false)
	if !ok {
		return
	}
	var input moduleInput
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	failures := []fieldError{}
	if input.Handle == nil || !handlePattern.MatchString(*input.Handle) {
		failures = append(failures, fieldError{Field: "/handle", Code: map[bool]string{true: "REQUIRED", false: "INVALID_FORMAT"}[input.Handle == nil]})
	} else if existing, _ := server.compose.Modules(request.Context(), namespace.NamespaceID); slices.ContainsFunc(existing, func(m *ComposeModule) bool { return m.Handle == *input.Handle }) {
		failures = append(failures, fieldError{Field: "/handle", Code: "DUPLICATE"}) // CMP 5.3
	}
	if input.Name == nil || strings.TrimSpace(*input.Name) == "" {
		failures = append(failures, fieldError{Field: "/name", Code: "REQUIRED"})
	}
	var fields []ComposeField
	if input.Fields != nil {
		var fieldFailures []fieldError
		fields, fieldFailures = server.buildFields(request.Context(), namespace.NamespaceID, *input.Fields, "/fields")
		failures = append(failures, fieldFailures...)
	}
	permissions := map[string]RoleRule{"platform_administrator": {Create: true, Read: true, Update: true, Delete: true}}
	if input.Permissions != nil {
		permissions = *input.Permissions
		failures = append(failures, validatePermissions(permissions, fields, "/permissions")...)
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	if fields == nil {
		fields = []ComposeField{}
	}
	definition := ModuleDefinition{Name: *input.Name, Labels: input.Labels, Fields: fields, Permissions: permissions}
	payload, _ := json.Marshal(definition)
	id := randomToken("mod_")
	now := time.Now().UTC()
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_module (module_id, namespace_id, handle, definition, version, created_at, updated_at)
		VALUES ($1,$2,$3,$4,1,$5,$5)`, id, namespace.NamespaceID, *input.Handle, payload, now); err != nil {
		if isUniqueViolation(err) {
			writeValidationError(writer, fieldError{Field: "/handle", Code: "DUPLICATE"})
			return
		}
		server.composeUnavailable(writer, "module_create_failed", err)
		return
	}
	handles := []string{}
	for _, field := range fields {
		handles = append(handles, field.Handle)
	}
	server.composeAudit(request, "compose_module", id, "module.created", nil, map[string]any{"handle": *input.Handle, "changed_fields": handles})
	module, _ := server.compose.ModuleByID(request.Context(), id)
	writeJSON(writer, http.StatusCreated, server.moduleJSON(request.Context(), module, selectLanguage(request)))
}

func validatePermissions(rules map[string]RoleRule, fields []ComposeField, prefix string) []fieldError {
	failures := []fieldError{}
	roles := make([]string, 0, len(rules))
	for role := range rules {
		roles = append(roles, role)
	}
	sort.Strings(roles)
	for _, role := range roles {
		rule := rules[role]
		if !slices.Contains(staffRoles, role) {
			failures = append(failures, fieldError{Field: prefix + "/" + role, Code: "INVALID_VALUE"})
			continue
		}
		if rule.Condition == nil {
			continue
		}
		switch rule.Condition.Kind {
		case "creator":
		case "department", "district":
			if !slices.ContainsFunc(fields, func(field ComposeField) bool { return field.Handle == rule.Condition.Field }) {
				failures = append(failures, fieldError{Field: prefix + "/" + role + "/condition/field", Code: "INVALID_VALUE"})
			}
		default:
			failures = append(failures, fieldError{Field: prefix + "/" + role + "/condition/kind", Code: "INVALID_VALUE"})
		}
	}
	return failures
}

func (server *service) cmpModuleRead(writer http.ResponseWriter, request *http.Request) {
	if _, module, ok := server.moduleFor(writer, request, false); ok {
		writeJSON(writer, http.StatusOK, server.moduleJSON(request.Context(), module, selectLanguage(request)))
	}
}

// cmpModulePatch changes a module's name, labels or field list. A supplied field list replaces the
// declared one in order. Removing a field that holds values (CMP 5.15) or changing a type that a
// stored value does not fit (CMP 5.16, 5.17) changes nothing.
func (server *service) cmpModulePatch(writer http.ResponseWriter, request *http.Request) {
	namespace, module, ok := server.moduleFor(writer, request, false)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	var input moduleInput
	if decodeBody(request, 1<<20, &input) != nil || input.Handle != nil || input.Permissions != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if version != module.Version {
		writeVersionConflict(writer, module.Version)
		return
	}
	definition := module.Definition
	changed := []string{}
	if input.Name != nil {
		if strings.TrimSpace(*input.Name) == "" {
			writeValidationError(writer, fieldError{Field: "/name", Code: "REQUIRED"})
			return
		}
		definition.Name = *input.Name
		changed = append(changed, "name")
	}
	if input.Labels != nil {
		definition.Labels = input.Labels
	}
	if input.Fields != nil {
		fields, failures := server.buildFields(request.Context(), namespace.NamespaceID, *input.Fields, "/fields")
		records, err := server.compose.Records(request.Context(), module.ModuleID)
		if err != nil {
			server.composeUnavailable(writer, "module_update_failed", err)
			return
		}
		customs, _ := server.compose.CustomFields(request.Context())
		for index, field := range fields {
			if slices.ContainsFunc(customs, func(custom *CustomField) bool {
				return custom.Key == field.Handle && custom.Definition.ModuleID == module.ModuleID
			}) {
				failures = append(failures, fieldError{Field: fmt.Sprintf("/fields/%d/handle", index), Code: "DUPLICATE"})
			}
		}
		for _, old := range module.Definition.Fields {
			position := slices.IndexFunc(fields, func(field ComposeField) bool { return field.Handle == old.Handle })
			if position < 0 {
				if recordsHold(records, old.Handle) {
					failures = append(failures, fieldError{Field: "/fields", Code: "CONFLICT"}) // CMP 5.15
				}
				changed = append(changed, old.Handle)
				continue
			}
			updated := fields[position]
			if !reflect.DeepEqual(old, updated) {
				changed = append(changed, old.Handle)
			}
			if updated.Type != old.Type || updated.Multi != old.Multi || !reflect.DeepEqual(updated.Options, old.Options) {
				vc := &validationContext{ctx: request.Context(), server: server, module: module}
				for _, record := range records {
					value, ok := record.Values[old.Handle]
					if !ok || value == nil {
						continue
					}
					if old.Type == "FILE" || updated.Type == "FILE" {
						failures = append(failures, fieldError{Field: fmt.Sprintf("/fields/%d/type", position), Code: "INVALID_VALUE"})
						break
					}
					raw, _ := json.Marshal(value)
					check := updated
					check.Unique, check.Required = false, false
					if _, code := vc.checkField(check, raw); code != "" && code != "INACTIVE_VALUE" {
						failures = append(failures, fieldError{Field: fmt.Sprintf("/fields/%d/type", position), Code: "INVALID_VALUE"}) // CMP 5.17
						break
					}
				}
			}
		}
		for _, field := range fields {
			if !slices.ContainsFunc(module.Definition.Fields, func(old ComposeField) bool { return old.Handle == field.Handle }) {
				changed = append(changed, field.Handle) // CMP 5.11: adding a field leaves stored values alone.
			}
		}
		if len(failures) > 0 {
			writeValidationError(writer, failures...)
			return
		}
		// Rules naming a field that is gone would silently stop matching; they are refused instead.
		if ruleFailures := validatePermissions(definition.Permissions, fields, "/permissions"); len(ruleFailures) > 0 {
			writeValidationError(writer, fieldError{Field: "/fields", Code: "CONFLICT"})
			return
		}
		definition.Fields = fields
	}
	payload, _ := json.Marshal(definition)
	result, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_module SET definition=$2, version=version+1, updated_at=now()
		WHERE module_id=$1 AND version=$3`, module.ModuleID, payload, version)
	if err != nil {
		server.composeUnavailable(writer, "module_update_failed", err) // CMP 5.18: the prior definition stands.
		return
	}
	if affected, _ := result.RowsAffected(); affected == 0 {
		current, _ := server.compose.ModuleByID(request.Context(), module.ModuleID)
		writeVersionConflict(writer, current.Version)
		return
	}
	server.composeAudit(request, "compose_module", module.ModuleID, "module.updated", nil, map[string]any{"changed_fields": changed}) // CMP 5.19
	updated, _ := server.compose.ModuleByID(request.Context(), module.ModuleID)
	writeJSON(writer, http.StatusOK, server.moduleJSON(request.Context(), updated, selectLanguage(request)))
}

func recordsHold(records []*ComposeRecord, handle string) bool {
	for _, record := range records {
		if value, ok := record.Values[handle]; ok && value != nil {
			if list, ok := value.([]any); ok && len(list) == 0 {
				continue
			}
			return true
		}
	}
	return false
}

func (server *service) cmpModuleDelete(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, false)
	if !ok {
		return
	}
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	if version != module.Version {
		writeVersionConflict(writer, module.Version)
		return
	}
	records, _ := server.compose.Records(request.Context(), module.ModuleID)
	if len(records) > 0 {
		writeValidationError(writer, fieldError{Field: "", Code: "CONFLICT"})
		return
	}
	if _, err := server.compose.db.ExecContext(request.Context(), `DELETE FROM compose_module WHERE module_id = $1`, module.ModuleID); err != nil {
		server.composeUnavailable(writer, "module_delete_failed", err)
		return
	}
	server.composeAudit(request, "compose_module", module.ModuleID, "module.deleted", map[string]any{"handle": module.Handle}, nil)
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"})
}

func (server *service) cmpPermissionsRead(writer http.ResponseWriter, request *http.Request) {
	if _, module, ok := server.moduleFor(writer, request, false); ok {
		writeJSON(writer, http.StatusOK, map[string]any{"module_id": module.ModuleID, "version": module.Version, "rules": module.Definition.Permissions})
	}
}

// cmpPermissionsPatch merges the supplied rules. A role mapped to null loses its rule.
func (server *service) cmpPermissionsPatch(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, false)
	if !ok {
		return
	}
	var input struct {
		Rules map[string]*RoleRule `json:"rules"`
	}
	if decodeBody(request, 1<<20, &input) != nil || input.Rules == nil {
		writeValidationError(writer, fieldError{Field: "/rules", Code: "REQUIRED"})
		return
	}
	next := map[string]RoleRule{}
	for role, rule := range module.Definition.Permissions {
		next[role] = rule
	}
	incoming := map[string]RoleRule{}
	for role, rule := range input.Rules {
		if rule == nil {
			delete(next, role)
			continue
		}
		next[role] = *rule
		incoming[role] = *rule
	}
	fields, _ := server.compose.EffectiveFields(request.Context(), module)
	if failures := validatePermissions(incoming, fields, "/rules"); len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	definition := module.Definition
	definition.Permissions = next
	payload, _ := json.Marshal(definition)
	if _, err := server.compose.db.ExecContext(request.Context(), `UPDATE compose_module SET definition=$2, version=version+1, updated_at=now() WHERE module_id=$1`, module.ModuleID, payload); err != nil {
		server.composeUnavailable(writer, "permission_update_failed", err)
		return
	}
	roles := make([]string, 0, len(input.Rules))
	for role := range input.Rules {
		roles = append(roles, role)
	}
	sort.Strings(roles)
	for _, role := range roles {
		previous, had := module.Definition.Permissions[role]
		var before, after any
		if had {
			before = previous
		}
		if rule := input.Rules[role]; rule != nil {
			after = *rule
		}
		// CMP 9.10: one event per role, with the previous and the new rule.
		server.composeAudit(request, "compose_module", module.ModuleID, "module.permission_changed",
			map[string]any{"role": role, "rule": before}, map[string]any{"role": role, "rule": after})
	}
	updated, _ := server.compose.ModuleByID(request.Context(), module.ModuleID)
	writeJSON(writer, http.StatusOK, map[string]any{"module_id": updated.ModuleID, "version": updated.Version, "rules": updated.Definition.Permissions})
}

// ---------------------------------------------------------------------------
// Records, revisions and events (CMP Sections 7, 8, 13, 17).

func (server *service) recordBodyLimit() int64 {
	// Five attachments at the configured maximum, base64-encoded, plus the rest of the record.
	return server.config.AttachmentMaxBytes*7 + (1 << 20)
}

func (server *service) cmpRecordList(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	account := callerAccount(request)
	if !mayAtAll(module, account, actRead) {
		failureForbidden().write(writer)
		return
	}
	fields, err := server.compose.EffectiveFields(request.Context(), module)
	if err != nil {
		server.composeUnavailable(writer, "record_list_failed", err)
		return
	}
	query := request.URL.Query()
	filters, failing := parseRecordFilters(fields, query["filter"])
	if failing >= 0 {
		writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER",
			"message": "A filter could not be read.", "retryable": false, "failing_filter": failing}) // IB 7.8, 7.9
		return
	}
	keys, ok := parseRecordSort(fields, query.Get("sort"))
	if !ok {
		writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER",
			"message": "The sort names a field this list does not sort by.", "retryable": false, "parameter": "?sort"}) // CMP 10.9
		return
	}
	pageSize := 50 // CMP 10.6
	if raw := query.Get("page_size"); raw != "" {
		value, sizeErr := resolvePageSize(request, 50)
		if sizeErr != nil {
			writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR",
				"message": "page_size must be between 1 and 100.", "retryable": false, "parameter": "?page_size",
				"errors": []fieldError{{Field: "", Code: sizeErr.Code}}})
			return
		}
		pageSize = value
	}
	parts := []string{"cmp-records", module.ModuleID, account.ID, strings.Join(query["filter"], "\x01"), query.Get("sort")}
	fingerprint := queryFingerprint(parts...)
	cursor, err := server.tokens.decode(query.Get("page_token"), fingerprint)
	if err != nil {
		writeJSON(writer, http.StatusBadRequest, map[string]any{"error": "INVALID_PAGE_TOKEN", "message": "The page token is not recognised.", "retryable": false})
		return
	}
	records, err := server.compose.Records(request.Context(), module.ModuleID)
	if err != nil {
		server.composeUnavailable(writer, "record_list_failed", err)
		return
	}
	matched := []*ComposeRecord{}
	for _, record := range records {
		if !mayOn(module, account, actRead, record.Values, record.CreatedBy) {
			continue // CMP 9.5, 10.12
		}
		keep := true
		for _, filter := range filters {
			if !filter.matches(record.Values) {
				keep = false
				break
			}
		}
		if keep {
			matched = append(matched, record)
		}
	}
	sortRecords(matched, fields, keys)
	start := 0
	if cursor != nil {
		start = len(matched)
		for index, record := range matched {
			if record.RecordID == cursor.After {
				start = index + 1
				break
			}
		}
	}
	end := min(start+pageSize, len(matched))
	items := []map[string]any{}
	for _, record := range matched[start:end] {
		items = append(items, server.recordJSON(request.Context(), record, fields))
	}
	var next any
	if end < len(matched) {
		next = server.tokens.encode(&pageCursor{After: matched[end-1].RecordID, Fingerprint: fingerprint})
	}
	sortEcho := sortForResponse(keys)
	if len(keys) == 0 {
		sortEcho = []string{"record_id"}
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items, "next_page_token": next, "total_count": len(matched),
		"applied_filters": filters, "sort": sortEcho})
}

func (server *service) cmpRecordRead(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	record, err := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, request.PathValue("record_id"), false)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	if !mayOn(module, callerAccount(request), actRead, record.Values, record.CreatedBy) {
		failureForbidden().write(writer) // CMP 9.6
		return
	}
	fields, _ := server.compose.EffectiveFields(request.Context(), module)
	writeJSON(writer, http.StatusOK, server.recordJSON(request.Context(), record, fields))
}

type recordBody struct {
	Values map[string]json.RawMessage `json:"values"`
}

// stageRecordEvent writes the record event inside the record transaction (CMP 17.1-17.4, 2.22).
func stageRecordEvent(ctx context.Context, tx *sql.Tx, record *ComposeRecord, kind string, account *Account) error {
	actorType, actorID := "system", ""
	if account != nil {
		actorType, actorID = account.ActorType, account.ID
	}
	_, err := tx.ExecContext(ctx, `INSERT INTO domain_event (event_id, resource_type, resource_id, change_kind, actor_type, actor_id, occurred_at, namespace_id, module_id, record_version)
		VALUES ($1,'compose_record',$2,$3,$4,$5,$6,$7,$8,$9)`,
		randomToken("dev_"), record.RecordID, kind, actorType, actorID, time.Now().UTC(), record.NamespaceID, record.ModuleID, record.Version)
	return err
}

func writeRevision(ctx context.Context, tx *sql.Tx, record *ComposeRecord, kind, actorID string, changes map[string]any) error {
	payload, _ := json.Marshal(changes)
	_, err := tx.ExecContext(ctx, `INSERT INTO compose_revision (record_id, version, module_id, change_kind, actor_id, changed_at, changes)
		VALUES ($1,$2,$3,$4,$5,$6,$7)`, record.RecordID, record.Version, record.ModuleID, kind, actorID, time.Now().UTC(), payload)
	return err
}

// persistAttachments writes new attachment bytes and metadata inside the record transaction and
// replaces the pending markers in values with attachment identifiers. It returns the blobs written,
// so the caller can remove them if the transaction does not commit (CMP 13.11).
func (server *service) persistAttachments(ctx context.Context, tx *sql.Tx, record *ComposeRecord, vc *validationContext, values map[string]any, account *Account) ([]string, error) {
	written := []string{}
	for handle, inputs := range vc.fileInputs {
		list, _ := values[handle].([]any)
		for index, input := range inputs {
			if input.AttachmentID != "" {
				continue
			}
			attachmentID, blobID := randomToken("att_"), randomToken("blob_")
			if err := server.compose.writeBlob(blobID, input.decoded); err != nil {
				return written, err
			}
			written = append(written, blobID)
			if _, err := tx.ExecContext(ctx, `INSERT INTO compose_attachment (attachment_id, blob_id, record_id, module_id, field_handle, filename, media_type, size, uploaded_by, uploaded_at, sensitivity)
				VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,now(),$10)`, attachmentID, blobID, record.RecordID, record.ModuleID, handle,
				input.Filename, input.MediaType, len(input.decoded), account.ID, input.Sensitivity); err != nil {
				return written, err
			}
			for position, marker := range list {
				if marker == fmt.Sprintf("pending:%d", index) {
					list[position] = attachmentID
				}
			}
		}
		values[handle] = list
	}
	return written, nil
}

func (server *service) cmpRecordCreate(writer http.ResponseWriter, request *http.Request) {
	namespace, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	account := callerAccount(request)
	if !mayAtAll(module, account, actCreate) {
		failureForbidden().write(writer)
		return
	}
	var body recordBody
	if decodeBody(request, server.recordBodyLimit(), &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if body.Values == nil {
		body.Values = map[string]json.RawMessage{}
	}
	fields, err := server.compose.EffectiveFields(request.Context(), module)
	if err != nil {
		server.composeUnavailable(writer, "record_create_failed", err)
		return
	}
	server.compose.writeMu.Lock()
	defer server.compose.writeMu.Unlock()
	vc := &validationContext{ctx: request.Context(), server: server, module: module}
	values, failures := vc.validate(fields, body.Values, false)
	if len(failures) > 0 {
		writeValidationError(writer, failures...) // CMP 6.2-6.14
		return
	}
	if !mayOn(module, account, actCreate, values, account.ID) {
		failureForbidden().write(writer)
		return
	}
	now := time.Now().UTC()
	record := &ComposeRecord{RecordID: randomToken("rec_"), ModuleID: module.ModuleID, NamespaceID: namespace.NamespaceID,
		Values: values, Version: 1, CreatedAt: now, UpdatedAt: now, CreatedBy: account.ID, UpdatedBy: account.ID}
	var written []string
	err = func() error {
		tx, err := server.compose.db.BeginTx(request.Context(), nil)
		if err != nil {
			return err
		}
		defer tx.Rollback()
		if written, err = server.persistAttachments(request.Context(), tx, record, vc, values, account); err != nil {
			return err
		}
		payload, _ := json.Marshal(values)
		if _, err := tx.ExecContext(request.Context(), `INSERT INTO compose_record (record_id, module_id, namespace_id, field_values, version, created_at, updated_at, created_by, updated_by)
			VALUES ($1,$2,$3,$4,1,$5,$5,$6,$6)`, record.RecordID, record.ModuleID, record.NamespaceID, payload, now, account.ID); err != nil {
			return err
		}
		changes := map[string]any{}
		for handle, value := range values {
			changes[handle] = map[string]any{"before": nil, "after": value}
		}
		if err := writeRevision(request.Context(), tx, record, "CREATED", account.ID, changes); err != nil {
			return err
		}
		if err := stageRecordEvent(request.Context(), tx, record, "CREATED", account); err != nil {
			return err
		}
		return tx.Commit()
	}()
	if err != nil {
		for _, blob := range written {
			server.compose.removeBlob(blob)
		}
		server.composeUnavailable(writer, "record_create_failed", err)
		return
	}
	server.composeAudit(request, "compose_record", record.RecordID, "record.created", nil, map[string]any{"module_id": module.ModuleID, "changed_fields": sortedKeys(values)})
	writeJSON(writer, http.StatusCreated, server.recordJSON(request.Context(), record, fields))
}

func sortedKeys(values map[string]any) []string {
	keys := make([]string, 0, len(values))
	for key := range values {
		keys = append(keys, key)
	}
	sort.Strings(keys)
	return keys
}

func (server *service) cmpRecordPatch(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	account := callerAccount(request)
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	var body recordBody
	if decodeBody(request, server.recordBodyLimit(), &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	server.compose.writeMu.Lock()
	defer server.compose.writeMu.Unlock()
	current, err := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, request.PathValue("record_id"), false)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	if !mayOn(module, account, actUpdate, current.Values, current.CreatedBy) {
		failureForbidden().write(writer)
		return
	}
	if version != current.Version {
		writeVersionConflict(writer, current.Version) // CMP 8.8-8.10
		return
	}
	fields, _ := server.compose.EffectiveFields(request.Context(), module)
	vc := &validationContext{ctx: request.Context(), server: server, module: module, recordID: current.RecordID, existing: current.Values}
	values, failures := vc.validate(fields, body.Values, true)
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	// A deactivated field's stored value is kept (CMP 5.12).
	for _, field := range fields {
		if !field.Active {
			if value, ok := current.Values[field.Handle]; ok {
				values[field.Handle] = value
			}
		}
	}
	if !mayOn(module, account, actUpdate, values, current.CreatedBy) {
		failureForbidden().write(writer)
		return
	}
	record := *current
	record.Values, record.Version, record.UpdatedAt, record.UpdatedBy = values, current.Version+1, time.Now().UTC(), account.ID
	var written []string
	err = func() error {
		tx, err := server.compose.db.BeginTx(request.Context(), nil)
		if err != nil {
			return err
		}
		defer tx.Rollback()
		locked, err := server.compose.Record(request.Context(), tx, module.ModuleID, current.RecordID, true)
		if err != nil {
			return err
		}
		if locked.Version != version {
			return fmt.Errorf("%w: %d", errComposeStale, locked.Version)
		}
		if written, err = server.persistAttachments(request.Context(), tx, &record, vc, values, account); err != nil {
			return err
		}
		// Attachments no longer listed by a FILE field are detached from the record.
		for _, field := range fields {
			if field.Type != "FILE" {
				continue
			}
			if _, supplied := body.Values[field.Handle]; !supplied {
				continue
			}
			keep, _ := values[field.Handle].([]any)
			old, _ := current.Values[field.Handle].([]any)
			for _, id := range old {
				if !slices.Contains(keep, id) {
					if _, err := tx.ExecContext(request.Context(), `UPDATE compose_attachment SET detached = true WHERE attachment_id = $1`, fmt.Sprint(id)); err != nil {
						return err
					}
				}
			}
		}
		payload, _ := json.Marshal(values)
		if _, err := tx.ExecContext(request.Context(), `UPDATE compose_record SET field_values=$2, version=version+1, updated_at=$3, updated_by=$4 WHERE record_id=$1`,
			record.RecordID, payload, record.UpdatedAt, account.ID); err != nil {
			return err
		}
		changes := map[string]any{}
		for _, field := range fields {
			before, after := current.Values[field.Handle], values[field.Handle]
			if !reflect.DeepEqual(composeNormalise(before), composeNormalise(after)) {
				changes[field.Handle] = map[string]any{"before": before, "after": after}
			}
		}
		if err := writeRevision(request.Context(), tx, &record, "UPDATED", account.ID, changes); err != nil {
			return err
		}
		if err := stageRecordEvent(request.Context(), tx, &record, "UPDATED", account); err != nil {
			return err
		}
		return tx.Commit()
	}()
	if err != nil {
		for _, blob := range written {
			server.compose.removeBlob(blob)
		}
		if errors.Is(err, errComposeStale) {
			latest, _ := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, current.RecordID, false)
			writeVersionConflict(writer, latest.Version)
			return
		}
		server.composeUnavailable(writer, "record_update_failed", err)
		return
	}
	server.composeAudit(request, "compose_record", record.RecordID, "record.updated", nil, map[string]any{"module_id": module.ModuleID, "changed_fields": sortedKeysOf(body.Values)})
	writeJSON(writer, http.StatusOK, server.recordJSON(request.Context(), &record, fields))
}

func sortedKeysOf(values map[string]json.RawMessage) []string {
	keys := make([]string, 0, len(values))
	for key := range values {
		keys = append(keys, key)
	}
	sort.Strings(keys)
	return keys
}

func composeNormalise(value any) any {
	payload, _ := json.Marshal(value)
	var out any
	_ = json.Unmarshal(payload, &out)
	return out
}

func (server *service) cmpRecordDelete(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	account := callerAccount(request)
	version, ok := requireIfMatch(writer, request)
	if !ok {
		return
	}
	current, err := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, request.PathValue("record_id"), false)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	if !mayOn(module, account, actDelete, current.Values, current.CreatedBy) {
		failureForbidden().write(writer)
		return
	}
	if version != current.Version {
		writeVersionConflict(writer, current.Version)
		return
	}
	record := *current
	record.Version = current.Version + 1
	err = func() error {
		tx, err := server.compose.db.BeginTx(request.Context(), nil)
		if err != nil {
			return err
		}
		defer tx.Rollback()
		result, err := tx.ExecContext(request.Context(), `DELETE FROM compose_record WHERE record_id = $1 AND version = $2`, current.RecordID, version)
		if err != nil {
			return err
		}
		if affected, _ := result.RowsAffected(); affected == 0 {
			return errComposeStale
		}
		if _, err := tx.ExecContext(request.Context(), `UPDATE compose_attachment SET detached = true WHERE record_id = $1`, current.RecordID); err != nil {
			return err
		}
		if err := writeRevision(request.Context(), tx, &record, "DELETED", account.ID, map[string]any{}); err != nil {
			return err
		}
		if err := stageRecordEvent(request.Context(), tx, &record, "DELETED", account); err != nil {
			return err
		}
		return tx.Commit()
	}()
	if errors.Is(err, errComposeStale) {
		latest, lerr := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, current.RecordID, false)
		if lerr != nil {
			server.notFound(writer, "The record was not found.")
			return
		}
		writeVersionConflict(writer, latest.Version)
		return
	}
	if err != nil {
		server.composeUnavailable(writer, "record_delete_failed", err)
		return
	}
	server.composeAudit(request, "compose_record", current.RecordID, "record.deleted", map[string]any{"module_id": module.ModuleID}, nil)
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"})
}

func (server *service) cmpRevisionList(writer http.ResponseWriter, request *http.Request) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return
	}
	record, err := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, request.PathValue("record_id"), false)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	if !mayOn(module, callerAccount(request), actRead, record.Values, record.CreatedBy) {
		failureForbidden().write(writer)
		return
	}
	rows, err := server.compose.db.QueryContext(request.Context(), `SELECT version, change_kind, actor_id, changed_at, changes FROM compose_revision
		WHERE record_id = $1 ORDER BY version DESC`, record.RecordID)
	if err != nil {
		server.composeUnavailable(writer, "revision_list_failed", err)
		return
	}
	defer rows.Close()
	items := []map[string]any{}
	for rows.Next() {
		var version int
		var kind, actor string
		var at time.Time
		var changes []byte
		if rows.Scan(&version, &kind, &actor, &at, &changes) != nil {
			continue
		}
		var decoded any
		_ = json.Unmarshal(changes, &decoded)
		items = append(items, map[string]any{"version": version, "change_kind": kind, "changed_by": actor, "changed_at": rfc(at), "changes": decoded})
	}
	writeJSON(writer, http.StatusOK, map[string]any{"record_id": record.RecordID, "items": items}) // CMP 8.4
}

// ---------------------------------------------------------------------------
// Attachments (CMP 13.12-13.17).

func (server *service) cmpAttachmentRead(writer http.ResponseWriter, request *http.Request) {
	var blobID, recordID, moduleID, filename, media string
	var detached bool
	err := server.compose.db.QueryRowContext(request.Context(), `SELECT blob_id, record_id, module_id, filename, media_type, detached
		FROM compose_attachment WHERE attachment_id = $1`, request.PathValue("attachment_id")).Scan(&blobID, &recordID, &moduleID, &filename, &media, &detached)
	if err != nil || detached {
		server.notFound(writer, "The attachment was not found.") // CMP 13.16
		return
	}
	module, err := server.compose.ModuleByID(request.Context(), moduleID)
	if err != nil {
		server.notFound(writer, "The attachment was not found.")
		return
	}
	namespace, err := server.compose.Namespace(request.Context(), server.compose.db, module.NamespaceID)
	if err != nil || !namespace.Enabled {
		server.notFound(writer, "The attachment was not found.")
		return
	}
	record, err := server.compose.Record(request.Context(), server.compose.db, moduleID, recordID, false)
	if err != nil {
		server.notFound(writer, "The attachment was not found.")
		return
	}
	// CMP 13.13-13.15: the parent record's permission, decided now, from the caller's current roles.
	if !mayOn(module, callerAccount(request), actRead, record.Values, record.CreatedBy) {
		failureForbidden().write(writer)
		return
	}
	body, err := server.compose.readBlob(blobID)
	if err != nil {
		server.composeUnavailable(writer, "attachment_read_failed", err)
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"attachment_id":       request.PathValue("attachment_id"),
		"content_type":        media,
		"content_disposition": mime.FormatMediaType("attachment", map[string]string{"filename": filename}),
		"body":                base64.StdEncoding.EncodeToString(body),
		"body_encoding":       "base64",
	})
}

// ---------------------------------------------------------------------------
// Comments (CMP Section 14).

func (server *service) commentTarget(writer http.ResponseWriter, request *http.Request) (*ComposeModule, *ComposeRecord, bool) {
	_, module, ok := server.moduleFor(writer, request, true)
	if !ok {
		return nil, nil, false
	}
	record, err := server.compose.Record(request.Context(), server.compose.db, module.ModuleID, request.PathValue("record_id"), false)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return nil, nil, false
	}
	if !mayOn(module, callerAccount(request), actRead, record.Values, record.CreatedBy) {
		failureForbidden().write(writer) // CMP 14.8
		return nil, nil, false
	}
	return module, record, true
}

func (server *service) cmpCommentList(writer http.ResponseWriter, request *http.Request) {
	_, record, ok := server.commentTarget(writer, request)
	if !ok {
		return
	}
	rows, err := server.compose.db.QueryContext(request.Context(), `SELECT comment_id, author_id, body, visibility, created_at FROM compose_comment
		WHERE record_id = $1 ORDER BY created_at, seq`, record.RecordID)
	if err != nil {
		server.composeUnavailable(writer, "comment_list_failed", err)
		return
	}
	defer rows.Close()
	items := []map[string]any{}
	for rows.Next() {
		var id, author, body, visibility string
		var at time.Time
		if rows.Scan(&id, &author, &body, &visibility, &at) != nil {
			continue
		}
		items = append(items, map[string]any{"comment_id": id, "record_id": record.RecordID, "author_id": author, "body": body, "visibility": visibility, "created_at": rfc(at)})
	}
	writeJSON(writer, http.StatusOK, map[string]any{"record_id": record.RecordID, "items": items})
}

func (server *service) cmpCommentCreate(writer http.ResponseWriter, request *http.Request) {
	_, record, ok := server.commentTarget(writer, request)
	if !ok {
		return
	}
	var input struct {
		Body       *string `json:"body"`
		Visibility *string `json:"visibility"`
	}
	if decodeBody(request, 1<<20, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	failures := []fieldError{}
	if input.Body == nil || *input.Body == "" {
		failures = append(failures, fieldError{Field: "/body", Code: "REQUIRED"})
	} else if length := len([]rune(*input.Body)); length > 2000 {
		failures = append(failures, fieldError{Field: "/body", Code: "TOO_LONG"}) // CMP 14.4
	}
	if input.Visibility == nil {
		failures = append(failures, fieldError{Field: "/visibility", Code: "REQUIRED"})
	} else if !slices.Contains(commentVisibilities, *input.Visibility) {
		failures = append(failures, fieldError{Field: "/visibility", Code: "INVALID_VALUE"})
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	account := callerAccount(request)
	id, now := randomToken("cmt_"), time.Now().UTC()
	if _, err := server.compose.db.ExecContext(request.Context(), `INSERT INTO compose_comment (comment_id, record_id, author_id, body, visibility, created_at)
		VALUES ($1,$2,$3,$4,$5,$6)`, id, record.RecordID, account.ID, *input.Body, *input.Visibility, now); err != nil {
		server.composeUnavailable(writer, "comment_create_failed", err)
		return
	}
	// CMP 14.9: actor, record, visibility and instant. The body is a record value (CMP 2.15) and is
	// kept out of the audit event.
	server.composeAudit(request, "compose_comment", id, "comment.created", nil, map[string]any{"record_id": record.RecordID, "visibility": *input.Visibility})
	writeJSON(writer, http.StatusCreated, map[string]any{"comment_id": id, "record_id": record.RecordID, "author_id": account.ID,
		"body": *input.Body, "visibility": *input.Visibility, "created_at": rfc(now)})
}
