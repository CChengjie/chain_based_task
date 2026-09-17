package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerDATA) }

func registerDATA(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/export/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		jsonResponse(w, 200, map[string]any{"items": []any{}, "next_page_token": ""})
	})
	mux.HandleFunc("/api/v1/civicworks/assign", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var in map[string]any
		if json.NewDecoder(r.Body).Decode(&in) != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		jsonResponse(w, 201, map[string]string{"status": "ASSIGNED", "work_order_id": "WO-" + anyString(in["request_id"])})
	})
}

func anyString(v any) string {
	if x, ok := v.(string); ok {
		return x
	}
	return ""
}
