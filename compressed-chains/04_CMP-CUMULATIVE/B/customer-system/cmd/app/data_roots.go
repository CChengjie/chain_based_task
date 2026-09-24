package main

import "net/http"

func init() { registrations = append(registrations, registerDATARoots) }

func registerDATARoots(_ *state, mux *http.ServeMux) {
	// DATA work-order 8.3: these exact served roots must not fall through to
	// the inherited /api/ unknown-route handler. A root is not itself an API.
	protectedRoot := func(w http.ResponseWriter, _ *http.Request) {
		apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
	}
	mux.HandleFunc("/api/v1", protectedRoot)
	mux.HandleFunc("/api/gateway", protectedRoot)
	mux.HandleFunc("/api/docs", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{
			"openapi": "3.0.3",
			"info":    map[string]string{"title": "City311 API", "version": "2026.5"},
			"paths": map[string]any{
				"/api/docs":       map[string]any{"get": map[string]any{"summary": "Read API documentation", "security": []any{}, "responses": map[string]any{"200": map[string]string{"description": "API documentation"}}}},
				"/api/v1/session": map[string]any{"get": map[string]any{"summary": "Read session projection", "security": []any{}, "responses": map[string]any{"200": map[string]string{"description": "Current session or public visitor"}}}},
			},
		})
	})
}
