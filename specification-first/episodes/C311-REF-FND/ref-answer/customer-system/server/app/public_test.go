package app

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

type fakeHelpStore struct {
	records map[string]HelpRecord
}

func (store fakeHelpStore) Help(_ context.Context, helpKey string) (HelpRecord, bool, error) {
	record, found := store.records[helpKey]
	return record, found, nil
}

func newPublicHandler(t *testing.T, ready bool) (http.Handler, *RequestMetrics) {
	t.Helper()
	catalogue := MustEmbeddedCatalogue()
	record := HelpRecord{
		HelpKey:    "report_creation",
		ContextKey: "staff.report.create",
		Version:    1,
		UpdatedAt:  time.Date(2026, 9, 17, 12, 0, 0, 0, time.UTC),
		Content:    map[string]string{},
	}
	for language, text := range catalogue.Help[record.ContextKey] {
		record.Content[language] = text
	}
	metrics := NewRequestMetrics("city311", "metrics-user", "metrics-secret")
	handler := NewHandler(testStore{}, HandlerOptions{
		Logger:    NewJSONLogger(&bytes.Buffer{}),
		Metrics:   metrics,
		Ready:     func() bool { return ready },
		Help:      fakeHelpStore{records: map[string]HelpRecord{record.HelpKey: record}},
		Catalogue: catalogue,
	})
	return handler, metrics
}

func decode(t *testing.T, response *httptest.ResponseRecorder) map[string]any {
	t.Helper()
	value := map[string]any{}
	if err := json.Unmarshal(response.Body.Bytes(), &value); err != nil {
		t.Fatalf("invalid JSON %q: %v", response.Body.String(), err)
	}
	return value
}

func serve(handler http.Handler, method, target string, body string, cookies ...*http.Cookie) *httptest.ResponseRecorder {
	request := httptest.NewRequest(method, target, strings.NewReader(body))
	for _, cookie := range cookies {
		request.AddCookie(cookie)
	}
	response := httptest.NewRecorder()
	handler.ServeHTTP(response, request)
	return response
}

// Provision 11.8.
func TestHealthNotReadyBeforeStorePrepared(t *testing.T) {
	handler, _ := newPublicHandler(t, false)
	response := serve(handler, http.MethodGet, "/healthz", "")
	if response.Code != http.StatusServiceUnavailable {
		t.Fatalf("expected 503 before preparation, got %d", response.Code)
	}
	if decode(t, response)["error"] != "TEMPORARILY_UNAVAILABLE" {
		t.Fatal("unready health did not use the dependency-outage response")
	}
}

// Provisions 12.1, 12.3, and 12.4.
func TestEmbeddedCatalogueCoversEveryHelpItem(t *testing.T) {
	catalogue := MustEmbeddedCatalogue()
	if got := catalogue.Help["public.request.submit"]["EN"]; got != "Describe the issue, choose its type, and provide the location where City service is needed." {
		t.Fatalf("unexpected English help text %q", got)
	}
	if len(helpItems) != 8 {
		t.Fatalf("expected 8 help items, got %d", len(helpItems))
	}
}

// Provisions 12.5 through 12.7 and 12.14 through 12.18.
func TestHelpLocalisationAndFallback(t *testing.T) {
	handler, _ := newPublicHandler(t, true)

	spanish := decode(t, serve(handler, http.MethodGet, "/api/v1/public/help/report_creation?language=ES", ""))
	if spanish["language"] != "ES" || spanish["content_language"] != "ES" || !strings.HasPrefix(spanish["content"].(string), "Elija un informe") {
		t.Fatalf("Spanish help not returned: %v", spanish)
	}
	if spanish["context_key"] != "staff.report.create" || spanish["version"] != float64(1) || spanish["updated_at"] != "2026-09-17T12:00:00Z" {
		t.Fatalf("help identity fields incorrect: %v", spanish)
	}

	vietnamese := decode(t, serve(handler, http.MethodGet, "/api/v1/public/help/report_creation?language=VI", ""))
	if vietnamese["language"] != "VI" || vietnamese["content_language"] != "EN" || !strings.HasPrefix(vietnamese["content"].(string), "Choose a report") {
		t.Fatalf("missing Vietnamese text did not fall back to English: %v", vietnamese)
	}

	unsupported := decode(t, serve(handler, http.MethodGet, "/api/v1/public/help/report_creation?language=DE", ""))
	if unsupported["language"] != "EN" {
		t.Fatalf("unsupported language was not ignored: %v", unsupported)
	}

	preferred := decode(t, serve(handler, http.MethodGet, "/api/v1/public/help/report_creation", "", &http.Cookie{Name: languageCookie, Value: "ES"}))
	if preferred["language"] != "ES" {
		t.Fatalf("browser-session preference was not applied: %v", preferred)
	}

	missing := serve(handler, http.MethodGet, "/api/v1/public/help/no_such_help", "")
	if missing.Code != http.StatusNotFound || decode(t, missing)["error"] != "NOT_FOUND" {
		t.Fatalf("unknown help key did not return typed 404: %d %s", missing.Code, missing.Body.String())
	}
}

// Provisions 12.8 through 12.13.
func TestPublicVocabularies(t *testing.T) {
	handler, _ := newPublicHandler(t, true)
	body := decode(t, serve(handler, http.MethodGet, "/api/v1/public/vocabularies?language=VI", ""))
	vocabularies := body["vocabularies"].(map[string]any)
	if len(vocabularies) != len(publicVocabularies) {
		t.Fatalf("expected %d vocabularies, got %d", len(publicVocabularies), len(vocabularies))
	}
	for _, expected := range publicVocabularies {
		items := vocabularies[expected.Key].([]any)
		if len(items) != len(expected.Values) {
			t.Fatalf("%s has %d values", expected.Key, len(items))
		}
		for index, value := range expected.Values {
			if items[index].(map[string]any)["value"] != value {
				t.Fatalf("%s[%d] expected %s", expected.Key, index, value)
			}
		}
	}
	statuses := vocabularies["service_request_status"].([]any)
	draft := statuses[0].(map[string]any)
	reopened := statuses[7].(map[string]any)
	if draft["label"] != "Bản nháp" || draft["label_language"] != "VI" {
		t.Fatalf("Vietnamese status label incorrect: %v", draft)
	}
	if reopened["label"] != "Reopened" || reopened["label_language"] != "EN" {
		t.Fatalf("missing Vietnamese label did not fall back to English: %v", reopened)
	}
}

// Provisions 12.19 through 12.23.
func TestLanguagePreference(t *testing.T) {
	handler, _ := newPublicHandler(t, true)

	accepted := serve(handler, http.MethodPatch, "/api/v1/preferences/language", `{"language":"VI"}`)
	if accepted.Code != http.StatusOK || decode(t, accepted)["language"] != "VI" {
		t.Fatalf("supported language rejected: %d %s", accepted.Code, accepted.Body.String())
	}
	cookie := accepted.Header().Get("Set-Cookie")
	for _, part := range []string{"city311_language=VI", "Path=/", "HttpOnly", "SameSite=Lax"} {
		if !strings.Contains(cookie, part) {
			t.Fatalf("cookie %q lacks %q", cookie, part)
		}
	}
	if strings.Contains(cookie, "Expires") || strings.Contains(cookie, "Max-Age") {
		t.Fatalf("session cookie has an expiry attribute: %q", cookie)
	}

	for body, code := range map[string]string{`{}`: "REQUIRED", `{"language":""}`: "REQUIRED", `{"language":"DE"}`: "INVALID_VALUE"} {
		response := serve(handler, http.MethodPatch, "/api/v1/preferences/language", body)
		value := decode(t, response)
		errors := value["errors"].([]any)
		entry := errors[0].(map[string]any)
		if response.Code != http.StatusUnprocessableEntity || value["error"] != "VALIDATION_ERROR" || value["retryable"] != false || entry["field"] != "/language" || entry["code"] != code {
			t.Fatalf("body %s: unexpected validation response %d %s", body, response.Code, response.Body.String())
		}
	}
}

// Provision 8.8.
func TestMetricLabelUsesRoutePattern(t *testing.T) {
	handler, _ := newPublicHandler(t, true)
	serve(handler, http.MethodGet, "/api/v1/public/help/report_creation", "")
	serve(handler, http.MethodGet, "/api/v1/nothing/here?secret=1", "")

	request := httptest.NewRequest(http.MethodGet, "/metrics", nil)
	request.SetBasicAuth("metrics-user", "metrics-secret")
	response := httptest.NewRecorder()
	handler.ServeHTTP(response, request)
	output := response.Body.String()
	if !strings.Contains(output, `path="/api/v1/public/help/{help_key}"`) {
		t.Fatalf("help route label missing:\n%s", output)
	}
	if strings.Contains(output, "report_creation") || strings.Contains(output, "nothing/here") {
		t.Fatalf("caller-supplied path appeared in metrics:\n%s", output)
	}
}

// Help reads report the dependency outage until the store is prepared.
func TestHelpUnavailableBeforeReady(t *testing.T) {
	handler, _ := newPublicHandler(t, false)
	response := serve(handler, http.MethodGet, "/api/v1/public/help/report_creation", "")
	if response.Code != http.StatusServiceUnavailable {
		t.Fatalf("expected 503, got %d", response.Code)
	}
}
