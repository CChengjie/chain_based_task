package main

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

var requestIDPattern = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)

type metricKey struct {
	Code         int
	Method, Path string
}

type application struct {
	settings config
	storage  *store
	output   io.Writer
	mutex    sync.Mutex
	counters map[metricKey]uint64
}

func newApplication(settings config, storage *store, output io.Writer) *application {
	return &application{settings: settings, storage: storage, output: output, counters: map[metricKey]uint64{{200, "GET", "/metrics"}: 0}}
}

func route(path string) string {
	switch path {
	case "/healthz", "/metrics", "/api/v1/public/vocabularies", "/api/v1/preferences/language":
		return path
	}
	if strings.HasPrefix(path, "/api/v1/public/help/") && !strings.Contains(strings.TrimPrefix(path, "/api/v1/public/help/"), "/") {
		return "/api/v1/public/help/{help_key}"
	}
	return "/unmatched"
}

func boundedMethod(method string) string {
	switch method {
	case "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "CONNECT", "TRACE":
		return method
	}
	return "OTHER"
}

type responseWriter struct {
	http.ResponseWriter
	status int
}

func (writer *responseWriter) WriteHeader(status int) {
	if writer.status != 0 {
		return
	}
	writer.status = status
	writer.ResponseWriter.WriteHeader(status)
}

func (writer *responseWriter) Write(data []byte) (int, error) {
	if writer.status == 0 {
		writer.WriteHeader(200)
	}
	return writer.ResponseWriter.Write(data)
}

func (app *application) ServeHTTP(writer http.ResponseWriter, request *http.Request) {
	requestID := request.Header.Get("X-Request-Id")
	if len(request.Header.Values("X-Request-Id")) != 1 || !requestIDPattern.MatchString(requestID) {
		random := make([]byte, 16)
		if _, err := rand.Read(random); err != nil {
			panic("entropy unavailable")
		}
		requestID = hex.EncodeToString(random)
	}
	writer.Header().Set("X-Request-Id", requestID)
	tracked := &responseWriter{ResponseWriter: writer}
	path := route(request.URL.Path)
	method := boundedMethod(request.Method)
	defer func() {
		if recover() != nil && tracked.status == 0 {
			apiError(tracked, 500, "INTERNAL_ERROR", "Request could not be completed", false)
		}
		if tracked.status == 0 {
			tracked.WriteHeader(200)
		}
		app.mutex.Lock()
		defer app.mutex.Unlock()
		app.counters[metricKey{tracked.status, method, path}]++
		json.NewEncoder(app.output).Encode(map[string]any{"time": time.Now().UTC().Format(time.RFC3339Nano), "level": "info", "component": "http", "event": "request_completed", "request_id": requestID, "method": method, "path": path, "status": tracked.status})
	}()
	app.dispatch(tracked, request, path)
}

func writeJSON(writer http.ResponseWriter, status int, body any) {
	writer.Header().Set("Content-Type", "application/json; charset=utf-8")
	writer.WriteHeader(status)
	json.NewEncoder(writer).Encode(body)
}

func apiError(writer http.ResponseWriter, status int, code, message string, retryable bool) {
	writeJSON(writer, status, map[string]any{"error": code, "message": message, "retryable": retryable})
}

func unavailable(writer http.ResponseWriter) {
	apiError(writer, 503, "TEMPORARILY_UNAVAILABLE", "Database dependency is unavailable", true)
}

func supported(language string) bool { return language == "EN" || language == "ES" || language == "VI" }

func selectLanguage(request *http.Request) string {
	if language := request.URL.Query().Get("language"); supported(language) {
		return language
	}
	if cookie, err := request.Cookie("city311_language"); err == nil && supported(cookie.Value) {
		return cookie.Value
	}
	return "EN"
}

func (app *application) dispatch(writer http.ResponseWriter, request *http.Request, path string) {
	if path == "/unmatched" {
		apiError(writer, 404, "NOT_FOUND", "Resource not found", false)
		return
	}
	expected := "GET"
	if path == "/api/v1/preferences/language" {
		expected = "PATCH"
	}
	if request.Method != expected {
		writer.Header().Set("Allow", expected)
		apiError(writer, 405, "METHOD_NOT_ALLOWED", "Method not allowed", false)
		return
	}
	switch path {
	case "/metrics":
		app.metrics(writer, request)
	case "/api/v1/preferences/language":
		app.preference(writer, request)
	case "/healthz":
		ctx, cancel := context.WithTimeout(request.Context(), 2*time.Second)
		defer cancel()
		if !app.storage.healthy(ctx) {
			unavailable(writer)
			return
		}
		writeJSON(writer, 200, map[string]string{"status": "ok", "database": "ok"})
	case "/api/v1/public/help/{help_key}":
		app.help(writer, request)
	case "/api/v1/public/vocabularies":
		app.vocabularies(writer, request)
	}
}

func (app *application) preference(writer http.ResponseWriter, request *http.Request) {
	var body map[string]json.RawMessage
	decoder := json.NewDecoder(http.MaxBytesReader(writer, request.Body, 8192))
	if err := decoder.Decode(&body); err != nil {
		apiError(writer, 400, "BAD_REQUEST", "A JSON object is required", false)
		return
	}
	var trailing any
	if err := decoder.Decode(&trailing); err != io.EOF {
		apiError(writer, 400, "BAD_REQUEST", "A single JSON object is required", false)
		return
	}
	raw, exists := body["language"]
	var language string
	code := "INVALID_VALUE"
	if !exists {
		code = "REQUIRED"
	}
	if !exists || json.Unmarshal(raw, &language) != nil || !supported(language) {
		writeJSON(writer, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "A supported language is required", "retryable": false, "errors": []map[string]string{{"field": "/language", "code": code}}})
		return
	}
	http.SetCookie(writer, &http.Cookie{Name: "city311_language", Value: language, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: strings.HasPrefix(app.settings.BaseURL, "https://")})
	writeJSON(writer, 200, map[string]string{"language": language})
}

func (app *application) help(writer http.ResponseWriter, request *http.Request) {
	key := strings.TrimPrefix(request.URL.Path, "/api/v1/public/help/")
	if _, exists := helpKeys[key]; !exists {
		apiError(writer, 404, "NOT_FOUND", "Help item not found", false)
		return
	}
	ctx, cancel := context.WithTimeout(request.Context(), 2*time.Second)
	defer cancel()
	if !app.storage.ready.Load() {
		unavailable(writer)
		return
	}
	var contextKey string
	var encoded []byte
	var version int
	var updated time.Time
	err := app.storage.db.QueryRowContext(ctx, "SELECT context_key, translations, version, updated_at FROM help_content WHERE help_key=$1", key).Scan(&contextKey, &encoded, &version, &updated)
	if err == sql.ErrNoRows {
		apiError(writer, 404, "NOT_FOUND", "Help item not found", false)
		return
	}
	if err != nil {
		unavailable(writer)
		return
	}
	var translations map[string]string
	if json.Unmarshal(encoded, &translations) != nil {
		apiError(writer, 500, "INTERNAL_ERROR", "Content could not be loaded", false)
		return
	}
	language := selectLanguage(request)
	content, contentLanguage := translated(translations, language)
	writeJSON(writer, 200, map[string]any{"help_key": key, "context_key": contextKey, "language": language, "content_language": contentLanguage, "content": content, "version": version, "updated_at": updated.UTC().Format(time.RFC3339Nano)})
}

func (app *application) vocabularies(writer http.ResponseWriter, request *http.Request) {
	ctx, cancel := context.WithTimeout(request.Context(), 2*time.Second)
	defer cancel()
	if !app.storage.ready.Load() {
		unavailable(writer)
		return
	}
	rows, err := app.storage.db.QueryContext(ctx, "SELECT value, translations FROM status_labels")
	if err != nil {
		unavailable(writer)
		return
	}
	defer rows.Close()
	labels := make(map[string]map[string]string)
	for rows.Next() {
		var value string
		var encoded []byte
		var translations map[string]string
		if rows.Scan(&value, &encoded) != nil || json.Unmarshal(encoded, &translations) != nil {
			unavailable(writer)
			return
		}
		labels[value] = translations
	}
	if rows.Err() != nil {
		unavailable(writer)
		return
	}
	language := selectLanguage(request)
	vocabularies := make(map[string][]map[string]string)
	for name, values := range vocabularyValues {
		items := make([]map[string]string, 0, len(values))
		for _, value := range values {
			item := map[string]string{"value": value}
			if name == "service_request_status" {
				label, labelLanguage := translated(labels[value], language)
				if label == "" {
					unavailable(writer)
					return
				}
				item["label"], item["label_language"] = label, labelLanguage
			}
			items = append(items, item)
		}
		vocabularies[name] = items
	}
	writeJSON(writer, 200, map[string]any{"language": language, "vocabularies": vocabularies})
}

func equalSecret(actual, expected string) bool {
	actualHash, expectedHash := sha256.Sum256([]byte(actual)), sha256.Sum256([]byte(expected))
	return subtle.ConstantTimeCompare(actualHash[:], expectedHash[:]) == 1
}

func metricQuote(value string) string {
	return `"` + strings.NewReplacer(`\`, `\\`, "\n", `\n`, `"`, `\"`).Replace(value) + `"`
}

func (app *application) metrics(writer http.ResponseWriter, request *http.Request) {
	username, password, ok := request.BasicAuth()
	if !ok || !equalSecret(username, app.settings.Username) || !equalSecret(password, app.settings.Password) {
		writer.Header().Set("WWW-Authenticate", `Basic realm="metrics"`)
		apiError(writer, 401, "UNAUTHORIZED", "Metrics authentication required", false)
		return
	}
	writer.Header().Set("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
	app.mutex.Lock()
	snapshot := make(map[metricKey]uint64, len(app.counters))
	for key, value := range app.counters {
		snapshot[key] = value
	}
	app.mutex.Unlock()
	lines := make([]string, 0, len(snapshot))
	for key, value := range snapshot {
		lines = append(lines, fmt.Sprintf("chi_requests_total{code=%s,method=%s,path=%s,service=%s} %d\n", metricQuote(strconv.Itoa(key.Code)), metricQuote(key.Method), metricQuote(key.Path), metricQuote(app.settings.Service), value))
	}
	sort.Strings(lines)
	fmt.Fprint(writer, "# HELP chi_requests_total Completed HTTP requests.\n# TYPE chi_requests_total counter\n")
	for _, line := range lines {
		fmt.Fprint(writer, line)
	}
}
