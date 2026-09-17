package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"os"
	"strconv"
)

var civicWorksEvents = map[string]bool{}
var civicWorksVersions = map[string]int{}

func init() { registrations = append(registrations, registerCivicWorksCallback) }

func registerCivicWorksCallback(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/civicworks/callback", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 1<<20))
		if err != nil {
			jsonResponse(w, http.StatusBadRequest, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		secret := os.Getenv("CIVICWORKS_WEBHOOK_SECRET")
		if secret == "" {
			jsonResponse(w, http.StatusServiceUnavailable, map[string]string{"error": "CALLBACK_NOT_CONFIGURED"})
			return
		}
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write(body)
		expected := "sha256=" + hex.EncodeToString(mac.Sum(nil))
		if !hmac.Equal([]byte(r.Header.Get("X-CivicWorks-Signature")), []byte(expected)) {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		var event struct {
			EventID      string `json:"event_id"`
			WorkOrderID  string `json:"work_order_id"`
			SourceCaseID string `json:"source_case_id"`
			Status       string `json:"status"`
			Version      int    `json:"version"`
		}
		if json.Unmarshal(body, &event) != nil || event.EventID == "" || event.SourceCaseID == "" || event.Version < 1 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		if headerID := r.Header.Get("X-CivicWorks-Event-Id"); headerID != "" && headerID != event.EventID {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		c311Mu.Lock()
		defer c311Mu.Unlock()
		if civicWorksEvents[event.EventID] {
			jsonResponse(w, http.StatusOK, map[string]string{"status": "duplicate", "event_id": event.EventID})
			return
		}
		if event.Version <= civicWorksVersions[event.SourceCaseID] {
			jsonResponse(w, http.StatusConflict, map[string]string{"error": "STALE_EVENT_VERSION"})
			return
		}
		request, ok := c311Requests[event.SourceCaseID]
		if !ok {
			jsonResponse(w, http.StatusNotFound, map[string]string{"error": "SERVICE_REQUEST_NOT_FOUND"})
			return
		}
		request.Status = event.Status
		c311Requests[event.SourceCaseID] = request
		civicWorksEvents[event.EventID] = true
		civicWorksVersions[event.SourceCaseID] = event.Version
		jsonResponse(w, http.StatusOK, map[string]string{"status": "accepted", "event_id": event.EventID, "version": strconv.Itoa(event.Version)})
	})
}
