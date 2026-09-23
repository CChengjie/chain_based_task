package app

// The HTTP surface of the data-access layer, the operations of Section 7, the event window, and the
// integration-client registry.

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"slices"
	"strconv"
	"strings"
	"time"
)

func readLimitedBody(request *http.Request, limit int64) ([]byte, error) {
	return io.ReadAll(io.LimitReader(request.Body, limit))
}

func modelResponse(model *Model) map[string]any {
	fields := make([]map[string]any, 0, len(model.Fields))
	for _, field := range model.Fields {
		// Provision 4.4: the four declared facts, plus whether the field is still active.
		fields = append(fields, map[string]any{
			"name": field.Name, "type": string(field.Type),
			"required": field.Required, "unique": field.Unique, "active": field.Active,
		})
	}
	return map[string]any{"name": model.Name, "fields": fields, "managed": model.Managed}
}

func (server *service) modelList(writer http.ResponseWriter, request *http.Request) {
	names := server.dal.ModelNames()
	items := make([]map[string]any, 0, len(names))
	for _, name := range names {
		if model, ok := server.dal.Model(name); ok {
			items = append(items, modelResponse(model))
		}
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"items": items, "next_page_token": nil, "total_count": len(items),
		"applied_filters": []any{}, "sort": []string{"name"},
	})
}

func (server *service) modelRead(writer http.ResponseWriter, request *http.Request) {
	model, ok := server.dal.Model(request.PathValue("model"))
	if !ok {
		server.notFound(writer, "The data model is not declared.")
		return
	}
	writeJSON(writer, http.StatusOK, modelResponse(model))
}

// modelDeclare declares a data model (provisions 4.3 to 4.5).
func (server *service) modelDeclare(writer http.ResponseWriter, request *http.Request) {
	var body struct {
		Name   string `json:"name"`
		Fields []struct {
			Name     string `json:"name"`
			Type     string `json:"type"`
			Required bool   `json:"required"`
			Unique   bool   `json:"unique"`
		} `json:"fields"`
	}
	if decodeJSON(request, &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	failures := []fieldError{}
	if !safeIdentifier.MatchString(body.Name) {
		failures = append(failures, fieldError{Field: "/name", Code: "INVALID_FORMAT"})
	}
	if len(body.Fields) == 0 {
		failures = append(failures, fieldError{Field: "/fields", Code: "REQUIRED"})
	}
	model := Model{Name: body.Name}
	for index, field := range body.Fields {
		pointer := fmt.Sprintf("/fields/%d", index)
		if !safeIdentifier.MatchString(field.Name) {
			failures = append(failures, fieldError{Field: pointer + "/name", Code: "INVALID_FORMAT"})
		}
		if !knownFieldType(FieldType(field.Type)) {
			// Provision 4.5 fixes the eight supported types, so a ninth is an invalid value.
			failures = append(failures, fieldError{Field: pointer + "/type", Code: "INVALID_VALUE"})
		}
		model.Fields = append(model.Fields, ModelField{
			Name: field.Name, Type: FieldType(field.Type), Required: field.Required, Unique: field.Unique,
		})
	}
	if len(failures) > 0 {
		writeValidationError(writer, failures...)
		return
	}
	if _, exists := server.dal.Model(body.Name); exists {
		writeValidationError(writer, fieldError{Field: "/name", Code: "DUPLICATE"})
		return
	}
	if err := server.dal.DeclareModel(request.Context(), model); err != nil {
		server.logger.Event("warn", "dal", "declare_failed", map[string]any{"error_type": errorType(err)})
		writeUnavailable(writer)
		return
	}
	stored, _ := server.dal.Model(body.Name)
	writeJSON(writer, http.StatusCreated, modelResponse(stored))
}

// modelAlter carries provision 4.9.
func (server *service) modelAlter(writer http.ResponseWriter, request *http.Request) {
	name := request.PathValue("model")
	var alteration ModelAlteration
	if decodeJSON(request, &alteration) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	altered, err := server.dal.AlterModel(request.Context(), name, alteration)
	switch {
	case errors.Is(err, errNoModel):
		server.notFound(writer, "The data model is not declared.")
		return
	case errors.Is(err, errManagedModel):
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_VALUE"})
		return
	case errors.Is(err, errNotWidening):
		// Provision 4.9 admits widening a field's type and says nothing about narrowing one, so a
		// narrowing is refused. See decision log D-06.
		writeValidationError(writer, fieldError{Field: "/widen_field/type", Code: "INVALID_VALUE"})
		return
	case err != nil:
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_VALUE"})
		return
	}
	writeJSON(writer, http.StatusOK, modelResponse(altered))
}

func recordResponse(record *Record) map[string]any {
	return map[string]any{
		"id":         record.ID,
		"values":     record.Values,
		"version":    record.Version,
		"created_at": record.CreatedAt.UTC().Format(time.RFC3339),
		"updated_at": record.UpdatedAt.UTC().Format(time.RFC3339),
	}
}

func (server *service) recordCreate(writer http.ResponseWriter, request *http.Request) {
	modelName := request.PathValue("model")
	model, ok := server.dal.Model(modelName)
	if !ok {
		server.notFound(writer, "The data model is not declared.")
		return
	}
	var supplied map[string]any
	if decodeJSON(request, &supplied) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	values, failures := validateRecord(model, supplied, "")
	if len(failures) > 0 {
		// Provisions 4.7, 4.8 and 8.9 to 8.12.
		writeValidationError(writer, failures...)
		return
	}
	record, err := server.dal.Create(request.Context(), modelName, values, server.actorFor(request))
	switch {
	case errors.Is(err, errDuplicateValue):
		writeValidationError(writer, fieldError{Field: "", Code: "DUPLICATE"})
		return
	case errors.Is(err, errManagedModel):
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_VALUE"})
		return
	case err != nil:
		server.logger.Event("warn", "dal", "create_failed", map[string]any{"error_type": errorType(err)})
		writeUnavailable(writer)
		return
	}
	writeJSON(writer, http.StatusCreated, recordResponse(record))
}

func (server *service) recordRead(writer http.ResponseWriter, request *http.Request) {
	record, err := server.dal.Get(request.Context(), request.PathValue("model"), request.PathValue("id"))
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, recordResponse(record))
}

// expectedVersion applies provisions 6.2, 6.3 and 6.4. The value is a quoted decimal.
//
// A present but malformed If-Match value is covered by neither provision 6.3 (which addresses a
// missing value) nor provision 6.4 (which addresses a value that is not current). It is treated as
// not current, which is what the accepted system already does. See decision log D-12.
func expectedVersion(request *http.Request) (int, bool) {
	raw := request.Header.Get("If-Match")
	if raw == "" {
		return 0, false
	}
	trimmed := strings.Trim(raw, `"`)
	value, err := strconv.Atoi(trimmed)
	if err != nil || raw != fmt.Sprintf(`"%d"`, value) || value < 1 {
		return -1, true
	}
	return value, true
}

func (server *service) recordUpdate(writer http.ResponseWriter, request *http.Request) {
	modelName, id := request.PathValue("model"), request.PathValue("id")
	model, ok := server.dal.Model(modelName)
	if !ok {
		server.notFound(writer, "The data model is not declared.")
		return
	}
	version, present := expectedVersion(request)
	if !present {
		writeJSON(writer, http.StatusPreconditionRequired, map[string]any{
			"error": "EXPECTED_VERSION_REQUIRED", "message": "If-Match is required.", "retryable": false})
		return
	}
	var supplied map[string]any
	if decodeJSON(request, &supplied) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}

	current, err := server.dal.Get(request.Context(), modelName, id)
	if err != nil {
		server.notFound(writer, "The record was not found.")
		return
	}
	// The expected version is checked before the supplied values are validated, so a caller holding
	// a stale version is told that (provision 6.4) rather than being told about a field.
	//
	// Nothing in the work order settles the order: provision 6.4 requires 409 for a version that is
	// not current and provision 4.8 requires 422 for a value that is not valid for its type, and a
	// request can breach both. Checking the version first is a choice. See decision log D-27.
	if version != 0 && version != current.Version {
		writeJSON(writer, http.StatusConflict, map[string]any{
			"error": "VERSION_CONFLICT", "message": "The record has changed.",
			"retryable": false, "current_version": current.Version})
		return
	}

	// A PATCH carries the members the caller is changing, so a required field the caller left alone
	// is taken from the stored record and the merged record is what gets validated. Validating the
	// fragment alone would make every required field mandatory on every change.
	merged := map[string]any{}
	for name, value := range current.Values {
		merged[name] = value
	}
	for name, value := range supplied {
		merged[name] = value
	}
	values, failures := validateRecord(model, merged, "")
	if len(failures) > 0 {
		// The pointers are rooted at the request body (provision 8.10), so an entry for a field the
		// caller did not supply would name something that is not there. Only supplied members and
		// members whose absence is itself the failure are reported.
		reported := failures[:0]
		for _, failure := range failures {
			name := strings.TrimPrefix(failure.Field, "/")
			if _, sent := supplied[name]; sent || failure.Code == "REQUIRED" {
				reported = append(reported, failure)
			}
		}
		if len(reported) > 0 {
			writeValidationError(writer, reported...)
			return
		}
	}
	record, err := server.dal.Update(request.Context(), modelName, id, values, version, server.actorFor(request))
	switch {
	case errors.Is(err, errNoRecord):
		server.notFound(writer, "The record was not found.")
		return
	case errors.Is(err, errVersionStale):
		current, _ := server.dal.Get(request.Context(), modelName, id)
		currentVersion := 0
		if current != nil {
			currentVersion = current.Version
		}
		// Provisions 6.4 and 6.5: the conflict carries current_version and nothing was changed.
		writeJSON(writer, http.StatusConflict, map[string]any{
			"error": "VERSION_CONFLICT", "message": "The record has changed.",
			"retryable": false, "current_version": currentVersion})
		return
	case errors.Is(err, errDuplicateValue):
		writeValidationError(writer, fieldError{Field: "", Code: "DUPLICATE"})
		return
	case err != nil:
		writeUnavailable(writer)
		return
	}
	writeJSON(writer, http.StatusOK, recordResponse(record))
}

func (server *service) recordDelete(writer http.ResponseWriter, request *http.Request) {
	modelName, id := request.PathValue("model"), request.PathValue("id")
	version, present := expectedVersion(request)
	if !present {
		writeJSON(writer, http.StatusPreconditionRequired, map[string]any{
			"error": "EXPECTED_VERSION_REQUIRED", "message": "If-Match is required.", "retryable": false})
		return
	}
	err := server.dal.Delete(request.Context(), modelName, id, version, server.actorFor(request))
	switch {
	case errors.Is(err, errNoModel), errors.Is(err, errNoRecord):
		server.notFound(writer, "The record was not found.")
		return
	case errors.Is(err, errVersionStale):
		current, _ := server.dal.Get(request.Context(), modelName, id)
		currentVersion := 0
		if current != nil {
			currentVersion = current.Version
		}
		writeJSON(writer, http.StatusConflict, map[string]any{
			"error": "VERSION_CONFLICT", "message": "The record has changed.",
			"retryable": false, "current_version": currentVersion})
		return
	case err != nil:
		writeUnavailable(writer)
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{"status": "deleted"})
}

// recordList is the deterministic list of Section 6 over one data model (provision 4.11).
func (server *service) recordList(writer http.ResponseWriter, request *http.Request) {
	modelName := request.PathValue("model")
	model, ok := server.dal.Model(modelName)
	if !ok {
		server.notFound(writer, "The data model is not declared.")
		return
	}
	query := request.URL.Query()

	filters, err := ParseFilters(model, query["filter"])
	if err != nil {
		// Provision 6.16, kept distinguishable from provision 6.18 by being a 422 rather than a 200.
		writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{
			"error": "INVALID_FILTER", "message": "The supplied filter could not be read.", "retryable": false})
		return
	}
	sortKeys, err := ParseSort(model, query.Get("sort"))
	if err != nil {
		// Provision 6.20 fixes the sort syntax but not what an unusable sort returns. See D-10.
		writeValidationError(writer, fieldError{Field: "/sort", Code: "INVALID_VALUE"})
		return
	}
	pageSize, sizeError := resolvePageSize(request, server.config.ExportPageSizeDefault)
	if sizeError != nil {
		writeValidationError(writer, *sizeError)
		return
	}

	listQuery := ListQuery{Model: modelName, Filters: filters, Sort: sortKeys, PageSize: pageSize}
	fingerprint := fingerprintOf(listQuery, "records")
	cursor, err := server.tokens.decode(query.Get("page_token"), fingerprint)
	if err != nil {
		// Provision 6.15.
		writeJSON(writer, http.StatusBadRequest, map[string]any{
			"error": "INVALID_PAGE_TOKEN", "message": "The page token is not recognised.", "retryable": false})
		return
	}
	listQuery.Cursor = cursor

	result, err := server.dal.List(request.Context(), listQuery)
	if err != nil {
		if errors.Is(err, errInvalidFilter) {
			writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{
				"error": "INVALID_FILTER", "message": "The supplied filter could not be applied.", "retryable": false})
			return
		}
		server.logger.Event("warn", "dal", "list_failed", map[string]any{"error_type": errorType(err)})
		writeUnavailable(writer)
		return
	}

	items := make([]map[string]any, 0, len(result.Items))
	for _, record := range result.Items {
		items = append(items, recordResponse(record))
	}
	var next any
	if result.Next != nil {
		result.Next.Fingerprint = fingerprint
		next = server.tokens.encode(result.Next)
	}
	// Provisions 6.7, 6.18 and 6.19.
	writeJSON(writer, http.StatusOK, map[string]any{
		"items":           items,
		"next_page_token": next,
		"total_count":     result.TotalCount,
		"applied_filters": filtersForResponse(filters),
		"sort":            sortForResponse(sortKeys),
	})
}

func (server *service) actorFor(request *http.Request) EventActor {
	principal := principalFrom(request)
	if principal == nil {
		return systemActor
	}
	if principal.Account != nil {
		return EventActor{Type: principal.Account.ActorType, ID: principal.Account.ID}
	}
	if principal.Client != nil {
		return EventActor{Type: "integration_client", ID: principal.Client.ClientID}
	}
	return systemActor
}

// ---------------------------------------------------------------------------
// Operations: provisions 7.3, 7.4 and 7.9.

func (server *service) operationRead(writer http.ResponseWriter, request *http.Request) {
	operation, err := server.operations.Get(request.Context(), request.PathValue("operation_id"))
	if err != nil {
		server.notFound(writer, "The operation was not found.")
		return
	}
	principal := principalFrom(request)
	actorID := ""
	if principal != nil && principal.Account != nil {
		actorID = principal.Account.ID
	}
	if operation.StartedBy != actorID {
		// Provision 7.9: the outcome in provision 2.18, rather than a 404 that would also be
		// defensible. See decision log D-14.
		failureForbidden().write(writer)
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"operation_id": operation.OperationID,
		"kind":         operation.Kind,
		"status":       operation.Status,
		"progress":     operation.Progress,
		"result":       operation.Result,
		"error":        operation.Error,
		"created_at":   operation.CreatedAt.UTC().Format(time.RFC3339),
		"updated_at":   operation.UpdatedAt.UTC().Format(time.RFC3339),
	})
}

// ---------------------------------------------------------------------------
// The event window. Nothing in this delivery consumes an event, so this operation exists only so
// that Section 10 can be observed from outside. See REPORT.md finding F-08.

func (server *service) eventList(writer http.ResponseWriter, request *http.Request) {
	limit := 100
	if raw := request.URL.Query().Get("page_size"); raw != "" {
		if value, err := strconv.Atoi(raw); err == nil && value >= 1 && value <= 100 {
			limit = value
		}
	}
	events, err := server.events.Published(request.Context(), limit)
	if err != nil {
		writeUnavailable(writer)
		return
	}
	items := make([]map[string]any, 0, len(events))
	for _, event := range events {
		// Provision 10.3 fixes the six facts; provision 10.8 holds because no record value is here.
		item := map[string]any{
			"event_id":      event.EventID,
			"resource_type": event.ResourceType,
			"resource_id":   event.ResourceID,
			"change_kind":   event.ChangeKind,
			"actor_type":    event.ActorType,
			"occurred_at":   event.OccurredAt.UTC().Format(time.RFC3339),
			"deliveries":    event.Deliveries,
		}
		if event.ActorID != "" {
			item["actor_id"] = event.ActorID
		}
		if event.ResourceType == "compose_record" {
			// Work order CMP 17.1 and 17.4, added as optional members (CMP 18.12).
			item["namespace_id"], item["module_id"], item["record_version"] = event.NamespaceID, event.ModuleID, event.RecordVersion
		}
		items = append(items, item)
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"items": items, "next_page_token": nil, "total_count": len(items),
		"applied_filters": []any{}, "sort": []string{"-occurred_at"},
		"consumer": server.consumer.Report(),
	})
}

// eventRedeliver shows provisions 10.6 and 10.7: the logical identifier is reused and the
// delivery's own consumer recognises the repeat.
func (server *service) eventRedeliver(writer http.ResponseWriter, request *http.Request) {
	event, err := server.events.Redeliver(request.Context(), request.PathValue("event_id"))
	if err != nil {
		server.notFound(writer, "The event was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"event_id":   event.EventID,
		"deliveries": event.Deliveries,
		"consumer":   server.consumer.Report(),
	})
}

// ---------------------------------------------------------------------------
// The integration-client registry: provisions 12.9 and 12.10.

func clientResponse(client *IntegrationClient) map[string]any {
	// Provision 2.13: no secret is held on an integration client here, so none can be returned.
	return map[string]any{
		"client_id":      client.ClientID,
		"display_name":   client.DisplayName,
		"granted_scopes": client.GrantedScopes,
		"active":         client.Active,
		"created_at":     client.CreatedAt.UTC().Format(time.RFC3339),
		"updated_at":     client.UpdatedAt.UTC().Format(time.RFC3339),
	}
}

func (server *service) clientList(writer http.ResponseWriter, request *http.Request) {
	clients, err := server.clients.List(request.Context())
	if err != nil {
		writeUnavailable(writer)
		return
	}
	items := make([]map[string]any, 0, len(clients))
	for _, client := range clients {
		items = append(items, clientResponse(client))
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"items": items, "next_page_token": nil, "total_count": len(items),
		"applied_filters": []any{}, "sort": []string{"client_id"},
	})
}

func (server *service) clientUpdate(writer http.ResponseWriter, request *http.Request) {
	clientID := request.PathValue("client_id")
	var body struct {
		Active        *bool     `json:"active"`
		GrantedScopes *[]string `json:"granted_scopes"`
	}
	if decodeJSON(request, &body) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	var client *IntegrationClient
	var err error
	if body.GrantedScopes != nil {
		for index, scope := range *body.GrantedScopes {
			if !slices.Contains(supportedScopes, scope) {
				// Provision 12.3 fixes the supported scopes.
				writeValidationError(writer, fieldError{
					Field: fmt.Sprintf("/granted_scopes/%d", index), Code: "INVALID_VALUE"})
				return
			}
		}
		client, err = server.clients.SetScopes(request.Context(), clientID, *body.GrantedScopes)
	}
	if err == nil && body.Active != nil {
		client, err = server.clients.SetActive(request.Context(), clientID, *body.Active)
	}
	if err != nil {
		writeUnavailable(writer)
		return
	}
	if client == nil {
		server.notFound(writer, "The integration client was not found.")
		return
	}
	actor := server.actorFor(request)
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		state.Audit = append(state.Audit, AuditEvent{
			EventID: randomToken("evt_"), EntityType: "integration_client", EntityID: clientID,
			EventType: "integration_client.updated", ActorType: actor.Type, ActorID: actor.ID,
			OccurredAt: nowUTC(), SourceChannel: "API",
			BeforeValues: map[string]any{}, AfterValues: map[string]any{"active": client.Active,
				"granted_scopes": client.GrantedScopes},
			CorrelationID: requestIDFrom(request),
		})
		return nil
	})
	writeJSON(writer, http.StatusOK, clientResponse(client))
}

func (server *service) setClientActive(writer http.ResponseWriter, request *http.Request, active bool) {
	clientID := request.PathValue("client_id")
	client, err := server.clients.SetActive(request.Context(), clientID, active)
	if err != nil {
		writeUnavailable(writer)
		return
	}
	if client == nil {
		server.notFound(writer, "The integration client was not found.")
		return
	}
	actor := server.actorFor(request)
	eventType := "integration_client.revoked"
	if active {
		eventType = "integration_client.reinstated"
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		state.Audit = append(state.Audit, AuditEvent{
			EventID: randomToken("evt_"), EntityType: "integration_client", EntityID: clientID,
			EventType: eventType, ActorType: actor.Type, ActorID: actor.ID,
			OccurredAt: nowUTC(), SourceChannel: "API", BeforeValues: map[string]any{},
			AfterValues: map[string]any{"active": active}, CorrelationID: requestIDFrom(request),
		})
		return nil
	})
	writeJSON(writer, http.StatusOK, clientResponse(client))
}

func (server *service) clientRevoke(writer http.ResponseWriter, request *http.Request) {
	server.setClientActive(writer, request, false)
}

func (server *service) clientReinstate(writer http.ResponseWriter, request *http.Request) {
	server.setClientActive(writer, request, true)
}

func jsonNumber(value any) (float64, bool) {
	switch typed := value.(type) {
	case float64:
		return typed, true
	case json.Number:
		number, err := typed.Float64()
		return number, err == nil
	}
	return 0, false
}
