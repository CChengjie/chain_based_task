package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"net/url"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

// Every mounted handler enters the same registry. A new registration without an
// operation declaration is rejected at construction, rather than omitted from
// the route inventory and generated documentation.
type routeRegistrar interface {
	HandleFunc(string, func(http.ResponseWriter, *http.Request))
}
type productMux struct {
	mux        *http.ServeMux
	operations []dataOperation
}
type dataOperation struct {
	Method             string                    `json:"method"`
	Path               string                    `json:"path"`
	Authentication     string                    `json:"authentication"`
	RateLimited        bool                      `json:"rate_limited"`
	Request            map[string]any            `json:"request"`
	Response           map[string]any            `json:"response"`
	RequestMediaType   string                    `json:"request_media_type,omitempty"`
	ResponseMediaType  string                    `json:"response_media_type,omitempty"`
	AlternateResponses map[string]map[string]any `json:"alternate_responses,omitempty"`
	Statuses           []int                     `json:"status_codes"`
}

func newProductMux(s *state) *productMux {
	m := &productMux{mux: http.NewServeMux()}
	content := func(w http.ResponseWriter, r *http.Request) {
		if !handleSYSContent(w, r, s) {
			apiError(w, 404, "NOT_FOUND", "route not found", false)
		}
	}
	for _, path := range []string{"/api/v1/public/branding", "/api/v1/public/content/", "/api/v1/admin/branding", "/api/v1/admin/branding/", "/api/v1/admin/content", "/api/v1/admin/content/", "/api/v1/admin/help/"} {
		m.HandleFunc(path, content)
	}
	m.HandleFunc("/api/gateway/routes", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		_, ok := dataAdminLocked(w, r, s)
		s.mu.Unlock()
		if !ok {
			return
		}
		rows := []map[string]any{}
		for _, op := range m.sortedOperations() {
			rows = append(rows, map[string]any{"method": op.Method, "path": op.Path, "authentication": op.Authentication, "rate_limited": op.RateLimited})
		}
		jsonResponse(w, 200, map[string]any{"routes": rows})
	})
	m.HandleFunc("/api/docs", func(w http.ResponseWriter, r *http.Request) { jsonResponse(w, 200, m.documentation()) })
	return m
}

func (m *productMux) HandleFunc(pattern string, handler func(http.ResponseWriter, *http.Request)) {
	operations, known := dataRouteDeclarations(pattern)
	if !known {
		panic("product route has no operation declaration: " + pattern)
	}
	m.operations = append(m.operations, operations...)
	m.mux.HandleFunc(pattern, handler)
}
func (m *productMux) sortedOperations() []dataOperation {
	rows := append([]dataOperation{}, m.operations...)
	sort.Slice(rows, func(i, j int) bool {
		if rows[i].Path == rows[j].Path {
			return rows[i].Method < rows[j].Method
		}
		return rows[i].Path < rows[j].Path
	})
	return rows
}
func routeMatches(pattern, path string) bool {
	a, b := strings.Split(strings.Trim(pattern, "/"), "/"), strings.Split(strings.Trim(path, "/"), "/")
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if strings.HasPrefix(a[i], "{") && strings.HasSuffix(a[i], "}") {
			if b[i] == "" {
				return false
			}
			continue
		}
		if a[i] != b[i] {
			return false
		}
	}
	return true
}
func (m *productMux) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	handler, pattern := m.mux.Handler(r)
	if pattern == "" || pattern == "/api/" {
		r.Pattern = "unmatched"
		apiError(w, 404, "NOT_FOUND", "route not found", false)
		return
	}
	operations, _ := dataRouteDeclarations(pattern)
	for _, op := range operations {
		if op.Method == r.Method && routeMatches(op.Path, r.URL.Path) {
			r.Pattern = op.Path
			handler.ServeHTTP(w, r)
			return
		}
	}
	r.Pattern = boundedPath(pattern)
	apiError(w, 404, "NOT_FOUND", "operation not found", false)
}
func (m *productMux) documentation() map[string]any {
	paths := map[string]any{}
	for _, op := range m.sortedOperations() {
		entry, ok := paths[op.Path].(map[string]any)
		if !ok {
			entry = map[string]any{}
			paths[op.Path] = entry
		}
		security := []map[string]any{}
		switch op.Authentication {
		case "session", "administrator", "staff":
			security = append(security, map[string]any{"sessionCookie": []string{}})
		case "bearer":
			security = append(security, map[string]any{"integrationBearer": []string{"crm.export"}})
		case "signature":
			security = append(security, map[string]any{"sinkSignature": []string{}})
		case "basic":
			security = append(security, map[string]any{"metricsBasic": []string{}})
		}
		responses := map[string]any{}
		for _, status := range op.Statuses {
			schema := op.Response
			media := op.ResponseMediaType
			if media == "" {
				media = "application/json"
			}
			if status >= 400 {
				schema = dataErrorSchema()
				media = "application/json"
			}
			content := map[string]any{media: map[string]any{"schema": schema}}
			if status < 400 {
				for alternate, representation := range op.AlternateResponses {
					content[alternate] = map[string]any{"schema": representation}
				}
			}
			responses[strconv.Itoa(status)] = map[string]any{"description": http.StatusText(status), "content": content}
		}
		definition := map[string]any{"security": security, "x-authentication": op.Authentication, "x-rate-limited": op.RateLimited, "responses": responses}
		if op.Request != nil {
			media := op.RequestMediaType
			if media == "" {
				media = "application/json"
			}
			definition["requestBody"] = map[string]any{"content": map[string]any{media: map[string]any{"schema": op.Request}}}
		}
		parameters := []map[string]any{}
		for _, segment := range strings.Split(op.Path, "/") {
			if strings.HasPrefix(segment, "{") && strings.HasSuffix(segment, "}") {
				parameters = append(parameters, map[string]any{"name": strings.Trim(segment, "{}"), "in": "path", "required": true, "schema": map[string]string{"type": "string"}})
			}
		}
		if dataDocumentedList(op.Path) {
			for _, name := range []string{"page_size", "page_token", "sort", "filter"} {
				parameters = append(parameters, map[string]any{"name": name, "in": "query", "schema": map[string]string{"type": "string"}})
			}
		}
		if op.Path == "/api/v1/export/{entity}" {
			for _, name := range []string{"page_size", "page_token", "updated_since"} {
				parameters = append(parameters, map[string]any{"name": name, "in": "query", "schema": map[string]string{"type": "string"}})
			}
		}
		mutation := op.Method == "POST" || op.Method == "PATCH" || op.Method == "PUT" || op.Method == "DELETE"
		if dataServedRoot(op.Path) && mutation && op.Path != "/api/v1/auth/saml/callback" && op.Path != "/api/v1/auth/oidc/callback" && op.Authentication != "bearer" {
			parameters = append(parameters, map[string]any{"name": "X-CSRF-Token", "in": "header", "description": "Required for requests carrying a valid session; obtain the session-bound token from GET /api/v1/session.", "schema": map[string]string{"type": "string"}})
		}
		if dataAnonymousOriginRequired(op.Method, op.Path) {
			parameters = append(parameters, map[string]any{"name": "Origin", "in": "header", "description": "Anonymous requests require the configured application origin.", "schema": map[string]string{"type": "string"}})
		}
		if op.Authentication == "signature" {
			parameters = append(parameters,
				map[string]any{"name": "X-Sink-Timestamp", "in": "header", "required": true, "description": "Unix seconds within 300 seconds of server time.", "schema": map[string]string{"type": "string"}},
				map[string]any{"name": "X-Sink-Signature", "in": "header", "required": true, "description": "Hex HMAC-SHA256 over the timestamp, a period, and the original request bytes.", "schema": map[string]string{"type": "string"}})
		}
		if op.Path == "/api/v1/staff/mail" && op.Method == "POST" {
			parameters = append(parameters, map[string]any{"name": "Idempotency-Key", "in": "header", "required": true, "schema": map[string]string{"type": "string"}})
		}
		queryFields := []string{}
		switch op.Path {
		case "/api/v1/auth/oidc/callback":
			queryFields = []string{"state", "code"}
		case "/api/v1/locale/message", "/api/v1/system/labels":
			queryFields = []string{"locale"}
		case "/api/v1/system/settings":
			if op.Method == "GET" {
				queryFields = []string{"key"}
			}
		case "/api/v1/system/expressions/evaluate":
			queryFields = []string{"expression"}
		case "/api/v1/system/reports":
			queryFields = []string{"format"}
		case "/api/v1/public/content/{content_key}", "/api/v1/public/help/{help_key}", "/api/v1/public/vocabularies":
			queryFields = []string{"language"}
		}
		for _, name := range queryFields {
			parameters = append(parameters, map[string]any{"name": name, "in": "query", "schema": map[string]string{"type": "string"}})
		}
		if dataContainsStatus(op.Statuses, 428) {
			required, description := true, "Quoted current resource version."
			if op.Path == "/api/v1/system/calendar/import" {
				required, description = false, "Required when the submitted UID identifies an existing reminder; quoted current reminder version."
			}
			if op.Path == "/api/v1/preferences/language" {
				required, description = false, "Required for a signed-in account preference change; quoted current account version. Anonymous cookie preference needs no resource version."
			}
			parameters = append(parameters, map[string]any{"name": "If-Match", "in": "header", "required": required, "description": description, "schema": map[string]string{"type": "string"}})
		}
		if len(parameters) > 0 {
			definition["parameters"] = parameters
		}
		entry[strings.ToLower(op.Method)] = definition
	}
	return map[string]any{"openapi": "3.0.3", "info": map[string]string{"title": "City311 DATA public API", "version": "2026.5"}, "paths": paths,
		"components": map[string]any{"securitySchemes": map[string]any{"sessionCookie": map[string]string{"type": "apiKey", "in": "cookie", "name": "city311_session"}, "integrationBearer": map[string]string{"type": "http", "scheme": "bearer"}, "sinkSignature": map[string]string{"type": "apiKey", "in": "header", "name": "X-Sink-Signature"}, "metricsBasic": map[string]string{"type": "http", "scheme": "basic"}}}}
}

func dataContainsStatus(statuses []int, status int) bool {
	for _, value := range statuses {
		if value == status {
			return true
		}
	}
	return false
}
func dataDocumentedList(path string) bool {
	switch path {
	case "/api/v1/staff/audit-events", "/api/v1/admin/integration-clients", "/api/v1/admin/imports", "/api/gateway/sink/{sink_key}/messages", "/api/gateway/events":
		return true
	}
	return false
}

func dataObjectSchema(fields string) map[string]any {
	properties := map[string]any{}
	for _, field := range strings.Fields(fields) {
		parts := strings.SplitN(field, ":", 2)
		kind := "string"
		if len(parts) == 2 {
			kind = parts[1]
		}
		definition := map[string]any{"type": kind}
		if kind == "array" {
			definition["items"] = map[string]any{}
		}
		properties[parts[0]] = definition
	}
	return map[string]any{"type": "object", "properties": properties}
}
func dataErrorSchema() map[string]any {
	schema := dataObjectSchema("error message retryable:boolean errors:array current_version:integer failing_filter:integer")
	dataSchemaProperties(schema)["errors"] = dataSchemaArray(dataValidationIssueSchema())
	return schema
}

func dataCSRFToken(session string) string {
	mac := hmac.New(sha256.New, []byte(os.Getenv("SESSION_SECRET")))
	_, _ = mac.Write([]byte("city311-csrf\x00" + session))
	return hex.EncodeToString(mac.Sum(nil))
}
func dataSessionActorLocked(s *state, r *http.Request) string {
	token := sessionToken(r)
	actor := s.sessions[token]
	lifetime, ok := s.sessionTimes[token]
	now := time.Now()
	if actor == "" || !ok || !s.users[actor].Active || lifetime.CreatedAt.IsZero() || lifetime.LastUsed.IsZero() || now.Sub(lifetime.CreatedAt) >= 8*time.Hour || now.Sub(lifetime.LastUsed) >= 30*time.Minute {
		return ""
	}
	return actor
}
func dataOrigin() string {
	u, err := url.Parse(os.Getenv("APP_BASE_URL"))
	if err != nil {
		return ""
	}
	return u.Scheme + "://" + u.Host
}
func dataServedRoot(path string) bool {
	for _, root := range []string{"/api/v1", "/api/gateway", "/api/docs"} {
		if path == root || strings.HasPrefix(path, root+"/") {
			return true
		}
	}
	return false
}
func dataAnonymousOriginRequired(method, path string) bool {
	if method != "POST" {
		return false
	}
	switch path {
	case "/api/v1/session", "/api/v1/auth/login", "/api/v1/accounts", "/api/v1/auth/password-reset/request", "/api/v1/auth/password/reset/request", "/api/v1/auth/password-reset/confirm", "/api/v1/auth/password/reset/confirm", "/api/v1/auth/account-link/confirm", "/api/v1/auth/account-link/decline":
		return true
	}
	return false
}
func dataSessionOperation(method, path string) bool {
	if strings.HasPrefix(path, "/api/v1/admin/") || strings.HasPrefix(path, "/api/v1/staff/") || strings.HasPrefix(path, "/api/v1/account/") || strings.HasPrefix(path, "/api/v1/attachments/") || strings.HasPrefix(path, "/api/v1/operations/") {
		return true
	}
	return path == "/api/gateway/models" || path == "/api/gateway/routes" || path == "/api/gateway/events" || (strings.HasPrefix(path, "/api/gateway/sink/") && strings.HasSuffix(path, "/messages")) || (path == "/api/v1/session" && method == "DELETE")
}

func dataGateway(s *state, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !dataServedRoot(r.URL.Path) {
			next.ServeHTTP(w, r)
			return
		}
		if origin := r.Header.Get("Origin"); origin != "" && origin == dataOrigin() {
			w.Header().Set("Access-Control-Allow-Origin", origin)
			w.Header().Set("Access-Control-Allow-Credentials", "true")
			w.Header().Add("Vary", "Origin")
		}
		if r.Method == "OPTIONS" {
			if r.Header.Get("Origin") != dataOrigin() {
				apiError(w, 403, "FORBIDDEN", "origin is not allowed", false)
				return
			}
			w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
			w.Header().Set("Access-Control-Allow-Headers", "Content-Type, Authorization, X-CSRF-Token, If-Match, Idempotency-Key, X-Request-Id, X-Sink-Signature, X-Sink-Timestamp")
			w.WriteHeader(http.StatusNoContent)
			return
		}
		s.mu.Lock()
		actor := dataSessionActorLocked(s, r)
		s.requestActor = actor
		s.mu.Unlock()
		if dataSessionOperation(r.Method, r.URL.Path) && actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if actor == "" && dataAnonymousOriginRequired(r.Method, r.URL.Path) && r.Header.Get("Origin") != dataOrigin() {
			apiError(w, 403, "FORBIDDEN", "origin is not allowed", false)
			return
		}
		mutation := r.Method == "POST" || r.Method == "PUT" || r.Method == "PATCH" || r.Method == "DELETE"
		callback := r.URL.Path == "/api/v1/auth/saml/callback" || r.URL.Path == "/api/v1/auth/oidc/callback"
		bearerOperation := strings.HasPrefix(r.URL.Path, "/api/v1/export/")
		if mutation && actor != "" && !callback && !bearerOperation && !hmac.Equal([]byte(r.Header.Get("X-CSRF-Token")), []byte(dataCSRFToken(sessionToken(r)))) {
			apiError(w, 401, "UNAUTHENTICATED", "valid session CSRF token required", false)
			return
		}
		var raw []byte
		if r.Body != nil && strings.Contains(strings.ToLower(r.Header.Get("Content-Type")), "application/json") {
			var err error
			raw, err = io.ReadAll(r.Body)
			if err != nil {
				apiError(w, 422, "VALIDATION_ERROR", "request could not be read", false)
				return
			}
			r.Body = io.NopCloser(bytes.NewReader(raw))
		}
		out := &bufferedResponse{header: make(http.Header)}
		next.ServeHTTP(out, r)
		if out.code == 0 {
			out.code = 200
		}
		if out.code >= 400 {
			dataNormalizeError(out, raw)
		} else if r.Method == "GET" && r.URL.Path == "/api/v1/session" && actor != "" {
			var body map[string]any
			if json.Unmarshal(out.body.Bytes(), &body) == nil && body != nil {
				body["csrf_token"] = dataCSRFToken(sessionToken(r))
				out.body.Reset()
				_ = json.NewEncoder(&out.body).Encode(body)
			}
		}
		for key, values := range out.header {
			if !strings.EqualFold(key, "Content-Length") {
				w.Header()[key] = values
			}
		}
		w.WriteHeader(out.code)
		_, _ = w.Write(out.body.Bytes())
	})
}

var dataStableErrors = strings.Fields("UNAUTHENTICATED FORBIDDEN NOT_FOUND VALIDATION_ERROR INVALID_STATUS_TRANSITION IDEMPOTENCY_CONFLICT VERSION_CONFLICT EXPECTED_VERSION_REQUIRED INVALID_FILTER INVALID_PAGE_TOKEN RATE_LIMITED INSUFFICIENT_SCOPE INVALID_CLIENT INVALID_TOKEN INVALID_SIGNATURE INVALID_RESET_TOKEN EXPIRED_RESET_TOKEN TEMPORARILY_UNAVAILABLE OPERATION_FAILED")
var dataStableValidationCodes = strings.Fields("REQUIRED INVALID_FORMAT TOO_SHORT TOO_LONG OUT_OF_RANGE INVALID_VALUE INACTIVE_VALUE TOO_MANY_ITEMS DUPLICATE CONFLICT")

func dataContains(values []string, value string) bool {
	for _, candidate := range values {
		if candidate == value {
			return true
		}
	}
	return false
}
func dataNormalizeError(out *bufferedResponse, request []byte) {
	var body map[string]any
	_ = json.Unmarshal(out.body.Bytes(), &body)
	if body == nil {
		body = map[string]any{}
	}
	if out.code == 500 || out.code == 502 || out.code == 504 {
		body = map[string]any{"message": "transport failure"}
	} else {
		code, _ := body["error"].(string)
		if !dataContains(dataStableErrors, code) {
			switch out.code {
			case 401:
				code = "UNAUTHENTICATED"
			case 403:
				code = "FORBIDDEN"
			case 404, 405:
				code = "NOT_FOUND"
			case 409:
				code = "VERSION_CONFLICT"
			case 422:
				code = "VALIDATION_ERROR"
			case 428:
				code = "EXPECTED_VERSION_REQUIRED"
			case 429:
				code = "RATE_LIMITED"
			case 503:
				code = "TEMPORARILY_UNAVAILABLE"
			default:
				code = "OPERATION_FAILED"
			}
			body["error"] = code
		}
		body["message"] = strings.ToLower(strings.ReplaceAll(code, "_", " "))
		if _, ok := body["retryable"].(bool); !ok {
			body["retryable"] = out.code == 503 || out.code == 429
		}
		if errors, ok := body["errors"].([]any); ok {
			order := dataJSONFieldOrder(request)
			for _, item := range errors {
				if issue, ok := item.(map[string]any); ok {
					field, _ := issue["field"].(string)
					if !strings.HasPrefix(field, "/") && !strings.HasPrefix(field, "?") {
						field = "/" + strings.ReplaceAll(strings.ReplaceAll(field, "~", "~0"), "/", "~1")
					}
					issue["field"] = field
					value, _ := issue["code"].(string)
					if !dataContains(dataStableValidationCodes, value) {
						issue["code"] = "INVALID_VALUE"
					}
				}
			}
			sort.SliceStable(errors, func(i, j int) bool {
				a, _ := errors[i].(map[string]any)
				b, _ := errors[j].(map[string]any)
				af, _ := a["field"].(string)
				bf, _ := b["field"].(string)
				ai, aok := order[af]
				bi, bok := order[bf]
				if aok != bok {
					return aok
				}
				if aok {
					return ai < bi
				}
				return af < bf
			})
		}
	}
	out.header.Set("Content-Type", "application/json; charset=utf-8")
	out.body.Reset()
	_ = json.NewEncoder(&out.body).Encode(body)
}
func dataJSONFieldOrder(raw []byte) map[string]int {
	order := map[string]int{}
	decoder := json.NewDecoder(bytes.NewReader(raw))
	decoder.UseNumber()
	var visit func(string) error
	visit = func(pointer string) error {
		token, err := decoder.Token()
		if err != nil {
			return err
		}
		delimiter, ok := token.(json.Delim)
		if !ok {
			return nil
		}
		switch delimiter {
		case '{':
			for decoder.More() {
				name, err := decoder.Token()
				if err != nil {
					return err
				}
				key, ok := name.(string)
				if !ok {
					return io.ErrUnexpectedEOF
				}
				path := pointer + "/" + strings.ReplaceAll(strings.ReplaceAll(key, "~", "~0"), "/", "~1")
				if _, exists := order[path]; !exists {
					order[path] = len(order)
				}
				if err := visit(path); err != nil {
					return err
				}
			}
		case '[':
			for i := 0; decoder.More(); i++ {
				path := pointer + "/" + strconv.Itoa(i)
				order[path] = len(order)
				if err := visit(path); err != nil {
					return err
				}
			}
		}
		_, err = decoder.Token()
		return err
	}
	_ = visit("")
	return order
}
