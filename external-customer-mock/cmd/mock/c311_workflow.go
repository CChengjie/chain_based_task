package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"os"
	"strings"
	"sync"
	"time"
)

// This independent namespace preserves the historical workflow fixture while
// supplying the annex client-credentials, scope and natural 60-second lifetime.
func registerC311Workflow(s *state, mux *http.ServeMux) {
	type capability struct {
		scope   string
		expires time.Time
	}
	var mu sync.Mutex
	tokens := map[string]capability{}
	replies := map[string]map[string]any{}
	mux.HandleFunc("/c311/workflow/oauth/token", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.unavailable(w, "workflow") {
			return
		}
		if r.ParseForm() != nil || r.Form.Get("grant_type") != "client_credentials" {
			errorOut(w, 422, "VALIDATION_ERROR", "client_credentials required", false)
			return
		}
		id, secret := os.Getenv("C311_WORKFLOW_CLIENT_ID"), os.Getenv("C311_WORKFLOW_CLIENT_SECRET")
		if id == "" || secret == "" || r.Form.Get("client_id") != id || r.Form.Get("client_secret") != secret {
			errorOut(w, 401, "INVALID_CLIENT", "client credential rejected", false)
			return
		}
		scope := r.Form.Get("scope")
		if scope != "" && scope != "workflow.execute" {
			errorOut(w, 403, "INSUFFICIENT_SCOPE", "requested scope unavailable", false)
			return
		}
		var b [32]byte
		if _, err := rand.Read(b[:]); err != nil {
			errorOut(w, 503, "TEMPORARILY_UNAVAILABLE", "token unavailable", true)
			return
		}
		token := hex.EncodeToString(b[:])
		mu.Lock()
		tokens[token] = capability{scope, time.Now().Add(60 * time.Second)}
		mu.Unlock()
		jsonOut(w, 200, map[string]any{"access_token": token, "token_type": "Bearer", "expires_in": 60, "scope": scope})
	})
	mux.HandleFunc("/c311/workflow/api/v1/actions", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if s.unavailable(w, "workflow") {
			return
		}
		token := strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")
		mu.Lock()
		cap, ok := tokens[token]
		mu.Unlock()
		if !ok || !time.Now().Before(cap.expires) {
			errorOut(w, 401, "INVALID_TOKEN", "token invalid or expired", false)
			return
		}
		if cap.scope != "workflow.execute" {
			errorOut(w, 403, "INSUFFICIENT_SCOPE", "workflow.execute required", false)
			return
		}
		key := r.Header.Get("Idempotency-Key")
		var body map[string]any
		if key == "" || json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20)).Decode(&body) != nil || body == nil {
			errorOut(w, 422, "VALIDATION_ERROR", "valid action and idempotency key required", false)
			return
		}
		action, actionOK := body["action"].(string)
		requestID, requestOK := body["request_id"].(string)
		_, payloadOK := body["payload"].(map[string]any)
		if !actionOK || strings.TrimSpace(action) == "" || !requestOK || strings.TrimSpace(requestID) == "" || !payloadOK {
			errorOut(w, 422, "VALIDATION_ERROR", "action, request_id and payload required", false)
			return
		}
		mu.Lock()
		defer mu.Unlock()
		if reply, ok := replies[key]; ok {
			jsonOut(w, 202, reply)
			return
		}
		var b [16]byte
		if _, err := rand.Read(b[:]); err != nil {
			errorOut(w, 503, "TEMPORARILY_UNAVAILABLE", "execution unavailable", true)
			return
		}
		reply := map[string]any{"execution_id": hex.EncodeToString(b[:]), "accepted_at": time.Now().UTC().Format(time.RFC3339Nano)}
		replies[key] = reply
		jsonOut(w, 202, reply)
	})
}
