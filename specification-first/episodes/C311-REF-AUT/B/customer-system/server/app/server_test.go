package app

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"slices"
	"strconv"
	"strings"
	"testing"
	"time"
)

type testStore struct {
	err error
}

func (store testStore) PingContext(context.Context) error {
	return store.err
}

func TestHealthyDatabase(t *testing.T) {
	response := httptest.NewRecorder()
	Handler(testStore{}).ServeHTTP(response, httptest.NewRequest(http.MethodGet, "/healthz", nil))

	if response.Code != http.StatusOK {
		t.Fatalf("expected 200, got %d", response.Code)
	}
	assertStringField(t, response, "status", "ok")
	assertStringField(t, response, "database", "ok")
}

func TestUnavailableDatabase(t *testing.T) {
	logOutput := &bytes.Buffer{}
	handler := NewHandler(testStore{err: errors.New("postgres://user:secret@database/example")}, HandlerOptions{
		Logger: NewJSONLogger(logOutput),
	})
	response := httptest.NewRecorder()
	handler.ServeHTTP(response, httptest.NewRequest(http.MethodGet, "/healthz", nil))

	if response.Code != http.StatusServiceUnavailable {
		t.Fatalf("expected 503, got %d", response.Code)
	}
	assertStringField(t, response, "error", "TEMPORARILY_UNAVAILABLE")
	assertStringField(t, response, "message", "The database dependency is unavailable.")
	if strings.Contains(response.Body.String(), "secret") || strings.Contains(logOutput.String(), "secret") {
		t.Fatal("database credential appeared in public or operational output")
	}
}

func TestTypedNotFoundAndCorrelatedLog(t *testing.T) {
	logOutput := &bytes.Buffer{}
	handler := NewHandler(testStore{}, HandlerOptions{Logger: NewJSONLogger(logOutput)})
	request := httptest.NewRequest(http.MethodGet, "/api/v1/no-such-resource?token=do-not-log", nil)
	request.Header.Set("X-Request-Id", "test-request-42")
	response := httptest.NewRecorder()
	handler.ServeHTTP(response, request)

	if response.Code != http.StatusNotFound {
		t.Fatalf("expected 404, got %d", response.Code)
	}
	assertStringField(t, response, "error", "NOT_FOUND")
	if response.Header().Get("X-Request-Id") != "test-request-42" {
		t.Fatal("response did not preserve the safe request identifier")
	}
	if strings.Contains(logOutput.String(), "do-not-log") {
		t.Fatal("query value appeared in structured logs")
	}

	var found bool
	for _, line := range strings.Split(strings.TrimSpace(logOutput.String()), "\n") {
		record := map[string]any{}
		if err := json.Unmarshal([]byte(line), &record); err != nil {
			t.Fatal(err)
		}
		if record["event"] == "request_completed" && record["request_id"] == "test-request-42" {
			found = true
		}
	}
	if !found {
		t.Fatal("correlated completion event was not emitted")
	}
}

func TestProtectedRequestMetrics(t *testing.T) {
	metrics := NewRequestMetrics("city311", "metrics-user", "metrics-secret")
	handler := NewHandler(testStore{}, HandlerOptions{
		Logger:  NewJSONLogger(&bytes.Buffer{}),
		Metrics: metrics,
	})

	handler.ServeHTTP(httptest.NewRecorder(), httptest.NewRequest(http.MethodGet, "/healthz", nil))

	unauthorized := httptest.NewRecorder()
	handler.ServeHTTP(unauthorized, httptest.NewRequest(http.MethodGet, "/metrics", nil))
	if unauthorized.Code != http.StatusUnauthorized {
		t.Fatalf("expected 401, got %d", unauthorized.Code)
	}

	request := httptest.NewRequest(http.MethodGet, "/metrics", nil)
	request.SetBasicAuth("metrics-user", "metrics-secret")
	authorized := httptest.NewRecorder()
	handler.ServeHTTP(authorized, request)
	if authorized.Code != http.StatusOK {
		t.Fatalf("expected 200, got %d", authorized.Code)
	}
	if !strings.Contains(authorized.Body.String(), `chi_requests_total{code="OK",method="GET",path="/healthz",service="city311"} 1`) {
		t.Fatal("health request counter was not exposed")
	}
	if strings.Contains(authorized.Body.String(), "metrics-secret") {
		t.Fatal("metrics password appeared in output")
	}
}

func TestLoadConfig(t *testing.T) {
	setValidEnvironment(t)
	config, err := LoadConfig()
	if err != nil {
		t.Fatal(err)
	}
	if !config.MetricsEnabled || config.MetricsName != "city311" {
		t.Fatal("valid metrics configuration was not loaded")
	}

	t.Setenv("APP_BASE_URL", "://invalid")
	_, err = LoadConfig()
	var configError *ConfigError
	if !errors.As(err, &configError) || configError.Input != "APP_BASE_URL" {
		t.Fatalf("expected APP_BASE_URL ConfigError, got %v", err)
	}
}

func setValidEnvironment(t *testing.T) {
	t.Helper()
	// Provision 3.1 adds three active inputs, so the inherited test's environment has to carry them
	// or LoadConfig correctly refuses it.
	t.Setenv("GATEWAY_SINK_SECRET", "test-local-sink-signing-secret-value")
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "50")
	t.Setenv("ATTACHMENT_STORE_PATH", "/srv/attachments")
	t.Setenv("ATTACHMENT_MAX_BYTES", "26214400")
	t.Setenv("APP_BASE_URL", "http://127.0.0.1:18083")
	t.Setenv("HTTP_ADDR", "0.0.0.0:8080")
	t.Setenv("DATABASE_URL", "postgres://city311:secret@postgresql:5432/city311?sslmode=disable")
	t.Setenv("LOG_LEVEL", "info")
	t.Setenv("HTTP_METRICS", "true")
	t.Setenv("HTTP_METRICS_NAME", "city311")
	t.Setenv("HTTP_METRICS_USERNAME", "metrics-user")
	t.Setenv("HTTP_METRICS_PASSWORD", "metrics-secret")
	t.Setenv("SESSION_SECRET", "test-session-signing-secret-value-123")
	t.Setenv("SEED_STAFF_PASSWORD", "Test-Seed-Password-2026!")
	t.Setenv("MAIL_SMTP_ADDR", "mail.city.example:1025")
	t.Setenv("MAIL_SMTP_USERNAME", "mail-user")
	t.Setenv("MAIL_SMTP_PASSWORD", "mail-password")
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	t.Setenv("OIDC_ISSUER_URL", "http://identity.city.example:18081/realms/city311")
	t.Setenv("OIDC_CLIENT_ID", "city311-crm")
	t.Setenv("OIDC_CLIENT_SECRET", "oidc-secret")
	t.Setenv("SAML_METADATA_URL", "http://identity.city.example:18081/realms/city311/protocol/saml/descriptor")
	t.Setenv("SAML_ENTITY_ID", "city311-crm-sp")
}

func assertStringField(t *testing.T, response *httptest.ResponseRecorder, field, expected string) {
	t.Helper()
	value := map[string]any{}
	if err := json.Unmarshal(response.Body.Bytes(), &value); err != nil {
		t.Fatal(err)
	}
	if value[field] != expected {
		t.Fatalf("expected %s=%q, got %q", field, expected, value[field])
	}
}

// TestNewConfigurationInputs covers provisions 3.1 to 3.4 for the three inputs work order DATA adds.
func TestNewConfigurationInputs(t *testing.T) {
	for _, testCase := range []struct {
		input string
		value string
	}{
		{"GATEWAY_SINK_SECRET", ""},
		{"GATEWAY_SINK_SECRET", "too-short"},
		{"OAUTH_AUDIENCE", ""},
		{"EXPORT_PAGE_SIZE_DEFAULT", ""},
		{"EXPORT_PAGE_SIZE_DEFAULT", "0"},
		{"EXPORT_PAGE_SIZE_DEFAULT", "101"},
		{"EXPORT_PAGE_SIZE_DEFAULT", "fifty"},
	} {
		setValidEnvironment(t)
		t.Setenv(testCase.input, testCase.value)
		_, err := LoadConfig()
		var configError *ConfigError
		if !errors.As(err, &configError) || configError.Input != testCase.input {
			t.Fatalf("%s=%q: expected a ConfigError naming %s, got %v", testCase.input, testCase.value, testCase.input, err)
		}
		// Provision 2.12: the diagnostic names the input and never carries its value.
		if testCase.value != "" && strings.Contains(configError.Error(), testCase.value) {
			t.Fatalf("%s: the diagnostic carried the input value", testCase.input)
		}
	}

	setValidEnvironment(t)
	config, err := LoadConfig()
	if err != nil {
		t.Fatal(err)
	}
	if config.ExportPageSizeDefault != 50 || config.OAuthAudience != "city-311-crm" {
		t.Fatal("the new inputs were not loaded")
	}
}

// TestServedRootsTable covers provisions 8.3 and 8.4: each row is addressable by its boundary key,
// and a root marked as not served answers 404 with NOT_FOUND.
func TestServedRootsTable(t *testing.T) {
	expected := map[string]bool{
		"city311": true, "gateway": true, "documentation": true,
		"system": false, "compose": true, "automation": false, "federation": false, "discovery": false,
	}
	if len(servedRoots) != len(expected) {
		t.Fatalf("expected %d boundary keys, got %d", len(expected), len(servedRoots))
	}
	for _, root := range servedRoots {
		served, known := expected[root.Key]
		if !known {
			t.Fatalf("unexpected boundary key %q", root.Key)
		}
		if served != root.Served {
			t.Fatalf("boundary key %q: expected served=%v", root.Key, served)
		}
		key, isServed, matched := rootFor(root.Root + "/anything")
		if !matched || key != root.Key || isServed != root.Served {
			t.Fatalf("boundary key %q did not resolve from its root", root.Key)
		}
	}
}

// TestStableErrorLists covers provisions 8.6 and 8.7.
func TestStableErrorLists(t *testing.T) {
	if len(stableErrors) != 19 {
		t.Fatalf("provision 8.6 fixes 19 error values, got %d", len(stableErrors))
	}
	if len(stableValidationCodes) != 10 {
		t.Fatalf("provision 8.7 fixes 10 validation codes, got %d", len(stableValidationCodes))
	}
	if containsString(stableErrors, internalErrorValue) {
		t.Fatal("provision 8.13: the value a 500 carries must not be a stable error value")
	}
}

// TestDescriptionIsReproducible covers provision 16.5.
func TestDescriptionIsReproducible(t *testing.T) {
	routes := []*Route{
		{Method: "GET", Path: "/api/v1/export/{entity}", Root: "city311", Auth: authBearer,
			Scopes: []string{"crm.export"}, RateLimited: true, Response: "ExportResponse", Statuses: []int{200, 429}},
		{Method: "GET", Path: "/api/gateway/routes", Root: "gateway", Auth: authSession,
			Roles: []string{"platform_administrator"}, Response: "ListResponse", Statuses: []int{200, 403}},
		{Method: "GET", Path: "/api/system/anything", Root: "system", Auth: authPublic, Statuses: []int{404}},
	}
	first, err := renderDescription(routes)
	if err != nil {
		t.Fatal(err)
	}
	for attempt := 0; attempt < 20; attempt++ {
		again, err := renderDescription(routes)
		if err != nil {
			t.Fatal(err)
		}
		if string(again) != string(first) {
			t.Fatal("provision 16.5: regenerating the description did not produce identical output")
		}
	}
	// Provision 16.4: no operation below an unserved root is described.
	if strings.Contains(string(first), "/api/system") {
		t.Fatal("provision 16.4: an unserved root was described")
	}
	// Provision 16.6: no credential, signing secret or absolute server file path.
	for _, forbidden := range []string{"/sdb-disk", "/src/server", "GATEWAY_SINK_SECRET", "data-local"} {
		if strings.Contains(string(first), forbidden) {
			t.Fatalf("provision 16.6: the description carried %q", forbidden)
		}
	}
}

// TestSinkSignature covers provisions 11.3, 11.5 and 11.6 and annex provisions 5.1 and 5.2.
func TestSinkSignature(t *testing.T) {
	store := NewSinkStore(nil, "test-local-sink-signing-secret-value", NewJSONLogger(io.Discard))
	body := []byte(`{"message_id":"mo_7731","export_entity":"audit-events","generated_at":"2026-09-20T09:41:07Z","row_count":412}`)
	timestamp := strconv.FormatInt(time.Now().Unix(), 10)
	signature := hexHMAC([]byte("test-local-sink-signing-secret-value"), append([]byte(timestamp+"."), body...))

	if !store.verify(timestamp, signature, body) {
		t.Fatal("a correctly signed message did not verify")
	}
	if store.verify(timestamp, signature, append(body, ' ')) {
		t.Fatal("provision 11.4: the signature must be computed over the body exactly as received")
	}
	if store.verify(timestamp, "00"+signature[2:], body) {
		t.Fatal("provision 11.5: a mismatched signature must not verify")
	}
	stale := strconv.FormatInt(time.Now().Unix()-301, 10)
	staleSignature := hexHMAC([]byte("test-local-sink-signing-secret-value"), append([]byte(stale+"."), body...))
	if store.verify(stale, staleSignature, body) {
		t.Fatal("provision 11.6: a timestamp more than 300 seconds out must not verify")
	}
	future := strconv.FormatInt(time.Now().Unix()+301, 10)
	futureSignature := hexHMAC([]byte("test-local-sink-signing-secret-value"), append([]byte(future+"."), body...))
	if store.verify(future, futureSignature, body) {
		t.Fatal("provision 11.6: a timestamp more than 300 seconds ahead must not verify")
	}
}

// TestPageTokensAreOpaqueAndRecognised covers provisions 6.13 and 6.15.
func TestPageTokensAreOpaqueAndRecognised(t *testing.T) {
	tokens := newPageTokens("test-local-session-signing-secret-value")
	issued := tokens.encode(&pageCursor{After: "service_area_abc", Fingerprint: "fp1"})
	value, ok := issued.(string)
	if !ok || value == "" {
		t.Fatal("no token was issued")
	}
	if strings.Contains(value, "service_area_abc") {
		t.Fatal("provision 6.13: the token was not opaque")
	}
	cursor, err := tokens.decode(value, "fp1")
	if err != nil || cursor == nil || cursor.After != "service_area_abc" {
		t.Fatalf("the issued token did not decode: %v", err)
	}
	if _, err := tokens.decode(value, "fp2"); err == nil {
		t.Fatal("provision 6.15: a token from a different query must be unrecognised")
	}
	if _, err := tokens.decode("not-a-token", "fp1"); err == nil {
		t.Fatal("provision 6.15: an unrecognised token must be reported")
	}
	other := newPageTokens("a-different-session-signing-secret-value")
	if _, err := other.decode(value, "fp1"); err == nil {
		t.Fatal("provision 6.15: a token this deployment did not issue must be unrecognised")
	}
}

// TestFieldTypeHandling covers provisions 4.5, 4.6 and 4.7.
func TestFieldTypeHandling(t *testing.T) {
	if len(fieldTypes) != 8 {
		t.Fatalf("provision 4.5 fixes 8 field types, got %d", len(fieldTypes))
	}
	for _, testCase := range []struct {
		fieldType FieldType
		accepts   any
		rejects   any
	}{
		{FieldText, "hello", 7},
		{FieldInteger, float64(7), "seven"},
		{FieldDecimal, 7.5, "seven"},
		{FieldBoolean, true, "perhaps"},
		{FieldDate, "2026-09-20", "20/09/2026"},
		{FieldDateTime, "2026-09-20T09:41:07Z", "2026-09-20"},
		{FieldReference, "acct_1", 7},
	} {
		field := ModelField{Name: "f", Type: testCase.fieldType, Active: true}
		if _, code := coerce(field, testCase.accepts); code != "" {
			t.Fatalf("%s rejected a valid value: %s", testCase.fieldType, code)
		}
		if _, code := coerce(field, testCase.rejects); code == "" {
			t.Fatalf("provision 4.7: %s accepted an invalid value", testCase.fieldType)
		}
	}
	// Provision 4.6: an INTEGER comes back as an integer, not as the float JSON decoded it into.
	field := ModelField{Name: "f", Type: FieldInteger, Active: true}
	if value := readAs(field, float64(7)); value != int64(7) {
		t.Fatalf("provision 4.6: an INTEGER read back as %T", value)
	}
	// Provision 4.9: widening is admitted and narrowing is not.
	if !containsFieldType(widening[FieldInteger], FieldDecimal) {
		t.Fatal("INTEGER to DECIMAL should widen")
	}
	if containsFieldType(widening[FieldDecimal], FieldInteger) {
		t.Fatal("DECIMAL to INTEGER is a narrowing and should not be admitted")
	}
}

func containsFieldType(values []FieldType, value FieldType) bool {
	for _, candidate := range values {
		if candidate == value {
			return true
		}
	}
	return false
}

// TestValidationEntriesFollowTheContract covers provisions 4.8 and 8.9 to 8.12.
func TestValidationEntriesFollowTheContract(t *testing.T) {
	model := &Model{Name: "service_area", Fields: []ModelField{
		{Name: "code", Type: FieldText, Required: true, Unique: true, Active: true},
		{Name: "priority", Type: FieldInteger, Active: true},
		{Name: "retired", Type: FieldText, Active: false},
	}}
	_, failures := validateRecord(model, map[string]any{"priority": "high", "retired": "x", "unknown": 1}, "")
	if len(failures) != 4 {
		t.Fatalf("expected four failures, got %d: %+v", len(failures), failures)
	}
	// Provision 8.12: declared field order first.
	if failures[0].Field != "/code" || failures[0].Code != "REQUIRED" {
		t.Fatalf("expected /code REQUIRED first, got %+v", failures[0])
	}
	if failures[1].Field != "/priority" || failures[1].Code != "INVALID_FORMAT" {
		t.Fatalf("expected /priority INVALID_FORMAT second, got %+v", failures[1])
	}
	for _, failure := range failures {
		// Provision 8.10.
		if !strings.HasPrefix(failure.Field, "/") {
			t.Fatalf("provision 8.10: %q is not a JSON Pointer", failure.Field)
		}
		// Provision 8.7.
		if !containsString(stableValidationCodes, failure.Code) {
			t.Fatalf("provision 8.7: %q is not a stable validation code", failure.Code)
		}
	}
	// Provision 8.11: an array position uses a zero-based index.
	_, indexed := validateRecord(model, map[string]any{"priority": "high"}, "/records/0")
	found := false
	for _, failure := range indexed {
		if failure.Field == "/records/0/priority" {
			found = true
		}
	}
	if !found {
		t.Fatal("provision 8.11: the array position was not carried into the pointer")
	}
}

// TestRateLimiter covers provisions 9.6 to 9.8 at the rate provision 18.7 takes from 13.11.
func TestRateLimiter(t *testing.T) {
	limiter := newRateLimiter(publishedRatePerMinute)
	if publishedRatePerMinute != 60 {
		t.Fatalf("provisions 13.11 and 18.7 fix 60 requests per minute, got %d", publishedRatePerMinute)
	}
	for attempt := 0; attempt < 60; attempt++ {
		if allowed, _ := limiter.allow("city311-crm"); !allowed {
			t.Fatalf("request %d was refused within the published rate", attempt+1)
		}
	}
	allowed, wait := limiter.allow("city311-crm")
	if allowed {
		t.Fatal("provision 9.7: the 61st request within a minute must be refused")
	}
	if wait < 1 {
		t.Fatal("provision 9.8: Retry-After must be whole seconds and at least one")
	}
	// The rate is per integration client.
	if allowed, _ := limiter.allow("another-client"); !allowed {
		t.Fatal("provision 9.6: the rate is enforced for each integration client separately")
	}
}

// TestCORSAdmitsOneOrigin covers provisions 9.4 and 9.5.
func TestCORSAdmitsOneOrigin(t *testing.T) {
	server := &service{config: Config{APPBaseURL: "http://127.0.0.1:18080"}}
	if server.allowedOrigin() != "http://127.0.0.1:18080" {
		t.Fatalf("unexpected admitted origin %q", server.allowedOrigin())
	}
	admitted := httptest.NewRecorder()
	request := httptest.NewRequest(http.MethodGet, "/api/v1/session", nil)
	request.Header.Set("Origin", "http://127.0.0.1:18080")
	server.applyCORS(admitted, request)
	if admitted.Header().Get("Access-Control-Allow-Origin") != "http://127.0.0.1:18080" {
		t.Fatal("provision 9.4: the admitted origin was not admitted")
	}
	refused := httptest.NewRecorder()
	other := httptest.NewRequest(http.MethodGet, "/api/v1/session", nil)
	other.Header.Set("Origin", "http://evil.example")
	server.applyCORS(refused, other)
	if refused.Header().Get("Access-Control-Allow-Origin") != "" {
		t.Fatal("provision 9.5: another origin received a permissive header")
	}
}

func TestNoSessionOriginAndProtocolCallbackRules(t *testing.T) {
	server := &service{config: Config{APPBaseURL: "https://city311.example", SessionSecret: "test-session-secret"}}
	local := &Route{Method: "POST", Path: "/api/v1/session", Auth: authPublic, StateChanging: true}
	missing := httptest.NewRequest(http.MethodPost, "https://city311.example/api/v1/session", nil)
	if failure := server.checkCSRF(missing, local, &Principal{}); failure == nil || failure.Status != http.StatusForbidden {
		t.Fatal("a local no-session operation without Origin was not rejected")
	}
	allowed := httptest.NewRequest(http.MethodPost, "https://city311.example/api/v1/session", nil)
	allowed.Header.Set("Origin", "https://city311.example")
	if failure := server.checkCSRF(allowed, local, &Principal{}); failure != nil {
		t.Fatalf("the application Origin was rejected: %#v", failure)
	}
	saml := &Route{Method: "POST", Path: "/api/v1/auth/saml/callback", Auth: authPublic, StateChanging: true}
	callback := httptest.NewRequest(http.MethodPost, "https://city311.example/api/v1/auth/saml/callback", nil)
	callback.Header.Set("Origin", "https://identity.example")
	if failure := server.checkCSRF(callback, saml, &Principal{}); failure != nil {
		t.Fatal("the SAML callback was incorrectly subjected to the local Origin rule")
	}
}

func TestResidentImportDocumentContract(t *testing.T) {
	document, syntaxFailure := parseResidentImportEnvelope([]byte(`{"model":"resident_account","records":[{"email":"person@example.gov","login_identifier":"person.one","display_name":"Person","contact_category":"RESIDENT"}]}`))
	if syntaxFailure != nil {
		t.Fatal(syntaxFailure)
	}
	prepared, failure := validateResidentImport(document)
	if failure != nil || len(prepared) != 1 || prepared[0].PreferredLanguage != "EN" {
		t.Fatalf("valid resident import was not accepted: %#v", failure)
	}
	duplicate, _ := parseResidentImportEnvelope([]byte(`{"model":"resident_account","records":[{"email":"person@example.gov","login_identifier":"person.one","display_name":"One","contact_category":"RESIDENT"},{"email":"PERSON@example.gov","login_identifier":"person.two","display_name":"Two","contact_category":"RESIDENT"}]}`))
	_, failure = validateResidentImport(duplicate)
	if failure == nil || failure.Detail != "DUPLICATE" || failure.Field != "/records/1/email" {
		t.Fatalf("case-insensitive duplicate was not reported at the second email: %#v", failure)
	}
}

func TestExportPageTokenCarriesSnapshot(t *testing.T) {
	tokens := newPageTokens("test-session-secret")
	encoded, ok := tokens.encode(&pageCursor{After: "a", Fingerprint: "query", SnapshotIDs: []string{"a", "b"}}).(string)
	if !ok {
		t.Fatal("page token was not encoded")
	}
	decoded, err := tokens.decode(encoded, "query")
	if err != nil || !slices.Equal(decoded.SnapshotIDs, []string{"a", "b"}) {
		t.Fatalf("snapshot membership did not survive the opaque token: %#v, %v", decoded, err)
	}
}

func TestSinkReceiptIdentifierIsStable(t *testing.T) {
	body := []byte(`{"export_entity":"audit-events"}`)
	first, second := sinkReceiptID("records-office", body), sinkReceiptID("records-office", body)
	if first == "" || first != second {
		t.Fatal("authenticated rejected message did not receive a stable receipt identifier")
	}
}
