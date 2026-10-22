package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math"
	"net/http/httptest"
	"strconv"
	"strings"
	"testing"
	"time"
)

// Validate actual JSON recursively, rejecting undocumented nested fields and
// empty array item declarations. This is deliberately local to these tests.
func checkDATAJSONSchema(schema map[string]any, value any) error {
	if value == nil {
		if schema["nullable"] == true {
			return nil
		}
		return fmt.Errorf("null is not described")
	}
	if alternatives, ok := schema["oneOf"].([]any); ok {
		for _, candidate := range alternatives {
			if checkDATAJSONSchema(candidate.(map[string]any), value) == nil {
				return nil
			}
		}
		return fmt.Errorf("no described representation accepts %T", value)
	}
	switch schema["type"] {
	case "object":
		object, ok := value.(map[string]any)
		if !ok {
			return fmt.Errorf("expected object, got %T", value)
		}
		properties, _ := schema["properties"].(map[string]any)
		if required, ok := schema["required"].([]string); ok {
			for _, field := range required {
				if _, found := object[field]; !found {
					return fmt.Errorf("missing required %s", field)
				}
			}
		}
		for field, member := range object {
			definition, found := properties[field].(map[string]any)
			if !found {
				if schema["additionalProperties"] == true {
					continue
				}
				definition, found = schema["additionalProperties"].(map[string]any)
				if !found {
					return fmt.Errorf("undocumented field %s", field)
				}
			}
			if err := checkDATAJSONSchema(definition, member); err != nil {
				return fmt.Errorf("%s: %w", field, err)
			}
		}
	case "array":
		items, ok := value.([]any)
		if !ok {
			return fmt.Errorf("expected array, got %T", value)
		}
		definition, ok := schema["items"].(map[string]any)
		if !ok || len(definition) == 0 {
			return fmt.Errorf("array item representation missing")
		}
		for index, item := range items {
			if err := checkDATAJSONSchema(definition, item); err != nil {
				return fmt.Errorf("item %d: %w", index, err)
			}
		}
	case "string":
		if _, ok := value.(string); !ok {
			return fmt.Errorf("expected string, got %T", value)
		}
	case "boolean":
		if _, ok := value.(bool); !ok {
			return fmt.Errorf("expected boolean, got %T", value)
		}
	case "number", "integer":
		number, ok := value.(float64)
		if !ok || (schema["type"] == "integer" && math.Trunc(number) != number) {
			return fmt.Errorf("expected %v, got %v", schema["type"], value)
		}
	default:
		return fmt.Errorf("missing type for %T", value)
	}
	return nil
}

func TestDATADocumentationTypedAdditionalProperties(t *testing.T) {
	schema := map[string]any{"type": "object", "additionalProperties": map[string]any{"type": "string"}}
	if err := checkDATAJSONSchema(schema, map[string]any{"EN": "Published text"}); err != nil {
		t.Fatal(err)
	}
	for _, value := range []any{float64(7), false, map[string]any{"secret": "value"}} {
		if checkDATAJSONSchema(schema, map[string]any{"EN": value}) == nil {
			t.Errorf("typed public string map accepted %T", value)
		}
	}
}

func documentedDATAOperation(t *testing.T, pattern, method, path string) dataOperation {
	t.Helper()
	ops, ok := dataRouteDeclarations(pattern)
	if !ok {
		t.Fatal("unknown pattern", pattern)
	}
	for _, op := range ops {
		if op.Method == method && op.Path == path {
			return op
		}
	}
	t.Fatal("operation missing", method, path)
	return dataOperation{}
}

func assertDATAActualJSONSchema(t *testing.T, schema map[string]any, actual any) {
	t.Helper()
	encoded, err := json.Marshal(actual)
	if err != nil {
		t.Fatal(err)
	}
	var value any
	if err = json.Unmarshal(encoded, &value); err != nil {
		t.Fatal(err)
	}
	if err = checkDATAJSONSchema(schema, value); err != nil {
		t.Error(err)
	}
}

func TestDATADocumentedNestedPublicRepresentations(t *testing.T) {
	s := contentTestState(t)
	s.ensureDATAStateLocked()
	operation, err := submitDATAImportLocked(s, "admin@example.test", []byte(`{"model":"resident_account","records":[]}`))
	if err != nil {
		t.Fatal(err)
	}
	client := s.data.Clients["city311-records-office"]
	cases := []struct {
		pattern, method, path string
		actual                any
	}{
		{"/api/gateway/models", "GET", "/api/gateway/models", map[string]any{"models": declaredDATAModels()}},
		{"/api/v1/admin/integration-clients/", "POST", "/api/v1/admin/integration-clients/{client_id}/revoke", dataObject(client)},
		{"/api/v1/admin/imports", "POST", "/api/v1/admin/imports", dataOperationProjection(operation)},
		{"/api/v1/operations/", "GET", "/api/v1/operations/{operation_id}", dataOperationProjection(operation)},
	}
	for _, tc := range cases {
		t.Run(tc.path, func(t *testing.T) {
			assertDATAActualJSONSchema(t, documentedDATAOperation(t, tc.pattern, tc.method, tc.path).Response, tc.actual)
		})
	}
	operation.Status, operation.Result = "SUCCEEDED", map[string]any{"record_count": 0}
	assertDATAActualJSONSchema(t, documentedDATAOperation(t, "/api/v1/operations/", "GET", "/api/v1/operations/{operation_id}").Response, dataOperationProjection(operation))
	operation.Status, operation.Result, operation.Error = "FAILED", nil, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid import", "retryable": false, "errors": []importIssue{{"/records/0/email", "REQUIRED"}}}
	assertDATAActualJSONSchema(t, documentedDATAOperation(t, "/api/v1/operations/", "GET", "/api/v1/operations/{operation_id}").Response, dataOperationProjection(operation))
}

func TestDATADocumentedFiveListAndExportJSON(t *testing.T) {
	s := contentTestState(t)
	s.ensureDATAStateLocked()
	now := time.Now().UTC().Format(time.RFC3339Nano)
	operation := dataImportOperation{OperationID: "operation", Kind: "resident_account_import", Status: "PENDING", CreatedAt: now, UpdatedAt: now, Model: "resident_account"}
	client := dataObject(s.data.Clients["city311-records-office"])
	client["id"] = "client-record"
	audit := dataAuditFields(auditEvent{ID: "audit", Time: now})
	audit["event_id"] = "audit"
	cases := []struct {
		pattern, path, kind string
		row                 map[string]any
	}{
		{"/api/v1/admin/integration-clients", "/api/v1/admin/integration-clients", "clients", client},
		{"/api/v1/admin/imports", "/api/v1/admin/imports", "imports", dataOperationProjection(operation)},
		{"/api/gateway/events", "/api/gateway/events", "events", dataObject(domainEvent{"event", "account", "account", "created", nil, now})},
		{"/api/gateway/sink/", "/api/gateway/sink/{sink_key}/messages", "receipts", dataObject(sinkReceipt{ReceiptID: "receipt", SinkKey: "records-office", ReceivedAt: now, Outcome: "REJECTED", StatusCode: 422, Issue: &importIssue{"/message_id", "REQUIRED"}})},
		{"/api/v1/staff/audit-events", "/api/v1/staff/audit-events", "audit", audit},
	}
	for _, tc := range cases {
		t.Run(tc.kind, func(t *testing.T) {
			w := httptest.NewRecorder()
			serveDATAListLocked(w, httptest.NewRequest("GET", "/list", nil), s, tc.kind, "admin", []map[string]any{tc.row})
			if w.Code != 200 {
				t.Fatal(w.Code, w.Body.String())
			}
			var body any
			_ = json.Unmarshal(w.Body.Bytes(), &body)
			assertDATAActualJSONSchema(t, documentedDATAOperation(t, tc.pattern, "GET", tc.path).Response, body)
		})
	}
	s.users["resident@example.test"] = user{ID: "resident", Email: "resident@example.test", ActorType: "constituent", Active: true, Roles: []string{"constituent"}, CreatedAt: now, UpdatedAt: now}
	s.audit = []auditEvent{{ID: "audit", Time: now}}
	for _, entity := range []string{"accounts", "audit-events"} {
		t.Run("export-"+entity, func(t *testing.T) {
			w := httptest.NewRecorder()
			dataExportLocked(w, httptest.NewRequest("GET", "/api/v1/export/"+entity, nil), s, "city311-records-office", entity)
			if w.Code != 200 {
				t.Fatal(w.Code, w.Body.String())
			}
			var body any
			_ = json.Unmarshal(w.Body.Bytes(), &body)
			assertDATAActualJSONSchema(t, documentedDATAOperation(t, "/api/v1/export/", "GET", "/api/v1/export/{entity}").Response, body)
		})
	}
}

func TestDATAImportRequestSchemaDescribesRequiredAndOptionalFields(t *testing.T) {
	schema := documentedDATAOperation(t, "/api/v1/admin/imports", "POST", "/api/v1/admin/imports").Request
	valid := map[string]any{"model": "resident_account", "records": []any{map[string]any{"email": "resident@example.test", "login_identifier": "resident", "display_name": "Resident", "contact_category": "RESIDENT", "preferred_language": "VI", "email_opt_out": false}}}
	assertDATAActualJSONSchema(t, schema, valid)
	row := valid["records"].([]any)[0].(map[string]any)
	delete(row, "email")
	if checkDATAJSONSchema(schema, valid) == nil {
		t.Error("schema accepts missing required resident email")
	}
	row["email"] = "resident@example.test"
	row["email_opt_out"] = "false"
	if checkDATAJSONSchema(schema, valid) == nil {
		t.Error("schema accepts string opt-out")
	}
	issue := dataValidationIssueSchema()
	assertDATAActualJSONSchema(t, issue, importIssue{"/records/0/email", "REQUIRED"})
	encoded, _ := json.Marshal(schema)
	if strings.Contains(string(encoded), "PasswordHash") || strings.Contains(string(encoded), "correlation_id") {
		t.Error("schema described private state instead of request")
	}
}

func TestDATADocumentedSinkSuccessAndValidation(t *testing.T) {
	secret := strings.Repeat("s", 32)
	t.Setenv("GATEWAY_SINK_SECRET", secret)
	s := contentTestState(t)
	s.ensureDATAStateLocked()
	mux := newProductMux(s)
	registerDATASink(s, mux)
	for index, body := range []string{`{"message_id":"schema-receipt","export_entity":"accounts","generated_at":"2026-10-16T00:00:00Z","row_count":1}`, `{"export_entity":"accounts"}`} {
		timestamp := strconv.FormatInt(time.Now().Unix(), 10)
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write([]byte(timestamp + "." + body))
		r := httptest.NewRequest("POST", "/api/gateway/sink/records-office", strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("X-Sink-Timestamp", timestamp)
		r.Header.Set("X-Sink-Signature", hex.EncodeToString(mac.Sum(nil)))
		w := httptest.NewRecorder()
		dataGateway(s, mux).ServeHTTP(w, r)
		want := []int{202, 422}[index]
		if w.Code != want {
			t.Fatal(w.Code, w.Body.String())
		}
		var actual any
		_ = json.Unmarshal(w.Body.Bytes(), &actual)
		schema := documentedDATAOperation(t, "/api/gateway/sink/", "POST", "/api/gateway/sink/{sink_key}").Response
		if want == 422 {
			schema = dataErrorSchema()
		}
		assertDATAActualJSONSchema(t, schema, actual)
	}
}
