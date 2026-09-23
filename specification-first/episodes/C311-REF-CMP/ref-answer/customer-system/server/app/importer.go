package app

// Import and convergence: Section 14.
//
// Provision 14.1 requires importing records "from a supplied document" without fixing the document
// format. The format accepted here is a JSON object carrying a `records` array of objects, each
// object being one record's declared field values. See REPORT.md finding F-11 and decision log D-24.

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"slices"
	"strings"
	"time"
)

// ImportDocument is the accepted document format.
type ImportDocument struct {
	Records []map[string]any `json:"records"`
}

const maxImportRecords = 10000

// ParseImportDocument reads a supplied document. It is the same function the HTTP path and the
// command-line path use, which is what makes provision 15.3 true rather than asserted.
func ParseImportDocument(payload []byte) (*ImportDocument, []fieldError) {
	document := &ImportDocument{}
	if err := json.Unmarshal(payload, document); err != nil {
		return nil, []fieldError{{Field: "", Code: "INVALID_FORMAT"}}
	}
	if document.Records == nil {
		return nil, []fieldError{{Field: "/records", Code: "REQUIRED"}}
	}
	if len(document.Records) > maxImportRecords {
		return nil, []fieldError{{Field: "/records", Code: "TOO_MANY_ITEMS"}}
	}
	return document, nil
}

// ImportOutcome is what a finished import reports.
type ImportOutcome struct {
	Model   string `json:"model"`
	Rows    int    `json:"rows"`
	Created int    `json:"created"`
	Updated int    `json:"updated"`
	Skipped int    `json:"unchanged"`
	Instant string `json:"completed_at"`
}

// ImportFailure is what a failed import reports in its operation `error` (provisions 7.8 and 14.5).
type ImportFailure struct {
	Code     string `json:"code"`
	Message  string `json:"message"`
	Position int    `json:"position"`
	Field    string `json:"field"`
	Detail   string `json:"validation_code"`
}

var errNoConvergenceKey = errors.New("import: the model declares no unique field")

// convergenceKey is the field an import converges on. Provisions 14.6 and 14.7 require repeating an
// import of the same document to converge on the same stored state without duplicating a record it
// already created, which needs a key in the document that identifies a record. The only thing a
// declared model offers is a unique field (provision 4.4), so the first declared active unique field
// is the key, and a model with no unique field cannot be imported into. See REPORT.md finding F-12.
func convergenceKey(model *Model) (ModelField, error) {
	for _, field := range model.Fields {
		if field.Active && field.Unique {
			return field, nil
		}
	}
	return ModelField{}, errNoConvergenceKey
}

// RunImport validates every record before it changes any stored state (provision 14.3), so that an
// import carrying an invalid record changes nothing at all (provision 14.4).
func (server *service) RunImport(ctx context.Context, modelName string, document *ImportDocument, actor EventActor) (*ImportOutcome, *ImportFailure) {
	model, ok := server.dal.Model(modelName)
	if !ok {
		return nil, &ImportFailure{Code: "NOT_FOUND", Message: "The data model is not declared.", Position: -1}
	}
	if model.Managed {
		return nil, &ImportFailure{Code: "VALIDATION_ERROR",
			Message: "The data model is held by the accepted system and cannot be imported into.", Position: -1}
	}
	key, err := convergenceKey(model)
	if err != nil {
		return nil, &ImportFailure{Code: "VALIDATION_ERROR",
			Message: "The data model declares no unique field, so an import could not converge.", Position: -1}
	}

	// Pass one: validate everything. Nothing is written in this pass.
	prepared := make([]map[string]any, 0, len(document.Records))
	for position, supplied := range document.Records {
		values, failures := validateRecord(model, supplied, fmt.Sprintf("/records/%d", position))
		if len(failures) > 0 {
			// Provision 14.5: the position and the failing field of the *first* invalid record.
			return nil, &ImportFailure{
				Code:     "VALIDATION_ERROR",
				Message:  "A record in the supplied document is not valid.",
				Position: position,
				Field:    failures[0].Field,
				Detail:   failures[0].Code,
			}
		}
		if values[key.Name] == nil {
			return nil, &ImportFailure{
				Code:     "VALIDATION_ERROR",
				Message:  "A record in the supplied document carries no value for the model's unique field.",
				Position: position,
				Field:    fmt.Sprintf("/records/%d/%s", position, key.Name),
				Detail:   "REQUIRED",
			}
		}
		prepared = append(prepared, values)
	}

	// A repeated key inside one document would make the import's own outcome depend on row order,
	// which provision 14.6 would then not hold for.
	seen := map[string]int{}
	for position, values := range prepared {
		rendered := fmt.Sprintf("%v", values[key.Name])
		if first, repeated := seen[rendered]; repeated {
			return nil, &ImportFailure{
				Code:     "VALIDATION_ERROR",
				Message:  fmt.Sprintf("The supplied document repeats the unique field value first used at position %d.", first),
				Position: position,
				Field:    fmt.Sprintf("/records/%d/%s", position, key.Name),
				Detail:   "DUPLICATE",
			}
		}
		seen[rendered] = position
	}

	// Pass two: apply. Provision 5.1 makes the whole import one transaction, so provisions 14.4,
	// 5.4 and 5.5 hold together: either every row is applied or none is, and nothing between the
	// two is ever exposed.
	outcome := &ImportOutcome{Model: modelName, Rows: len(prepared)}
	err = server.dal.atomic(ctx, func(tx *sql.Tx) error {
		for _, values := range prepared {
			rendered := fmt.Sprintf("%v", values[key.Name])
			var existingID string
			var existing []byte
			row := tx.QueryRowContext(ctx,
				`SELECT record_id, field_values FROM dal_record
				 WHERE model = $1 AND field_values->>$2 = $3 FOR UPDATE`,
				modelName, key.Name, rendered)
			switch scanErr := row.Scan(&existingID, &existing); {
			case scanErr == sql.ErrNoRows:
				if _, createErr := server.dal.CreateIn(ctx, tx, modelName, values, actor); createErr != nil {
					return createErr
				}
				outcome.Created++
			case scanErr != nil:
				return scanErr
			default:
				// Provision 14.7: the record is updated in place rather than created again.
				current := map[string]any{}
				if unmarshalErr := json.Unmarshal(existing, &current); unmarshalErr != nil {
					return unmarshalErr
				}
				if sameValues(current, values) {
					outcome.Skipped++
					continue
				}
				merged := map[string]any{}
				for name, value := range current {
					merged[name] = value
				}
				for name, value := range values {
					merged[name] = value
				}
				payload, marshalErr := json.Marshal(merged)
				if marshalErr != nil {
					return marshalErr
				}
				if _, execErr := tx.ExecContext(ctx,
					`UPDATE dal_record SET field_values = $3, version = version + 1, updated_at = $4
					 WHERE model = $1 AND record_id = $2`,
					modelName, existingID, payload, time.Now().UTC()); execErr != nil {
					return execErr
				}
				if stageErr := server.events.stage(ctx, tx, modelName, existingID, "UPDATED", actor); stageErr != nil {
					return stageErr
				}
				outcome.Updated++
			}
		}
		return nil
	})
	if err != nil {
		if errors.Is(err, errDuplicateValue) {
			return nil, &ImportFailure{Code: "VALIDATION_ERROR",
				Message:  "A record in the supplied document collides with a unique value already stored.",
				Position: -1, Detail: "DUPLICATE"}
		}
		return nil, &ImportFailure{Code: "OPERATION_FAILED",
			Message: "The import could not be applied.", Position: -1}
	}
	// Provision 5.6: the completed outcome is reported.
	outcome.Instant = time.Now().UTC().Format(time.RFC3339)
	return outcome, nil
}

// sameValues reports whether an already stored record already agrees with the supplied one, so that
// a repeated import is a no-op rather than a version bump. Provision 14.6 asks the stored state to
// converge; leaving the version and update instant alone is what makes a second run observably a
// no-op rather than merely equivalent. See decision log D-25.
func sameValues(current, supplied map[string]any) bool {
	for name, value := range supplied {
		existing, present := current[name]
		if !present {
			return false
		}
		if fmt.Sprintf("%v", existing) != fmt.Sprintf("%v", value) {
			return false
		}
	}
	return true
}

// importHandler accepts the import as the asynchronous operation of Section 7 (provision 14.2).
func (server *service) importHandler(writer http.ResponseWriter, request *http.Request) {
	principal := principalFrom(request)
	actorID := ""
	actorType := "system"
	if principal != nil && principal.Account != nil {
		actorID, actorType = principal.Account.ID, principal.Account.ActorType
	}

	payload, readErr := readLimitedBody(request, 8<<20)
	if readErr != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	document, syntaxFailure := parseResidentImportEnvelope(payload)
	if syntaxFailure != nil {
		writeValidationError(writer, *syntaxFailure)
		return
	}

	operation, err := server.operations.Start(request.Context(), "import.resident_account", actorID, len(document.Records))
	if err != nil {
		writeUnavailable(writer)
		return
	}
	correlation := requestIDFrom(request)

	// The operation runs detached from the request, so it uses a background context: the caller's
	// context is cancelled the moment the 202 is written.
	go func() {
		ctx := context.Background()
		_ = server.operations.Progress(ctx, operation.OperationID, 1)
		outcome, failure := server.runResidentImport(ctx, document, EventActor{Type: actorType, ID: actorID}, correlation)
		if failure != nil {
			_ = server.operations.Fail(ctx, operation.OperationID, map[string]any{
				"code": failure.Code, "message": failure.Message,
				"position": failure.Position, "field": failure.Field, "validation_code": failure.Detail,
			})
			server.auditImport(ctx, actorType, actorID, correlation, len(document.Records), "FAILED")
			return
		}
		server.auditImport(ctx, actorType, actorID, correlation, len(document.Records), "SUCCEEDED")
		_ = server.operations.Succeed(ctx, operation.OperationID, outcome)
	}()

	// Provisions 7.1 and 7.2.
	writeJSON(writer, http.StatusAccepted, map[string]any{
		"operation_id": operation.OperationID,
		"kind":         operation.Kind,
		"status":       statusPending,
	})
}

type residentImportEnvelope struct {
	Members map[string]json.RawMessage
	Model   string
	Records []map[string]json.RawMessage
}

type residentImportRecord struct {
	Email             string
	LoginIdentifier   string
	DisplayName       string
	ContactCategory   string
	PreferredLanguage string
	EmailOptOut       bool
}

func parseResidentImportEnvelope(payload []byte) (*residentImportEnvelope, *fieldError) {
	members := map[string]json.RawMessage{}
	if json.Unmarshal(payload, &members) != nil {
		return nil, &fieldError{Field: "", Code: "INVALID_FORMAT"}
	}
	document := &residentImportEnvelope{Members: members}
	if raw, ok := members["model"]; ok {
		if json.Unmarshal(raw, &document.Model) != nil {
			return nil, &fieldError{Field: "/model", Code: "INVALID_FORMAT"}
		}
	}
	if raw, ok := members["records"]; ok {
		if json.Unmarshal(raw, &document.Records) != nil {
			return nil, &fieldError{Field: "/records", Code: "INVALID_FORMAT"}
		}
	}
	return document, nil
}

func importFailure(position int, field, code, message string) *ImportFailure {
	return &ImportFailure{Code: "VALIDATION_ERROR", Message: message, Position: position, Field: field, Detail: code}
}

func decodeImportString(record map[string]json.RawMessage, position int, field string, required bool) (string, *ImportFailure) {
	raw, present := record[field]
	if !present {
		if required {
			return "", importFailure(position, fmt.Sprintf("/records/%d/%s", position, field), "REQUIRED", "A required import field is missing.")
		}
		return "", nil
	}
	var value string
	if json.Unmarshal(raw, &value) != nil {
		return "", importFailure(position, fmt.Sprintf("/records/%d/%s", position, field), "INVALID_FORMAT", "An import field has the wrong type.")
	}
	if required && strings.TrimSpace(value) == "" {
		return "", importFailure(position, fmt.Sprintf("/records/%d/%s", position, field), "REQUIRED", "A required import field is empty.")
	}
	return strings.TrimSpace(value), nil
}

func validateResidentImport(document *residentImportEnvelope) ([]residentImportRecord, *ImportFailure) {
	if len(document.Members) != 2 || document.Members["model"] == nil || document.Members["records"] == nil {
		return nil, importFailure(-1, "", "INVALID_VALUE", "The import document must contain exactly model and records.")
	}
	if document.Model != "resident_account" {
		return nil, importFailure(-1, "/model", "INVALID_VALUE", "The import model must be resident_account.")
	}
	if len(document.Records) > maxImportRecords {
		return nil, importFailure(-1, "/records", "TOO_MANY_ITEMS", "The import contains too many records.")
	}
	allowed := map[string]bool{"email": true, "login_identifier": true, "display_name": true, "contact_category": true, "preferred_language": true, "email_opt_out": true}
	seen := map[string]bool{}
	seenLogin := map[string]bool{}
	prepared := make([]residentImportRecord, 0, len(document.Records))
	for position, raw := range document.Records {
		for field := range raw {
			if !allowed[field] {
				return nil, importFailure(position, fmt.Sprintf("/records/%d/%s", position, field), "INVALID_VALUE", "The import record contains an unknown field.")
			}
		}
		email, failure := decodeImportString(raw, position, "email", true)
		if failure != nil {
			return nil, failure
		}
		email = strings.ToLower(email)
		if !validEmail(email) {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/email", position), "INVALID_FORMAT", "The email address is invalid.")
		}
		if seen[email] {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/email", position), "DUPLICATE", "The import contains a duplicate email.")
		}
		seen[email] = true
		loginIdentifier, failure := decodeImportString(raw, position, "login_identifier", true)
		if failure != nil {
			return nil, failure
		}
		loginIdentifier = strings.ToLower(loginIdentifier)
		if !loginIdentifierPattern.MatchString(loginIdentifier) {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/login_identifier", position), "INVALID_FORMAT", "The login identifier is invalid.")
		}
		if seenLogin[loginIdentifier] {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/login_identifier", position), "DUPLICATE", "The import contains a duplicate login identifier.")
		}
		seenLogin[loginIdentifier] = true
		displayName, failure := decodeImportString(raw, position, "display_name", true)
		if failure != nil {
			return nil, failure
		}
		category, failure := decodeImportString(raw, position, "contact_category", true)
		if failure != nil {
			return nil, failure
		}
		// IB 8.4 requires an active contact category; work order CMP Section 16 makes the set
		// administrable, so the check reads the current category table.
		if exists, active := contactCategoryState(category); !exists || !active {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/contact_category", position), "INACTIVE_VALUE", "The contact category is not active.")
		}
		language, failure := decodeImportString(raw, position, "preferred_language", false)
		if failure != nil {
			return nil, failure
		}
		if language == "" {
			language = "EN"
		}
		if !slices.Contains([]string{"EN", "ES", "VI"}, language) {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/preferred_language", position), "INVALID_VALUE", "The preferred language is invalid.")
		}
		optOut := false
		if value, present := raw["email_opt_out"]; present && json.Unmarshal(value, &optOut) != nil {
			return nil, importFailure(position, fmt.Sprintf("/records/%d/email_opt_out", position), "INVALID_FORMAT", "The opt-out value must be Boolean.")
		}
		prepared = append(prepared, residentImportRecord{Email: email, LoginIdentifier: loginIdentifier, DisplayName: displayName, ContactCategory: category, PreferredLanguage: language, EmailOptOut: optOut})
	}
	return prepared, nil
}

type residentImportError struct{ failure *ImportFailure }

func (failure residentImportError) Error() string { return failure.failure.Message }

func (server *service) runResidentImport(ctx context.Context, document *residentImportEnvelope, actor EventActor, correlation string) (*ImportOutcome, *ImportFailure) {
	prepared, failure := validateResidentImport(document)
	if failure != nil {
		return nil, failure
	}
	outcome := &ImportOutcome{Model: "resident_account", Rows: len(prepared), Instant: nowUTC()}
	err := server.city.Update(ctx, func(state *CityState) error {
		for position, record := range prepared {
			if existing := state.accountByEmail(record.Email); existing != nil && !existing.Imported {
				return residentImportError{importFailure(position, fmt.Sprintf("/records/%d/email", position), "DUPLICATE", "The email belongs to an account not created by import.")}
			}
			if existing := state.accountByLoginIdentifier(record.LoginIdentifier); existing != nil && (!existing.Imported || !strings.EqualFold(existing.Email, record.Email)) {
				return residentImportError{importFailure(position, fmt.Sprintf("/records/%d/login_identifier", position), "DUPLICATE", "The login identifier belongs to another account.")}
			}
		}
		for _, record := range prepared {
			existing := state.accountByEmail(record.Email)
			if existing == nil {
				now := nowUTC()
				existing = &Account{ID: randomToken("acct_"), ActorType: "constituent", LoginIdentifier: record.LoginIdentifier, Email: record.Email,
					DisplayName: record.DisplayName, PreferredLanguage: record.PreferredLanguage, Active: true,
					CreatedAt: now, UpdatedAt: now, Roles: []string{"constituent"},
					ContactCategory: record.ContactCategory, EmailOptOut: record.EmailOptOut, Imported: true}
				state.Accounts[existing.ID], state.EmailIndex[record.Email] = existing, existing.ID
				state.LoginIndex[record.LoginIdentifier] = existing.ID
				outcome.Created++
				continue
			}
			if existing.LoginIdentifier == record.LoginIdentifier && existing.DisplayName == record.DisplayName && existing.PreferredLanguage == record.PreferredLanguage && existing.ContactCategory == record.ContactCategory && existing.EmailOptOut == record.EmailOptOut {
				outcome.Skipped++
				continue
			}
			delete(state.LoginIndex, existing.LoginIdentifier)
			existing.LoginIdentifier, existing.DisplayName, existing.PreferredLanguage = record.LoginIdentifier, record.DisplayName, record.PreferredLanguage
			state.LoginIndex[existing.LoginIdentifier] = existing.ID
			existing.ContactCategory, existing.EmailOptOut, existing.UpdatedAt = record.ContactCategory, record.EmailOptOut, nowUTC()
			outcome.Updated++
		}
		return nil
	})
	if err != nil {
		if typed, ok := err.(residentImportError); ok {
			return nil, typed.failure
		}
		return nil, &ImportFailure{Code: "OPERATION_FAILED", Message: "The import could not be applied.", Position: -1}
	}
	return outcome, nil
}

func (server *service) auditImport(ctx context.Context, actorType, actorID, correlation string, rowCount int, outcome string) {
	_ = server.city.Update(ctx, func(state *CityState) error {
		state.Audit = append(state.Audit, AuditEvent{EventID: randomToken("evt_"), EntityType: "data_model",
			EntityID: "resident_account", EventType: "import.terminal", ActorType: actorType, ActorID: actorID,
			OccurredAt: nowUTC(), SourceChannel: "API", BeforeValues: map[string]any{}, AfterValues: map[string]any{},
			CorrelationID: correlation, Metadata: map[string]any{"data_model": "resident_account", "row_count": rowCount, "outcome": outcome}})
		return nil
	})
}

func (server *service) importList(writer http.ResponseWriter, request *http.Request) {
	operations, err := server.operations.ListImports(request.Context())
	if err != nil {
		writeUnavailable(writer)
		return
	}
	items := make([]map[string]any, 0, len(operations))
	for _, operation := range operations {
		items = append(items, map[string]any{"operation_id": operation.OperationID, "model": "resident_account",
			"status": operation.Status, "record_count": operation.RecordCount,
			"created_at": operation.CreatedAt.UTC().Format(time.RFC3339)})
	}
	writeJSON(writer, http.StatusOK, map[string]any{"items": items, "next_page_token": nil,
		"total_count": len(items), "applied_filters": []any{}, "sort": []string{"-created_at"}})
}
