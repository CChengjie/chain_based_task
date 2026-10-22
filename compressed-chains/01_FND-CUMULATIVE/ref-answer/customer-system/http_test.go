package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func testApplication(output io.Writer) *application {
	environment := validEnvironment()
	settings, _ := readConfig(func(key string) string { return environment[key] }, io.Discard)
	return newApplication(settings, &store{}, output)
}

func perform(app http.Handler, method, path, body string) *httptest.ResponseRecorder {
	response := httptest.NewRecorder()
	app.ServeHTTP(response, httptest.NewRequest(method, path, strings.NewReader(body)))
	return response
}

func TestCorrelationAndLogs(t *testing.T) {
	var output bytes.Buffer
	app := testApplication(&output)
	identifiers := []string{"", "a", strings.Repeat("x", 64), strings.Repeat("x", 65), "a.b_C-123", "bad value", "é", "<bad>"}
	for _, identifier := range identifiers {
		request := httptest.NewRequest("GET", "/api/v1/secret-path?password=query-secret", strings.NewReader("body-secret"))
		request.Header.Set("X-Request-Id", identifier)
		request.Header.Set("Cookie", "secret=cookie-secret")
		request.Header.Set("Authorization", "Bearer authorization-secret")
		response := httptest.NewRecorder()
		app.ServeHTTP(response, request)
		actual := response.Header().Get("X-Request-Id")
		if !requestIDPattern.MatchString(actual) {
			t.Fatal("bad generated identifier")
		}
		if requestIDPattern.MatchString(identifier) && actual != identifier {
			t.Fatal("valid identifier not preserved")
		}
		if !requestIDPattern.MatchString(identifier) && actual == identifier {
			t.Fatal("invalid identifier preserved")
		}
		var event map[string]any
		if err := json.Unmarshal(output.Bytes(), &event); err != nil {
			t.Fatal(err)
		}
		if event["request_id"] != actual || event["status"] != float64(404) || event["event"] != "request_completed" || event["method"] != "GET" || event["path"] != "/unmatched" {
			t.Fatalf("bad completion %v", event)
		}
		if _, err := time.Parse(time.RFC3339Nano, event["time"].(string)); err != nil {
			t.Fatal(err)
		}
		for _, field := range []string{"level", "component"} {
			if event[field] == "" || event[field] == nil {
				t.Fatal("missing log field")
			}
		}
		for _, secret := range []string{"secret-path", "query-secret", "body-secret", "cookie-secret", "authorization-secret", "metric-secret", "postgres://"} {
			if strings.Contains(output.String(), secret) {
				t.Fatal("log disclosure", secret)
			}
		}
		output.Reset()
	}
}

func TestErrors(t *testing.T) {
	app := testApplication(io.Discard)
	for _, test := range []struct {
		method, path, body string
		status             int
		code               string
	}{
		{"GET", "/api/v1/missing", "", 404, "NOT_FOUND"},
		{"GET", "/api/v1/public/help/missing", "", 404, "NOT_FOUND"},
		{"POST", "/api/v1/public/vocabularies", "", 405, "METHOD_NOT_ALLOWED"},
		{"GET", "/healthz", "", 503, "TEMPORARILY_UNAVAILABLE"},
		{"PATCH", "/api/v1/preferences/language", "{", 400, "BAD_REQUEST"},
		{"PATCH", "/api/v1/preferences/language", `{"language":"ES"} {}`, 400, "BAD_REQUEST"},
		{"PATCH", "/api/v1/preferences/language", `{"language":"` + strings.Repeat("x", 9000) + `"}`, 400, "BAD_REQUEST"},
	} {
		response := perform(app, test.method, test.path, test.body)
		if response.Code != test.status {
			t.Fatalf("%s: got %d", test.path, response.Code)
		}
		var body map[string]any
		if err := json.Unmarshal(response.Body.Bytes(), &body); err != nil {
			t.Fatal(err)
		}
		if body["error"] != test.code || body["message"] == "" || body["retryable"] != (test.status == 503) {
			t.Fatalf("bad error %v", body)
		}
		if response.Header().Get("Content-Type") != "application/json; charset=utf-8" {
			t.Fatal("bad content type")
		}
	}
}

func TestPreferencesAndSelection(t *testing.T) {
	app := testApplication(io.Discard)
	for _, language := range []string{"EN", "ES", "VI"} {
		response := perform(app, "PATCH", "/api/v1/preferences/language", fmt.Sprintf(`{"language":%q}`, language))
		if response.Code != 200 {
			t.Fatal(response.Body.String())
		}
		cookies := response.Result().Cookies()
		if len(cookies) != 1 {
			t.Fatal("missing cookie")
		}
		cookie := cookies[0]
		if cookie.Name != "city311_language" || cookie.Value != language || cookie.Path != "/" || !cookie.HttpOnly || cookie.SameSite != http.SameSiteLaxMode || !cookie.Expires.IsZero() || cookie.MaxAge != 0 {
			t.Fatalf("bad cookie %v", cookie)
		}
		if strings.Contains(response.Header().Get("Set-Cookie"), "Expires") || strings.Contains(response.Header().Get("Set-Cookie"), "Max-Age") {
			t.Fatal("not a session cookie")
		}
	}
	for _, test := range []struct{ body, code string }{{`{}`, "REQUIRED"}, {`null`, "REQUIRED"}, {`{"language":""}`, "INVALID_VALUE"}, {`{"language":"FR"}`, "INVALID_VALUE"}, {`{"language":42}`, "INVALID_VALUE"}, {`{"language":null}`, "INVALID_VALUE"}, {`{"language":"es"}`, "INVALID_VALUE"}} {
		response := perform(app, "PATCH", "/api/v1/preferences/language", test.body)
		var body struct {
			Error     string
			Message   string
			Retryable bool
			Errors    []struct{ Field, Code string }
		}
		json.Unmarshal(response.Body.Bytes(), &body)
		if response.Code != 422 || body.Error != "VALIDATION_ERROR" || body.Message == "" || body.Retryable || len(body.Errors) != 1 || body.Errors[0].Field != "/language" || body.Errors[0].Code != test.code {
			t.Fatal(response.Body.String())
		}
		if response.Header().Get("Set-Cookie") != "" {
			t.Fatal("invalid preference set cookie")
		}
	}
	for _, test := range []struct{ query, cookie, want string }{{"", "", "EN"}, {"?language=VI", "ES", "VI"}, {"?language=fr", "ES", "ES"}, {"?language=es", "VI", "VI"}, {"?locale=VI", "", "EN"}, {"?locale=VI", "ES", "ES"}, {"", "FR", "EN"}, {"?language=EN", "ES", "EN"}} {
		request := httptest.NewRequest("GET", "/api/v1/public/vocabularies"+test.query, nil)
		if test.cookie != "" {
			request.AddCookie(&http.Cookie{Name: "city311_language", Value: test.cookie})
		}
		if got := selectLanguage(request); got != test.want {
			t.Fatalf("selection %v got %s", test, got)
		}
	}
}

func TestMetricsAuthenticationCountingAndBounds(t *testing.T) {
	app := testApplication(io.Discard)
	for _, credentials := range [][2]string{{"", ""}, {"metric-user", "wrong"}, {"wrong", "metric-secret"}} {
		request := httptest.NewRequest("GET", "/metrics", nil)
		request.SetBasicAuth(credentials[0], credentials[1])
		response := httptest.NewRecorder()
		app.ServeHTTP(response, request)
		if response.Code != 401 || response.Header().Get("WWW-Authenticate") == "" {
			t.Fatal("metrics authentication failed")
		}
	}
	for index := 0; index < 100; index++ {
		perform(app, "GET", fmt.Sprintf("/api/v1/private-%d?secret=query", index), "")
	}
	perform(app, "SECRET_METHOD", "/api/v1/missing", "")
	scrape := func() string {
		request := httptest.NewRequest("GET", "/metrics", nil)
		request.SetBasicAuth("metric-user", "metric-secret")
		response := httptest.NewRecorder()
		app.ServeHTTP(response, request)
		if response.Code != 200 || !strings.HasPrefix(response.Header().Get("Content-Type"), "text/plain; version=0.0.4") {
			t.Fatal("bad metrics response")
		}
		return response.Body.String()
	}
	before := scrape()
	series := `chi_requests_total{code="404",method="GET",path="/unmatched",service="test-service"} `
	if !strings.Contains(before, series+"100\n") {
		t.Fatal(before)
	}
	perform(app, "GET", "/api/v1/another", "")
	after := scrape()
	if !strings.Contains(after, series+"101\n") {
		t.Fatal("counter did not increase")
	}
	for _, secret := range []string{"private-", "SECRET_METHOD", "query", "metric-secret", "metric-user"} {
		if strings.Contains(after, secret) {
			t.Fatal("metrics disclosure", secret)
		}
	}
	if len(app.counters) > 5 {
		t.Fatal("unbounded metric cardinality")
	}
	if metricQuote("a\"b\\c\nd") != `"a\"b\\c\nd"` {
		t.Fatal("incorrect prometheus escaping")
	}
}

func TestFirstMetricsScrapeHasLabelledCounter(t *testing.T) {
	app := testApplication(io.Discard)
	request := httptest.NewRequest("GET", "/metrics", nil)
	request.SetBasicAuth("metric-user", "metric-secret")
	response := httptest.NewRecorder()
	app.ServeHTTP(response, request)
	if !strings.Contains(response.Body.String(), `chi_requests_total{code="200",method="GET",path="/metrics",service="test-service"} 0`) {
		t.Fatal("first scrape must expose a labelled counter, before its own completion")
	}
}
