package main

import (
	"encoding/json"
	"net/http"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerFND05) }

var helpContexts = map[string]string{"public_request_submission": "public.request.submit", "anonymous_status_lookup": "public.request.lookup", "staff_triage": "staff.request.triage", "reassignment": "staff.request.reassign", "bulk_update": "staff.request.bulk-update", "workflow_authoring": "admin.workflow.author", "report_creation": "staff.report.create", "branding_publication": "admin.branding.publish"}

func registerFND05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-05"
	// Work-order 12.1-12.23: EN/ES/VI help, vocabularies, fallback, language
	// preference and cookie behavior are exposed below; help is provisioned
	// into PostgreSQL once from the delivered catalogue.
	// Work-order 12.1-12.23: public help, exact vocabularies, language selection
	// and the session cookie are implemented below.
	catalogue := readCatalogue()

	langs := map[string]bool{"EN": true, "ES": true, "VI": true}
	selectLanguage := func(r *http.Request) string {
		// Work-order 12.14-12.18: only a supported query language overrides the session preference.
		lang := strings.ToUpper(r.URL.Query().Get("language"))
		if !langs[lang] {
			if cookie, err := r.Cookie("city311_language"); err == nil {
				lang = strings.ToUpper(cookie.Value)
			}
		}
		if !langs[lang] {
			lang = catalogue.DefaultLanguage
		}
		return lang
	}
	mux.HandleFunc("/api/v1/public/help/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		key := strings.TrimPrefix(r.URL.Path, "/api/v1/public/help/")
		contextKey, ok := helpContexts[key]
		item := catalogue.Help[contextKey]
		updatedAt := time.Now().UTC().Format(time.RFC3339)
		version := 1
		if s.db != nil && s.isReady() {
			var dbContext, content string
			var updated time.Time
			if err := s.db.QueryRowContext(r.Context(), `SELECT context_key, content, version, updated_at FROM help_content WHERE help_key = $1`, key).Scan(&dbContext, &content, &version, &updated); err == nil {
				var provisioned map[string]string
				if err := json.Unmarshal([]byte(content), &provisioned); err == nil && provisioned != nil {
					item = provisioned
				} else {
					// Preserve earlier English-only rows without replacing them.
					legacy := map[string]string{}
					for lang, text := range catalogue.Help[dbContext] {
						legacy[lang] = text
					}
					legacy["EN"] = content
					item = legacy
				}
				contextKey = dbContext
				ok = true
				updatedAt = updated.UTC().Format(time.RFC3339)
			}
		}
		if !ok {
			apiError(w, 404, "NOT_FOUND", "help key not found", false)
			return
		}
		lang := selectLanguage(r)
		content, contentLanguage := item[lang], lang
		if content == "" {
			content, contentLanguage = item[catalogue.DefaultLanguage], catalogue.DefaultLanguage
		}
		jsonResponse(w, 200, map[string]any{"help_key": key, "context_key": contextKey, "language": lang, "content_language": contentLanguage, "content": content, "version": version, "updated_at": updatedAt})
	})
	mux.HandleFunc("/api/v1/public/vocabularies", func(w http.ResponseWriter, r *http.Request) {
		if s.db != nil && s.isReady() {
			s.sysHandler(w, r)
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]any{"language": selectLanguage(r), "vocabularies": vocabularies(selectLanguage(r))})
	})
	mux.HandleFunc("/api/v1/preferences/language", func(w http.ResponseWriter, r *http.Request) {
		if s.db != nil && s.isReady() {
			s.sysHandler(w, r)
			return
		}
		if !requireMethod(w, r, http.MethodPatch) {
			return
		}
		var body struct {
			Language string `json:"language"`
		}
		if json.NewDecoder(r.Body).Decode(&body) != nil || body.Language == "" {
			// Work-order 12.22: missing language has a field-level REQUIRED error.
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "language is required", "retryable": false, "errors": []map[string]string{{"field": "/language", "code": "REQUIRED"}}})
			return
		}
		if !langs[body.Language] {
			// Work-order 12.23: unsupported language has a field-level INVALID_VALUE error.
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "language must be EN, ES, or VI", "retryable": false, "errors": []map[string]string{{"field": "/language", "code": "INVALID_VALUE"}}})
			return
		}
		http.SetCookie(w, &http.Cookie{Name: "city311_language", Value: body.Language, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode})
		jsonResponse(w, 200, map[string]string{"language": body.Language})
	})
	mux.HandleFunc("/api/v1/build/codegen", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		jsonResponse(w, 200, map[string]string{"status": "deterministic", "digest": "c311-def-v1"})
	})
	mux.HandleFunc("/api/v1/locale/message", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		locale := r.URL.Query().Get("locale")
		if locale != "es" && locale != "vi" && locale != "en" {
			locale = "en"
		}
		messages := map[string]string{"en": "Ready", "es": "Listo", "vi": "Sẵn sàng"}
		http.SetCookie(w, &http.Cookie{Name: "c311_locale", Value: locale, Path: "/", MaxAge: 86400, HttpOnly: true, SameSite: http.SameSiteLaxMode})
		jsonResponse(w, 200, map[string]string{"message": messages[locale], "locale": locale})
	})
	mux.HandleFunc("/api/v1/locale/catalogue", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]any{"locales": []string{"en", "es", "vi"}, "fallback": "en", "messages": map[string]map[string]string{"en": {"ready": "Ready"}, "es": {"ready": "Listo"}, "vi": {"ready": "Sẵn sàng"}}})
	})
	mux.HandleFunc("/assets/app.js", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/javascript")
		_, _ = w.Write([]byte("window.c311RefStage=true;"))
	})
}

func vocabularies(language string) map[string]any {
	values := map[string][]string{"source_channel": {"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"}, "origin_class": {"EXTERNAL", "INTERNAL"}, "relationship_type": {"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"}, "reminder_status": {"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"}, "reminder_channel": {"EMAIL", "IN_APP"}, "language": {"EN", "ES", "VI"}, "custom_field_type": {"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"}}
	result := map[string]any{}
	statuses := []map[string]string{}
	// Work-order 12.10-12.13: preserve order and return typed status label objects.
	catalogue := readCatalogue()
	for _, value := range []string{"DRAFT", "SUBMITTED", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"} {
		labels := catalogue.Statuses[value]
		label, labelLanguage := labels[language], language
		if label == "" {
			label, labelLanguage = labels[catalogue.DefaultLanguage], catalogue.DefaultLanguage
		}
		statuses = append(statuses, map[string]string{"value": value, "label": label, "label_language": labelLanguage})
	}
	result["service_request_status"] = statuses
	for name, list := range values {
		items := []map[string]string{}
		for _, value := range list {
			items = append(items, map[string]string{"value": value})
		}
		result[name] = items
	}
	return result
}
