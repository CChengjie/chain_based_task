package main

import (
	"encoding/json"
	"net/http"
)

func init() { registrations = append(registrations, registerFIN) }
func registerFIN(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/final/smoke", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPost)
			return
		}
		var in map[string]any
		if json.NewDecoder(r.Body).Decode(&in) != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		jsonResponse(w, 200, map[string]any{"status": "ok", "checks": []string{"request", "automation", "report"}})
	})
}
