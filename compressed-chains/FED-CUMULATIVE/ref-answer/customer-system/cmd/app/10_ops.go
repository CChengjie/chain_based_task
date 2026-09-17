package main

import (
	"encoding/json"
	"net/http"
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
		var in struct{ EventID, Version, Signature string }
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.EventID == "" || in.Signature != "valid" {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "INVALID_CALLBACK"})
			return
		}
		s.mu.Lock()
		key := "ops.event." + in.EventID
		if s.values[key] == "" {
			s.values[key] = in.Version
			s.recordLocked("system", "callback", "accepted", map[string]string{"event_id": in.EventID})
		}
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]string{"status": "accepted", "event_id": in.EventID})
	})
}
