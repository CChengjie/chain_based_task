package main

import (
	_ "embed"
	"encoding/json"
	"net/http"
)

//go:embed public-api.generated.json
var finPublicAPIBytes []byte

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
		var document any
		if json.Unmarshal(finPublicAPIBytes, &document) != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "generated public definition unavailable", false)
			return
		}
		jsonResponse(w, http.StatusOK, document)
	})
}

func dataDocumentedOperation(summary, scheme, success string) map[string]any {
	return map[string]any{"summary": summary, "security": []any{map[string]any{scheme: []string{}}}, "responses": map[string]any{success: map[string]string{"description": "Successful operation"}, "401": map[string]string{"description": "Authentication required"}, "403": map[string]string{"description": "Insufficient authority"}}}
}
