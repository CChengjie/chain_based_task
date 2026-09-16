package main

import (
	"encoding/json"
	"net/http"
	"strings"
)

type cmpRequest struct { ID string `json:"id"`; Number string `json:"request_number"`; Status string `json:"status"`; Channel string `json:"channel"`; Origin string `json:"origin"` }

func init() { registrations = append(registrations, registerCMP) }

func registerCMP(s *state, mux *http.ServeMux) {
	requests := map[string]cmpRequest{}
	fields := map[string]map[string]any{}
	mux.HandleFunc("/api/v1/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet { out := make([]cmpRequest, 0, len(requests)); for _, v := range requests { out = append(out, v) }; jsonResponse(w, 200, map[string]any{"requests": out}); return }
		if !requireMethod(w, r, http.MethodPost) { return }
		var in map[string]any; if json.NewDecoder(r.Body).Decode(&in) != nil { jsonResponse(w, 422, map[string]string{"error":"VALIDATION_ERROR"}); return }
		key := r.Header.Get("Idempotency-Key"); if key == "" { jsonResponse(w, 422, map[string]string{"error":"VALIDATION_ERROR"}); return }
		if old, ok := requests[key]; ok { jsonResponse(w, 200, old); return }
		item := cmpRequest{ID: key, Number: "SR-" + key, Status: "NEW", Channel: "web", Origin: "public"}; requests[key] = item
		jsonResponse(w, 201, item)
	})
	mux.HandleFunc("/api/v1/custom-fields", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet { jsonResponse(w, 200, map[string]any{"fields": fields}); return }
		if !requireMethod(w, r, http.MethodPost) { return }
		var f map[string]any; if json.NewDecoder(r.Body).Decode(&f) != nil || strings.TrimSpace(anyString(f["name"])) == "" { jsonResponse(w, 422, map[string]string{"error":"VALIDATION_ERROR"}); return }
		name := anyString(f["name"]); fields[name] = f; jsonResponse(w, 201, f)
	})
}

func anyString(v any) string { if x, ok := v.(string); ok { return x }; return "" }
