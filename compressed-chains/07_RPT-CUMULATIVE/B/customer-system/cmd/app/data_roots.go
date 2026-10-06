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
			"openapi":    "3.0.3",
			"info":       map[string]string{"title": "City311 API", "version": "2026.5"},
			"components": map[string]any{"securitySchemes": map[string]any{"sessionCookie": map[string]string{"type": "apiKey", "in": "cookie", "name": "city311_session"}, "integrationBearer": map[string]string{"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}}},
			"paths": map[string]any{
				"/api/gateway/models":         map[string]any{"get": dataDocumentedOperation("Read model catalogue", "sessionCookie", "200")},
				"/api/gateway/routes":         map[string]any{"get": dataDocumentedOperation("Read route catalogue", "sessionCookie", "200")},
				"/api/compose/applications":   map[string]any{"get": dataDocumentedOperation("Read visible applications", "sessionCookie", "200")},
				"/api/compose/namespaces":     map[string]any{"get": dataDocumentedOperation("Read namespaces", "sessionCookie", "200"), "post": dataDocumentedOperation("Create namespace", "sessionCookie", "201")},
				"/api/v1/export/accounts":     map[string]any{"get": dataDocumentedOperation("Export accounts", "integrationBearer", "200")},
				"/api/v1/export/audit-events": map[string]any{"get": dataDocumentedOperation("Export domain events", "integrationBearer", "200")},
				"/api/docs":                   map[string]any{"get": map[string]any{"summary": "Read API documentation", "security": []any{}, "responses": map[string]any{"200": map[string]string{"description": "API documentation"}}}},
				"/api/v1/session":             map[string]any{"get": map[string]any{"summary": "Read session projection", "security": []any{}, "responses": map[string]any{"200": map[string]string{"description": "Current session or public visitor"}}}},
			},
		})
	})
}

func dataDocumentedOperation(summary, scheme, success string) map[string]any {
	return map[string]any{"summary": summary, "security": []any{map[string]any{scheme: []string{}}}, "responses": map[string]any{success: map[string]string{"description": "Successful operation"}, "401": map[string]string{"description": "Authentication required"}, "403": map[string]string{"description": "Insufficient authority"}}}
}
