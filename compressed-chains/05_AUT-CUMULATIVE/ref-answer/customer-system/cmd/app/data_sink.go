package main

import (
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"
)

type sinkReceipt struct {
	ReceiptID  string       `json:"receipt_id"`
	SinkKey    string       `json:"sink_key"`
	MessageID  *string      `json:"message_id"`
	ReceivedAt string       `json:"received_at"`
	Outcome    string       `json:"outcome"`
	StatusCode int          `json:"status_code"`
	Issue      *importIssue `json:"issue,omitempty"`
}

func init() { registrations = append(registrations, registerDATASink) }

func registerDATASink(s *state, mux *http.ServeMux) {
	// DATA work-order 11.1-11.16: authenticate the exact bytes before parsing
	// or retaining even a failed receipt.
	mux.HandleFunc("/api/gateway/sink/", func(w http.ResponseWriter, r *http.Request) {
		parts := strings.Split(strings.Trim(strings.TrimPrefix(r.URL.Path, "/api/gateway/sink/"), "/"), "/")
		if len(parts) == 0 || parts[0] != "records-office" {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "sink not found", false)
			return
		}
		if len(parts) == 2 && parts[1] == "messages" {
			if !requireMethod(w, r, http.MethodGet) {
				return
			}
			s.mu.Lock()
			defer s.mu.Unlock()
			actor := actorFrom(r, s)
			if actor == "" {
				apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
				return
			}
			if !s.permitted(actor, "platform_administrator") && s.users[actor].ActorType != "platform_administrator" {
				apiError(w, http.StatusForbidden, "FORBIDDEN", "administrator required", false)
				return
			}
			items := make([]sinkReceipt, 0, len(s.sinkReceipts))
			for _, receipt := range s.sinkReceipts {
				if receipt.SinkKey == parts[0] {
					items = append(items, receipt)
				}
			}
			dataListResponse(w, r, dataListRows(items), dataListSpec{Fields: map[string]string{"message_id": "string", "outcome": "string", "received_at": "instant"}, Sortable: map[string]bool{"received_at": true}, DefaultSort: "-received_at", ID: "receipt_id"})
			return
		}
		if len(parts) != 1 {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "sink not found", false)
			return
		}
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		body, err := io.ReadAll(io.LimitReader(r.Body, (1<<20)+1))
		if err != nil || len(body) > 1<<20 {
			apiError(w, http.StatusUnprocessableEntity, "VALIDATION_ERROR", "sink message too large", false)
			return
		}
		timestamp := r.Header.Get("X-Sink-Timestamp")
		seconds, timeErr := strconv.ParseInt(timestamp, 10, 64)
		supplied, sigErr := hex.DecodeString(r.Header.Get("X-Sink-Signature"))
		secret := os.Getenv("GATEWAY_SINK_SECRET")
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write([]byte(timestamp + "."))
		_, _ = mac.Write(body)
		age := time.Since(time.Unix(seconds, 0))
		if secret == "" || timeErr != nil || sigErr != nil || len(supplied) != sha256.Size || !hmac.Equal(supplied, mac.Sum(nil)) || age > 300*time.Second || age < -300*time.Second {
			apiError(w, http.StatusUnauthorized, "INVALID_SIGNATURE", "signature invalid", false)
			return
		}
		var message map[string]json.RawMessage
		_ = json.Unmarshal(body, &message)
		var messageID string
		if raw := message["message_id"]; raw != nil {
			_ = json.Unmarshal(raw, &messageID)
		}
		var identity *string
		if strings.TrimSpace(messageID) != "" {
			identity = &messageID
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		if identity != nil {
			for _, receipt := range s.sinkReceipts {
				if receipt.SinkKey == parts[0] && receipt.MessageID != nil && *receipt.MessageID == messageID {
					if receipt.Issue != nil {
						jsonResponse(w, receipt.StatusCode, map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{*receipt.Issue}})
						return
					}
					jsonResponse(w, receipt.StatusCode, map[string]any{"message_id": messageID, "outcome": receipt.Outcome, "receipt_id": receipt.ReceiptID})
					return
				}
			}
		}
		issue := validateSinkMessage(message)
		id := make([]byte, 16)
		if _, err := rand.Read(id); err != nil {
			http.Error(w, "sink unavailable", http.StatusInternalServerError)
			return
		}
		receipt := sinkReceipt{ReceiptID: hex.EncodeToString(id), SinkKey: parts[0], MessageID: identity, ReceivedAt: time.Now().UTC().Format(time.RFC3339Nano), Outcome: "ACCEPTED", StatusCode: http.StatusAccepted}
		if issue != nil {
			receipt.Outcome, receipt.StatusCode, receipt.Issue = "REJECTED", http.StatusUnprocessableEntity, issue
		}
		s.sinkReceipts = append(s.sinkReceipts, receipt)
		s.saveLocked()
		if issue != nil {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{*issue}})
			return
		}
		jsonResponse(w, http.StatusAccepted, map[string]any{"message_id": messageID, "outcome": receipt.Outcome, "receipt_id": receipt.ReceiptID})
	})
}

func validateSinkMessage(message map[string]json.RawMessage) *importIssue {
	for _, name := range []string{"message_id", "export_entity", "generated_at"} {
		raw, present := message[name]
		if !present {
			return &importIssue{Field: "/" + name, Code: "REQUIRED"}
		}
		var value string
		if json.Unmarshal(raw, &value) != nil || strings.TrimSpace(value) == "" {
			return &importIssue{Field: "/" + name, Code: "INVALID_FORMAT"}
		}
		if name == "export_entity" && value != "accounts" && value != "audit-events" {
			return &importIssue{Field: "/" + name, Code: "INVALID_VALUE"}
		}
		if name == "generated_at" {
			if _, err := time.Parse(time.RFC3339, value); err != nil {
				return &importIssue{Field: "/" + name, Code: "INVALID_FORMAT"}
			}
		}
	}
	raw, present := message["row_count"]
	if !present {
		return &importIssue{Field: "/row_count", Code: "REQUIRED"}
	}
	var count int
	if json.Unmarshal(raw, &count) != nil || count < 0 {
		return &importIssue{Field: "/row_count", Code: "INVALID_FORMAT"}
	}
	return nil
}
