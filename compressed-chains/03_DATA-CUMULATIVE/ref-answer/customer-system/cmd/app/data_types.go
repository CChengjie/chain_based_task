package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"regexp"
	"time"
)

type dataState struct {
	Rates          map[string][]time.Time         `json:"rates"`
	Records        map[string]dataRecord          `json:"records"`
	Events         []domainEvent                  `json:"events"`
	Clients        map[string]integrationClient   `json:"clients"`
	Imports        map[string]dataImportOperation `json:"imports"`
	ImportedEmails map[string]bool                `json:"imported_emails"`
	Receipts       []sinkReceipt                  `json:"receipts"`
	Cursors        map[string]dataCursor          `json:"cursors"`
	Snapshots      map[string][]map[string]any    `json:"snapshots,omitempty"`
}
type dataRecord struct {
	ContentDigest string         `json:"content_digest,omitempty"`
	ID            string         `json:"id"`
	Model         string         `json:"model"`
	Key           string         `json:"key"`
	CreatedAt     string         `json:"created_at"`
	UpdatedAt     string         `json:"updated_at"`
	Version       int            `json:"version"`
	Fields        map[string]any `json:"fields"`
}
type domainEvent struct {
	ID           string `json:"event_id"`
	ResourceType string `json:"resource_type"`
	ResourceID   string `json:"resource_id"`
	ChangeKind   string `json:"change_kind"`
	Actor        any    `json:"actor"`
	OccurredAt   string `json:"occurred_at"`
}
type integrationClient struct {
	ID           string   `json:"client_id"`
	Scopes       []string `json:"granted_scopes"`
	Active       bool     `json:"active"`
	RegisteredAt string   `json:"registered_at"`
	Version      int      `json:"version"`
}
type dataImportOperation struct {
	OperationID   string          `json:"operation_id"`
	Kind          string          `json:"kind"`
	Status        string          `json:"status"`
	Progress      int             `json:"progress"`
	Result        any             `json:"result"`
	Error         any             `json:"error"`
	CreatedAt     string          `json:"created_at"`
	UpdatedAt     string          `json:"updated_at"`
	Actor         string          `json:"actor"`
	Model         string          `json:"model"`
	RecordCount   int             `json:"record_count"`
	CorrelationID string          `json:"correlation_id"`
	Document      json.RawMessage `json:"document,omitempty"`
}
type importIssue struct {
	Field string `json:"field"`
	Code  string `json:"code"`
}
type sinkReceipt struct {
	ReceiptID  string       `json:"receipt_id"`
	SinkKey    string       `json:"sink_key"`
	MessageID  *string      `json:"message_id"`
	ReceivedAt string       `json:"received_at"`
	Outcome    string       `json:"outcome"`
	StatusCode int          `json:"status_code"`
	Issue      *importIssue `json:"issue,omitempty"`
}
type dataCursor struct {
	Binding     string           `json:"binding"`
	SnapshotID  string           `json:"snapshot_id,omitempty"`
	Rows        []map[string]any `json:"rows"`
	Offset      int              `json:"offset"`
	GeneratedAt string           `json:"generated_at"`
}

func (s *state) ensureDATAStateLocked() {
	if s.data.Records == nil {
		s.data.Records = map[string]dataRecord{}
	}
	if s.data.Clients == nil {
		s.data.Clients = map[string]integrationClient{"city311-records-office": {ID: "city311-records-office", Scopes: []string{"crm.export"}, Active: true, RegisteredAt: time.Now().UTC().Format(time.RFC3339Nano), Version: 1}}
	}
	if s.data.Imports == nil {
		s.data.Imports = map[string]dataImportOperation{}
	}
	if s.data.ImportedEmails == nil {
		s.data.ImportedEmails = map[string]bool{}
	}
	if s.data.Cursors == nil {
		s.data.Cursors = map[string]dataCursor{}
	}
}
func dataAdminLocked(w http.ResponseWriter, r *http.Request, s *state) (string, bool) {
	return requireRoleLocked(w, r, s, "platform_administrator")
}

var dataQuotedVersion = regexp.MustCompile(`^"[0-9]+"$`)

func dataExpectedVersion(w http.ResponseWriter, r *http.Request, version int) bool {
	if !dataQuotedVersion.MatchString(r.Header.Get("If-Match")) {
		apiError(w, 428, "EXPECTED_VERSION_REQUIRED", "expected version is required", false)
		return false
	}
	return identityExpectedVersion(w, r, max(1, version))
}
func dataVersionLocked(s *state, model, key string) int {
	return max(1, s.data.Records[model+"/"+key].Version)
}
func dataObject(v any) map[string]any {
	b, _ := json.Marshal(v)
	out := map[string]any{}
	_ = json.Unmarshal(b, &out)
	return out
}
func dataIssue(w http.ResponseWriter, field, code string) {
	jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid input", "retryable": false, "errors": []importIssue{{field, code}}})
}

// The binding is opaque ASCII because PostgreSQL JSONB cannot store NUL codepoints.
// Length-safe JSON encoding prevents actor/filter boundaries from being confused.
func dataCursorBinding(parts ...string) string {
	encoded, _ := json.Marshal(parts)
	digest := sha256.Sum256(encoded)
	return hex.EncodeToString(digest[:])
}

// Continuation tokens reference one immutable persisted snapshot; they do not
// duplicate all rows for every page. Legacy inline cursors remain readable.
func (s *state) dataCursorLocked(token string) (dataCursor, bool) {
	cursor, ok := s.data.Cursors[token]
	if ok && cursor.SnapshotID != "" {
		cursor.Rows, ok = s.data.Snapshots[cursor.SnapshotID]
	}
	return cursor, ok
}
func (s *state) storeDATACursorLocked(token string, cursor dataCursor) {
	if cursor.SnapshotID == "" && cursor.Rows != nil {
		if s.data.Snapshots == nil {
			s.data.Snapshots = map[string][]map[string]any{}
		}
		cursor.SnapshotID = token
		s.data.Snapshots[token] = cursor.Rows
	}
	if cursor.SnapshotID != "" {
		cursor.Rows = nil
	}
	s.data.Cursors[token] = cursor
}
