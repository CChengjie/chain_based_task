package app

// Sinks and signed reception: Section 11, with the exact form fixed by annex Section 4 and 5.

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"database/sql"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"strconv"
	"time"
)

// sinkKeys is annex provision 4.1: exactly these keys, and no other.
var sinkKeys = map[string]string{
	"records-office": "City records office",
}

const sinkSchema = `
CREATE TABLE IF NOT EXISTS sink_message (
	receipt_id text PRIMARY KEY,
	sink_key text NOT NULL,
	message_id text,
	received_at timestamptz NOT NULL,
	outcome text NOT NULL,
	status integer NOT NULL,
	response jsonb NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS sink_message_identity
	ON sink_message (sink_key, message_id) WHERE message_id IS NOT NULL;
`

type SinkStore struct {
	db     *sql.DB
	secret string
	logger *JSONLogger
}

func NewSinkStore(db *sql.DB, secret string, logger *JSONLogger) *SinkStore {
	return &SinkStore{db: db, secret: secret, logger: logger}
}

func (store *SinkStore) Prepare(ctx context.Context) error {
	_, err := store.db.ExecContext(ctx, sinkSchema)
	return err
}

// maxSinkBody bounds what is read before the signature is checked. The signature must be computed
// over the body exactly as received (provision 11.4), so the body is read whole, and a bound is
// needed so an unauthenticated caller cannot make the process read without limit.
const maxSinkBody = 1 << 20

// receive is the sink of provisions 11.1 to 11.16.
func (server *service) sinkReceive(writer http.ResponseWriter, request *http.Request) {
	sinkKey := request.PathValue("sink_key")
	if _, known := sinkKeys[sinkKey]; !known {
		// Provision 11.13. An unknown key is answered before the signature is looked at, which
		// tells an unauthenticated caller which keys exist. The work order fixes this order by
		// fixing the outcome; see decision log D-20.
		writeJSON(writer, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "The requested sink was not found.", "retryable": false})
		return
	}

	body, err := io.ReadAll(io.LimitReader(request.Body, maxSinkBody+1))
	if err != nil || len(body) > maxSinkBody {
		writeJSON(writer, http.StatusUnauthorized, map[string]any{
			"error": "INVALID_SIGNATURE", "message": "The sink message could not be verified.", "retryable": false})
		return
	}

	timestamp := request.Header.Get("X-Sink-Timestamp")
	signature := request.Header.Get("X-Sink-Signature")
	// Provisions 11.2 to 11.7: signature and timestamp are validated before anything is parsed and
	// before any stored state changes.
	if !server.sinks.verify(timestamp, signature, body) {
		writeJSON(writer, http.StatusUnauthorized, map[string]any{
			"error": "INVALID_SIGNATURE", "message": "The sink message could not be verified.", "retryable": false})
		return
	}

	// Only now is the body parsed. Annex provision 4.2 fixes what a records-office message carries.
	var message struct {
		MessageID    *string        `json:"message_id"`
		ExportEntity *string        `json:"export_entity"`
		GeneratedAt  *string        `json:"generated_at"`
		RowCount     *json.Number   `json:"row_count"`
		Extra        map[string]any `json:"-"`
	}
	parsed := json.Unmarshal(body, &message) == nil

	if !parsed || message.MessageID == nil || *message.MessageID == "" {
		// The authenticated request is retained even though it has no message identifier (11.14).
		receipt := sinkReceiptID(sinkKey, body)
		server.sinks.retain(request.Context(), receipt, sinkKey, nil, "REJECTED", http.StatusUnprocessableEntity,
			map[string]any{"error": "VALIDATION_ERROR", "errors": []fieldError{{Field: "/message_id", Code: "REQUIRED"}}})
		writeValidationError(writer, fieldError{Field: "/message_id", Code: "REQUIRED"})
		return
	}
	messageID := *message.MessageID

	// Provisions 11.10 and 11.11: a repeated message_id for the same sink_key returns the original
	// outcome and has no second effect. The retained row is the record of the original outcome.
	if existing, err := server.sinks.lookup(request.Context(), sinkKey, messageID); err == nil && existing != nil {
		server.logger.Event("info", "sink", "message_redelivered", map[string]any{
			"request_id": requestIDFrom(request), "sink_key": sinkKey, "message_id": messageID})
		writeJSONRaw(writer, existing.Status, existing.Response)
		return
	}

	missing := []fieldError{}
	if message.ExportEntity == nil || *message.ExportEntity == "" {
		missing = append(missing, fieldError{Field: "/export_entity", Code: "REQUIRED"})
	}
	if message.GeneratedAt == nil || *message.GeneratedAt == "" {
		missing = append(missing, fieldError{Field: "/generated_at", Code: "REQUIRED"})
	}
	if message.RowCount == nil {
		missing = append(missing, fieldError{Field: "/row_count", Code: "REQUIRED"})
	}
	if len(missing) > 0 {
		// Annex provisions 4.3 and 4.4: rejected with 422 after the signature has been accepted,
		// and still retained.
		response := map[string]any{"error": "VALIDATION_ERROR", "message": "The sink message is incomplete.",
			"retryable": false, "errors": missing}
		server.sinks.retain(request.Context(), sinkReceiptID(sinkKey, body), sinkKey, &messageID, "REJECTED", http.StatusUnprocessableEntity, response)
		writeValidationError(writer, missing...)
		return
	}

	accepted := map[string]any{"message_id": messageID, "status": "accepted"}
	if err := server.sinks.retain(request.Context(), sinkReceiptID(sinkKey, body), sinkKey, &messageID, "ACCEPTED", http.StatusAccepted, accepted); err != nil {
		writeJSON(writer, http.StatusServiceUnavailable, map[string]any{
			"error": "TEMPORARILY_UNAVAILABLE", "message": "The sink message could not be retained.", "retryable": true})
		return
	}
	// Provision 11.12.
	writeJSON(writer, http.StatusAccepted, accepted)
}

// verify applies provisions 11.3, 11.5 and 11.6, and annex provisions 5.1 to 5.3.
func (store *SinkStore) verify(timestamp, signature string, body []byte) bool {
	if timestamp == "" || signature == "" {
		return false
	}
	seconds, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return false
	}
	// Provision 11.6: more than 300 seconds from the server's clock, in either direction.
	drift := time.Now().Unix() - seconds
	if drift < 0 {
		drift = -drift
	}
	if drift > 300 {
		return false
	}
	expected := hexHMAC([]byte(store.secret), append([]byte(timestamp+"."), body...))
	presented, err := hex.DecodeString(signature)
	if err != nil {
		return false
	}
	expectedBytes, err := hex.DecodeString(expected)
	if err != nil {
		return false
	}
	// Annex provision 5.3: constant time.
	return hmac.Equal(presented, expectedBytes)
}

type sinkRecord struct {
	ReceiptID  string          `json:"receipt_id"`
	SinkKey    string          `json:"sink_key"`
	MessageID  *string         `json:"message_id"`
	ReceivedAt time.Time       `json:"received_at"`
	Outcome    string          `json:"outcome"`
	Status     int             `json:"-"`
	Response   json.RawMessage `json:"-"`
}

// retain records the received message and its outcome. Provision 11.14 keeps a failure for later
// inspection, and provision 11.16 keeps the body out of the listing, so the body is never stored.
func sinkReceiptID(sinkKey string, body []byte) string {
	digest := sha256.Sum256(append([]byte(sinkKey+"\x00"), body...))
	return "rcpt_" + hex.EncodeToString(digest[:12])
}

func (store *SinkStore) retain(ctx context.Context, receiptID, sinkKey string, messageID *string, outcome string, status int, response map[string]any) error {
	payload, err := json.Marshal(response)
	if err != nil {
		return err
	}
	_, err = store.db.ExecContext(ctx,
		`INSERT INTO sink_message (receipt_id, sink_key, message_id, received_at, outcome, status, response)
		 VALUES ($1, $2, $3, now(), $4, $5, $6) ON CONFLICT DO NOTHING`,
		receiptID, sinkKey, messageID, outcome, status, payload)
	return err
}

func (store *SinkStore) lookup(ctx context.Context, sinkKey, messageID string) (*sinkRecord, error) {
	row := store.db.QueryRowContext(ctx,
		`SELECT receipt_id, sink_key, message_id, received_at, outcome, status, response
		 FROM sink_message WHERE sink_key = $1 AND message_id = $2`, sinkKey, messageID)
	record := &sinkRecord{}
	var response []byte
	if err := row.Scan(&record.ReceiptID, &record.SinkKey, &record.MessageID, &record.ReceivedAt, &record.Outcome,
		&record.Status, &response); err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return nil, nil
		}
		return nil, err
	}
	record.Response = response
	return record, nil
}

// Messages is the listing of provisions 11.15 and 11.16.
func (store *SinkStore) Messages(ctx context.Context, sinkKey string) ([]sinkRecord, error) {
	rows, err := store.db.QueryContext(ctx,
		`SELECT receipt_id, sink_key, message_id, received_at, outcome FROM sink_message
		 WHERE sink_key = $1 ORDER BY received_at DESC, receipt_id ASC`, sinkKey)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	records := []sinkRecord{}
	for rows.Next() {
		record := sinkRecord{}
		if err := rows.Scan(&record.ReceiptID, &record.SinkKey, &record.MessageID, &record.ReceivedAt, &record.Outcome); err != nil {
			return nil, err
		}
		records = append(records, record)
	}
	return records, rows.Err()
}

func (server *service) sinkMessages(writer http.ResponseWriter, request *http.Request) {
	sinkKey := request.PathValue("sink_key")
	if _, known := sinkKeys[sinkKey]; !known {
		writeJSON(writer, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "The requested sink was not found.", "retryable": false})
		return
	}
	records, err := server.sinks.Messages(request.Context(), sinkKey)
	if err != nil {
		writeUnavailable(writer)
		return
	}
	items := make([]map[string]any, 0, len(records))
	for _, record := range records {
		// Provision 11.16: no signing secret and no message body.
		items = append(items, map[string]any{
			"receipt_id":  record.ReceiptID,
			"message_id":  record.MessageID,
			"received_at": record.ReceivedAt.UTC().Format(time.RFC3339),
			"outcome":     record.Outcome,
		})
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"items": items, "next_page_token": nil, "total_count": len(items),
		"applied_filters": []any{}, "sort": []string{"-received_at"},
	})
}

func writeJSONRaw(writer http.ResponseWriter, status int, payload []byte) {
	writer.Header().Set("Content-Type", "application/json; charset=utf-8")
	writer.WriteHeader(status)
	_, _ = writer.Write(payload)
}

func base64URLDecode(value string) ([]byte, error) {
	if padding := len(value) % 4; padding != 0 {
		value += "===="[padding:]
	}
	return base64.URLEncoding.DecodeString(value)
}
