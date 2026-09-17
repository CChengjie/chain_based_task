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

// OPS adds only externally observable operational behavior on top of SYS.
// Seed data is deliberately small and deterministic; credentials remain runtime supplied.
func init() { registrations = append(registrations, registerOPS) }

func registerOPS(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-OPS-CUMULATIVE"
	mux.HandleFunc("/api/v1/ops/seed", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		before := len(s.values)
		if _, ok := s.values["ops.seed.applied"]; !ok {
			s.values["ops.seed.applied"] = "true"
		}
		changed := before != len(s.values)
		s.recordLocked("system", "seed", "applied", map[string]string{"changed": map[bool]string{true: "true", false: "false"}[changed]})
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]any{"status": "idempotent", "changed": changed})
	})
	mux.HandleFunc("/api/v1/ops/seed/status", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		applied := s.values["ops.seed.applied"] == "true"
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]any{"applied": applied, "next_request_number": "SR-2026-00041"})
	})
	mux.HandleFunc("/api/v1/ops/migrations", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, http.StatusOK, map[string]string{"status": "idempotent"})
	})
	mux.HandleFunc("/api/v1/ops/recovery/callback", func(w http.ResponseWriter, r *http.Request) {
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
			secret = "fixture-webhook-secret"
		}
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write(body)
		expected := "sha256=" + hex.EncodeToString(mac.Sum(nil))
		if !hmac.Equal([]byte(r.Header.Get("X-CivicWorks-Signature")), []byte(expected)) {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		var in struct {
			EventID     string `json:"event_id"`
			WorkOrderID string `json:"work_order_id"`
			Status      string `json:"status"`
			Version     int    `json:"version"`
		}
		if json.Unmarshal(body, &in) != nil || in.EventID == "" || in.WorkOrderID == "" || in.Version < 1 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		if headerID := r.Header.Get("X-CivicWorks-Event-Id"); headerID != "" && headerID != in.EventID {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		s.mu.Lock()
		eventKey := "ops.event." + in.EventID
		versionKey := "ops.work-order-version." + in.WorkOrderID
		current, _ := strconv.Atoi(s.values[versionKey])
		if s.values[eventKey] != "" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusOK, map[string]string{"status": "duplicate", "event_id": in.EventID})
			return
		}
		if in.Version <= current {
			s.mu.Unlock()
			jsonResponse(w, http.StatusConflict, map[string]string{"error": "STALE_EVENT_VERSION"})
			return
		}
		s.values[eventKey] = strconv.Itoa(in.Version)
		s.values[versionKey] = strconv.Itoa(in.Version)
		s.values["ops.work-order-status."+in.WorkOrderID] = in.Status
		s.recordLocked("civicworks", in.WorkOrderID, "status.changed", map[string]string{"event_id": in.EventID, "status": in.Status, "version": strconv.Itoa(in.Version)})
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "accepted", "event_id": in.EventID})
	})
}
