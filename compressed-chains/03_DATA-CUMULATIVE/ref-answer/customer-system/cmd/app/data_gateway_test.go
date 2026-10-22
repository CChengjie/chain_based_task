package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strconv"
	"strings"
	"testing"
	"time"
)

func gatewayTestState(t *testing.T) *state {
	t.Helper()
	t.Setenv("APP_BASE_URL", "https://city.example/")
	t.Setenv("SESSION_SECRET", "gateway-test-secret-is-not-a-product-default")
	s := &state{}
	s.ensureState()
	s.users["resident@example.test"] = user{ID: "resident-id", Email: "resident@example.test", Active: true, ActorType: "constituent"}
	s.sessions["session-a"] = "resident@example.test"
	s.sessions["session-b"] = "resident@example.test"
	now := time.Now()
	s.sessionTimes["session-a"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	s.sessionTimes["session-b"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	return s
}

func TestDATAGatewayRejectsCrossSessionAndMissingCSRFBeforeHandler(t *testing.T) {
	s := gatewayTestState(t)
	for _, token := range []string{"", "wrong", dataCSRFToken("session-b")} {
		called := false
		h := dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { called = true }))
		r := httptest.NewRequest("PATCH", "/api/v1/account/profile", strings.NewReader(`{"display_name":"Changed"}`))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session-a"})
		r.Header.Set("X-CSRF-Token", token)
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if called || w.Code != 401 {
			t.Fatalf("invalid CSRF reached handler: called=%v status=%d", called, w.Code)
		}
	}
}

func TestDATAGatewayCSRFValidAndRevoked(t *testing.T) {
	s := gatewayTestState(t)
	called := 0
	h := dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		called++
		jsonResponse(w, 200, map[string]any{"ok": true})
	}))
	request := func() *httptest.ResponseRecorder {
		r := httptest.NewRequest("PATCH", "/api/v1/account/profile", strings.NewReader(`{}`))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session-a"})
		r.Header.Set("X-CSRF-Token", dataCSRFToken("session-a"))
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
	if w := request(); w.Code != 200 || called != 1 {
		t.Fatalf("valid CSRF rejected: %d", w.Code)
	}
	delete(s.sessions, "session-a")
	if w := request(); w.Code != 401 || called != 1 {
		t.Fatalf("revoked session accepted: %d", w.Code)
	}
}

func TestDATAGatewayOriginBeforeAnonymousCredentialHandlers(t *testing.T) {
	s := gatewayTestState(t)
	paths := []string{"/api/v1/session", "/api/v1/auth/login", "/api/v1/accounts", "/api/v1/auth/password-reset/request", "/api/v1/auth/password-reset/confirm", "/api/v1/auth/account-link/confirm", "/api/v1/auth/account-link/decline"}
	for _, path := range paths {
		for _, origin := range []string{"", "https://foreign.example", "https://city.example.evil"} {
			called := false
			h := dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { called = true }))
			r := httptest.NewRequest("POST", path, strings.NewReader(`{}`))
			r.Header.Set("Origin", origin)
			w := httptest.NewRecorder()
			h.ServeHTTP(w, r)
			if called || w.Code != 403 {
				t.Fatalf("%s origin=%q called=%v status=%d", path, origin, called, w.Code)
			}
		}
	}
}

func TestDATAGatewayCallbackExemptionAndPreflight(t *testing.T) {
	s := gatewayTestState(t)
	called := 0
	h := dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { called++; w.WriteHeader(204) }))
	r := httptest.NewRequest("POST", "/api/v1/auth/saml/callback", strings.NewReader("SAMLResponse=invalid"))
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session-a"})
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	if called != 1 || w.Code != 204 {
		t.Fatalf("SAML callback did not reach its correlation validator: %d", w.Code)
	}
	for _, origin := range []string{"https://city.example", "https://elsewhere.example"} {
		r = httptest.NewRequest("OPTIONS", "/api/v1/account/profile", nil)
		r.Header.Set("Origin", origin)
		r.Header.Set("Access-Control-Request-Method", "PATCH")
		w = httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if called != 1 {
			t.Fatal("preflight reached product mutation handler")
		}
		if origin == "https://city.example" && w.Header().Get("Access-Control-Allow-Origin") != origin {
			t.Fatal("allowed origin was not admitted")
		}
		if origin != "https://city.example" && w.Header().Get("Access-Control-Allow-Origin") != "" {
			t.Fatal("foreign origin admitted")
		}
	}
}

func TestDATAGatewayTypedErrorsAndBodyFieldOrder(t *testing.T) {
	s := gatewayTestState(t)
	h := dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "errors": []map[string]string{{"field": "email", "code": "READ_ONLY"}, {"field": "display_name", "code": "INVALID_VALUE"}}})
	}))
	r := httptest.NewRequest("POST", "/api/v1/accounts", strings.NewReader(`{"display_name":4,"email":false}`))
	r.Header.Set("Content-Type", "application/json")
	r.Header.Set("Origin", "https://city.example")
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	var body struct {
		Errors []map[string]string `json:"errors"`
	}
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	if len(body.Errors) != 2 || body.Errors[0]["field"] != "/display_name" || body.Errors[1]["field"] != "/email" || body.Errors[1]["code"] != "INVALID_VALUE" {
		t.Fatalf("incorrect ordered pointers: %s", w.Body.String())
	}
	for _, code := range []int{500, 502, 504} {
		h = dataGateway(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			jsonResponse(w, code, map[string]string{"error": "OPERATION_FAILED"})
		}))
		w = httptest.NewRecorder()
		h.ServeHTTP(w, httptest.NewRequest("GET", "/api/v1/anything", nil))
		var response map[string]any
		_ = json.Unmarshal(w.Body.Bytes(), &response)
		if _, exists := response["error"]; exists {
			t.Fatalf("transport failure carries City error: %d %s", code, w.Body.String())
		}
	}
}

func TestDATARegistryAndDocumentationCoverRealRegistrations(t *testing.T) {
	s := gatewayTestState(t)
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	first, err := json.Marshal(mux.documentation())
	if err != nil {
		t.Fatal(err)
	}
	second, _ := json.Marshal(mux.documentation())
	if string(first) != string(second) {
		t.Fatal("documentation is not deterministic")
	}
	for _, path := range []string{"/api/v1/session", "/api/gateway/models", "/api/gateway/routes", "/api/gateway/events", "/api/docs", "/api/v1/admin/content/{key}/publish"} {
		if !strings.Contains(string(first), path) {
			t.Errorf("registered operation missing from docs: %s", path)
		}
	}
	defer func() {
		if recover() == nil {
			t.Error("unclassified registration was silently omitted from docs")
		}
	}()
	mux.HandleFunc("/api/v1/unclassified-new-operation", func(http.ResponseWriter, *http.Request) {})
}

func TestDATADocumentationMatchesPublicResponseStatuses(t *testing.T) {
	s := gatewayTestState(t)
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	paths := mux.documentation()["paths"].(map[string]any)
	for _, path := range []string{"/api/v1/runtime/error", "/api/v1/runtime/config/check", "/api/v1/system/info", "/api/v1/session", "/api/docs"} {
		w := httptest.NewRecorder()
		dataGateway(s, mux).ServeHTTP(w, httptest.NewRequest("GET", path, nil))
		operation := paths[path].(map[string]any)["get"].(map[string]any)
		responses := operation["responses"].(map[string]any)
		if _, exists := responses[strconv.Itoa(w.Code)]; !exists {
			t.Errorf("%s actual HTTP %d absent from generated documentation", path, w.Code)
		}
	}
}

func TestDATADocumentationDescribesListAndPublicationRepresentations(t *testing.T) {
	s := gatewayTestState(t)
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	paths := mux.documentation()["paths"].(map[string]any)
	properties := func(path, method string) map[string]any {
		operation := paths[path].(map[string]any)[method].(map[string]any)
		response := operation["responses"].(map[string]any)["200"].(map[string]any)
		return response["content"].(map[string]any)["application/json"].(map[string]any)["schema"].(map[string]any)["properties"].(map[string]any)
	}
	for _, path := range []string{"/api/v1/staff/audit-events", "/api/v1/admin/integration-clients", "/api/v1/admin/imports", "/api/gateway/sink/{sink_key}/messages", "/api/gateway/events"} {
		props := properties(path, "get")
		for _, field := range []string{"items", "next_page_token", "total_count", "applied_filters", "sort"} {
			if _, ok := props[field]; !ok {
				t.Errorf("%s documentation omits list field %s", path, field)
			}
		}
	}
	for _, base := range []string{"/api/v1/admin/branding", "/api/v1/admin/content/{key}", "/api/v1/admin/help/{key}"} {
		if _, ok := properties(base+"/preview", "post")["preview_version"]; !ok {
			t.Errorf("%s preview documentation omits preview_version", base)
		}
		for _, action := range []string{"publish", "rollback"} {
			if _, ok := properties(base+"/"+action, "post")["published"]; !ok {
				t.Errorf("%s %s documentation omits published state", base, action)
			}
		}
	}
}

func assertDATAResponseDocumented(t *testing.T, s *state, mux *productMux, method, path string) {
	t.Helper()
	s.users["docs-admin@example.test"] = user{ID: "docs-admin", Email: "docs-admin@example.test", Active: true, Roles: []string{"platform_administrator"}}
	s.sessions["docs-session"] = "docs-admin@example.test"
	s.sessionTimes["docs-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	r := httptest.NewRequest(method, path, nil)
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "docs-session"})
	r.Header.Set("X-CSRF-Token", dataCSRFToken("docs-session"))
	w := httptest.NewRecorder()
	dataGateway(s, productRoutes(s, mux)).ServeHTTP(w, r)
	operation := mux.documentation()["paths"].(map[string]any)[path].(map[string]any)[strings.ToLower(method)].(map[string]any)
	response, ok := operation["responses"].(map[string]any)[strconv.Itoa(w.Code)].(map[string]any)
	if !ok {
		t.Errorf("%s %s: actual status %d is absent from documentation", method, path, w.Code)
		return
	}
	properties := response["content"].(map[string]any)["application/json"].(map[string]any)["schema"].(map[string]any)["properties"].(map[string]any)
	var body map[string]any
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil {
		t.Fatal(err)
	}
	for field, value := range body {
		definition, exists := properties[field].(map[string]any)
		if !exists {
			t.Errorf("%s %s: actual response field %s is absent from documentation", method, path, field)
			continue
		}
		kind := definition["type"]
		switch value.(type) {
		case string:
			if kind != "string" {
				t.Errorf("%s field %s: actual string, documented %v", path, field, kind)
			}
		case float64:
			if kind != "number" && kind != "integer" {
				t.Errorf("%s field %s: actual number, documented %v", path, field, kind)
			}
		case bool:
			if kind != "boolean" {
				t.Errorf("%s field %s: actual boolean, documented %v", path, field, kind)
			}
		}
	}
}

func TestDATADocumentationDescribesActualLegacyResponses(t *testing.T) {
	s := gatewayTestState(t)
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	for _, path := range []string{"/api/v1/runtime/config/check", "/api/v1/system/info", "/api/v1/locale/message", "/api/v1/locale/catalogue", "/api/v1/public/vocabularies"} {
		assertDATAResponseDocumented(t, s, mux, http.MethodGet, path)
	}
	assertDATAResponseDocumented(t, s, mux, http.MethodPost, "/api/v1/build/codegen")
	assertDATAResponseDocumented(t, s, mux, http.MethodPost, "/api/v1/runtime/sentinel")
}

func TestDATADocumentationDescribesActualDatabaseResponses(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	for _, path := range []string{"/healthz", "/readyz"} {
		assertDATAResponseDocumented(t, s, mux, http.MethodGet, path)
	}
	assertDATAResponseDocumented(t, s, mux, http.MethodGet, "/api/v1/runtime/sentinel/status")
	for _, path := range []string{"/api/v1/runtime/sentinel", "/api/v1/store/migrations", "/api/v1/store/transaction", "/api/v1/store/transaction/fail"} {
		assertDATAResponseDocumented(t, s, mux, http.MethodPost, path)
	}
	assertDATAResponseDocumented(t, s, mux, http.MethodGet, "/api/v1/runtime/sentinel/status")
}

func TestDATADocumentationDescribesAlternateMedia(t *testing.T) {
	s := gatewayTestState(t)
	s.users["report@example.test"] = user{ID: "report-user", Email: "report@example.test", Active: true, ActorType: "staff", Roles: []string{"service_agent"}}
	s.sessions["report-session"] = "report@example.test"
	s.sessionTimes["report-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.roles["report@example.test"] = map[string]bool{"system.reports.read": true}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	operation := mux.documentation()["paths"].(map[string]any)["/api/v1/system/reports"].(map[string]any)["get"].(map[string]any)
	content := operation["responses"].(map[string]any)["200"].(map[string]any)["content"].(map[string]any)
	for _, query := range []string{"", "?format=csv"} {
		r := httptest.NewRequest("GET", "/api/v1/system/reports"+query, nil)
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "report-session"})
		w := httptest.NewRecorder()
		dataGateway(s, productRoutes(s, mux)).ServeHTTP(w, r)
		if w.Code != 200 {
			t.Fatal("report fixture failed", w.Code, w.Body.String())
		}
		media := strings.Split(w.Header().Get("Content-Type"), ";")[0]
		declaration, exists := content[media].(map[string]any)
		if !exists {
			t.Errorf("actual report response %s is undocumented", media)
			continue
		}
		var actual any = w.Body.String()
		if media == "application/json" {
			if err := json.Unmarshal(w.Body.Bytes(), &actual); err != nil {
				t.Fatal(err)
			}
		}
		assertDATAActualJSONSchema(t, declaration["schema"].(map[string]any), actual)
	}
}

func TestDATADocumentationDescribesSessionMutationRejection(t *testing.T) {
	s := gatewayTestState(t)
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	handler := dataGateway(s, productRoutes(s, mux))
	for _, op := range mux.sortedOperations() {
		if !dataServedRoot(op.Path) || (op.Method != "POST" && op.Method != "PUT" && op.Method != "PATCH" && op.Method != "DELETE") || op.Path == "/api/v1/auth/saml/callback" || op.Path == "/api/v1/auth/oidc/callback" || op.Authentication == "bearer" {
			continue
		}
		t.Run(op.Method+" "+op.Path, func(t *testing.T) {
			r := httptest.NewRequest(op.Method, op.Path, nil)
			r.AddCookie(&http.Cookie{Name: "city311_session", Value: "session-a"})
			w := httptest.NewRecorder()
			handler.ServeHTTP(w, r)
			if w.Code != 401 {
				t.Fatal("missing session CSRF was not rejected", w.Code)
			}
			if !dataContainsStatus(op.Statuses, w.Code) {
				t.Error("actual missing-CSRF response status is undocumented", w.Code)
			}
		})
	}
}
