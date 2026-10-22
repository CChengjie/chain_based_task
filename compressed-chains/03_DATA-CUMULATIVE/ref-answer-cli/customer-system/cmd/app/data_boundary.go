package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"github.com/coreos/go-oidc/v3/oidc"
	"io"
	"net/http"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

func (s *state) receiveSink(w http.ResponseWriter, r *http.Request, key string) {
	if key != "records-office" {
		apiError(w, 404, "NOT_FOUND", "sink not found", false)
		return
	}
	body, e := io.ReadAll(r.Body)
	timestamp := r.Header.Get("X-Sink-Timestamp")
	n, err := strconv.ParseInt(timestamp, 10, 64)
	signature, decodeErr := hex.DecodeString(r.Header.Get("X-Sink-Signature"))
	h := hmac.New(sha256.New, []byte(os.Getenv("GATEWAY_SINK_SECRET")))
	h.Write([]byte(timestamp + "."))
	h.Write(body)
	delta := time.Now().Unix() - n
	if e != nil || err != nil || decodeErr != nil || delta > 300 || delta < -300 || !hmac.Equal(signature, h.Sum(nil)) {
		apiError(w, 401, "INVALID_SIGNATURE", "invalid signature", false)
		return
	}
	var doc object
	err = json.Unmarshal(body, &doc)
	var message any
	if id, ok := doc["message_id"].(string); ok && id != "" {
		message = id
	}
	if message != nil {
		for _, receipt := range s.data.Receipts {
			if receipt["message_id"] == message {
				jsonResponse(w, number(receipt["http_status"]), receipt["response"])
				return
			}
		}
	}
	receipt := object{"receipt_id": opaqueID(), "message_id": message, "received_at": nowUTC(), "outcome": "ACCEPTED", "http_status": 202}
	response := object{"message_id": message}
	status := 202
	invalidField := ""
	invalidCode := "INVALID_FORMAT"
	if err != nil || doc == nil {
		invalidField = "/"
	} else {
		for _, field := range []string{"message_id", "export_entity", "generated_at", "row_count"} {
			v, exists := doc[field]
			if !exists {
				invalidField = "/" + field
				invalidCode = "REQUIRED"
				break
			}
			valid := false
			switch field {
			case "message_id", "export_entity":
				str, ok := v.(string)
				valid = ok && str != ""
			case "generated_at":
				valid = validTyped("DATETIME", v)
			case "row_count":
				valid = validTyped("INTEGER", v) && number(v) >= 0
			}
			if !valid {
				invalidField = "/" + field
				break
			}
		}
	}
	if invalidField != "" {
		status = 422
		receipt["outcome"] = "REJECTED"
		response = object{"error": "VALIDATION_ERROR", "message": "invalid sink message", "retryable": false, "errors": []object{{"field": invalidField, "code": invalidCode}}}
	}
	receipt["http_status"] = status
	receipt["response"] = response
	s.data.Receipts = append(s.data.Receipts, receipt)
	jsonResponse(w, status, response)
}
func receiptPublic(v object) object {
	return object{"receipt_id": v["receipt_id"], "message_id": v["message_id"], "received_at": v["received_at"], "outcome": v["outcome"]}
}
func (s *state) bearer(w http.ResponseWriter, r *http.Request) (string, bool) {
	header := r.Header.Get("Authorization")
	if !strings.HasPrefix(header, "Bearer ") {
		apiError(w, 401, "UNAUTHENTICATED", "bearer token required", false)
		return "", false
	}
	ctx, cancel := s.operationContext()
	defer cancel()
	provider, e := oidc.NewProvider(ctx, os.Getenv("OIDC_ISSUER_URL"))
	if e != nil {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identity dependency unavailable", true)
		return "", false
	}
	token, e := provider.Verifier(&oidc.Config{ClientID: os.Getenv("OAUTH_AUDIENCE")}).Verify(ctx, strings.TrimPrefix(header, "Bearer "))
	if e != nil {
		apiError(w, 401, "INVALID_TOKEN", "invalid token", false)
		return "", false
	}
	var claims struct {
		Client string `json:"azp"`
		Scope  string `json:"scope"`
	}
	if token.Claims(&claims) != nil {
		apiError(w, 401, "INVALID_TOKEN", "invalid token", false)
		return "", false
	}
	client, exists := s.data.Clients[claims.Client]
	if !exists || client["active"] != true {
		apiError(w, 401, "INVALID_CLIENT", "invalid client", false)
		return "", false
	}
	grants := []string{}
	b, _ := json.Marshal(client["scopes"])
	_ = json.Unmarshal(b, &grants)
	if !intersect([]string{"crm.export"}, strings.Fields(claims.Scope)) || !intersect([]string{"crm.export"}, grants) {
		apiError(w, 403, "INSUFFICIENT_SCOPE", "scope required", false)
		return "", false
	}
	// A rolling window, shared by all tokens for this registered client.
	key := "data-rate/" + claims.Client
	var calls []int64
	_ = json.Unmarshal([]byte(s.values[key]), &calls)
	now := time.Now().UnixNano()
	kept := []int64{}
	for _, at := range calls {
		if now-at < int64(time.Minute) {
			kept = append(kept, at)
		}
	}
	if len(kept) >= 60 {
		retry := (int64(time.Minute) - (now - kept[0]) + int64(time.Second) - 1) / int64(time.Second)
		w.Header().Set("Retry-After", strconv.FormatInt(retry, 10))
		apiError(w, 429, "RATE_LIMITED", "request rate exceeded", true)
		return "", false
	}
	kept = append(kept, now)
	encoded, _ := json.Marshal(kept)
	s.values[key] = string(encoded)
	return claims.Client, true
}
func (s *state) exportPage(w http.ResponseWriter, r *http.Request, entity, actor string) {
	if entity != "accounts" && entity != "audit-events" {
		apiError(w, 404, "NOT_FOUND", "entity not found", false)
		return
	}
	def, _ := strconv.Atoi(os.Getenv("EXPORT_PAGE_SIZE_DEFAULT"))
	if def < 1 {
		def = 50
	}
	size, ok := pageSize(w, r, def)
	if !ok {
		return
	}
	since := r.URL.Query().Get("updated_since")
	var instant time.Time
	if _, exists := r.URL.Query()["updated_since"]; exists {
		var e error
		instant, e = time.Parse(time.RFC3339Nano, since)
		if e != nil {
			apiError(w, 422, "INVALID_FILTER", "invalid updated_since", false)
			return
		}
	}
	binding := digest([]any{entity, actor, since})
	cursor := dataCursor{Binding: binding, Generated: nowUTC(), Items: []object{}}
	token := r.URL.Query().Get("page_token")
	if token != "" {
		var exists bool
		cursor, exists = s.data.Cursors[token]
		if !exists || cursor.Binding != binding {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
			return
		}
	} else {
		if entity == "accounts" {
			for _, u := range s.users {
				v := accountExport(u)
				at, _ := time.Parse(time.RFC3339Nano, fmt.Sprint(v["updated_at"]))
				if !at.Before(instant) {
					cursor.Items = append(cursor.Items, v)
				}
			}
		} else {
			for _, e := range s.audit {
				at, _ := time.Parse(time.RFC3339Nano, e.Time)
				if !at.Before(instant) {
					cursor.Items = append(cursor.Items, auditExport(e))
				}
			}
		}
		id := "account_id"
		if entity == "audit-events" {
			id = "event_id"
		}
		sort.Slice(cursor.Items, func(i, j int) bool { return fmt.Sprint(cursor.Items[i][id]) < fmt.Sprint(cursor.Items[j][id]) })
		b, _ := json.Marshal(cursor.Items)
		_ = json.Unmarshal(b, &cursor.Items)
	}
	end := cursor.Offset + size
	if end > len(cursor.Items) {
		end = len(cursor.Items)
	}
	items := cursor.Items[cursor.Offset:end]
	var next any
	if end < len(cursor.Items) {
		cursor.Offset = end
		next = opaqueID()
		s.data.Cursors[next.(string)] = cursor
	}
	s.recordLocked("", entity, "export.created", map[string]string{"client": actor, "entity": entity, "updated_since": since, "row_count": strconv.Itoa(len(items))})
	e := &s.audit[len(s.audit)-1]
	e.ActorType = "integration_client"
	e.Actor = actor
	jsonResponse(w, 200, object{"items": items, "next_page_token": next, "generated_at": cursor.Generated})
}
