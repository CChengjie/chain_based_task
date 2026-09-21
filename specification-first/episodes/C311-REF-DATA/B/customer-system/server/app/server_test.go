package app

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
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
