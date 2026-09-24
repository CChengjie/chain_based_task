package main

import (
	"net/http"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerFND05) }

func registerFND05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-05"
	// FND work-order 12.1-12.18: retain the public catalogue behavior
	// inherited by SYS. SYS's preference writer is registered separately.
	catalogue := readCatalogue()
	helpContexts := map[string]string{
		"public_request_submission": "public.request.submit",
		"anonymous_status_lookup":   "public.request.lookup",
		"staff_triage":              "staff.request.triage",
		"reassignment":              "staff.request.reassign",
		"bulk_update":               "staff.request.bulk-update",
		"workflow_authoring":        "admin.workflow.author",
		"report_creation":           "staff.report.create",
		"branding_publication":      "admin.branding.publish",
	}
	selectLanguage := func(r *http.Request) string {
		language := strings.ToUpper(r.URL.Query().Get("language"))
		if language == "" {
			language = strings.ToUpper(r.URL.Query().Get("locale"))
		}
		if language != "EN" && language != "ES" && language != "VI" {
			if cookie, err := r.Cookie("city311_language"); err == nil {
				language = strings.ToUpper(cookie.Value)
			}
		}
		if language != "EN" && language != "ES" && language != "VI" {
			language = catalogue.DefaultLanguage
		}
		return language
	}
	mux.HandleFunc("/api/v1/public/help/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		key := strings.TrimPrefix(r.URL.Path, "/api/v1/public/help/")
		contextKey, ok := helpContexts[key]
		updatedAt := time.Now().UTC().Format(time.RFC3339)
		version := 1
		if s.db != nil && s.ready {
			var dbContext, content string
			var updated time.Time
			if err := s.db.QueryRow(`SELECT context_key, content, version, updated_at FROM help_content WHERE help_key = $1`, key).Scan(&dbContext, &content, &version, &updated); err == nil {
				contextKey = dbContext
				ok = true
				updatedAt = updated.UTC().Format(time.RFC3339)
			}
		}
		if !ok {
			jsonResponse(w, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "message": "help key not found", "retryable": false})
			return
		}
		language := selectLanguage(r)
		content := catalogue.Help[contextKey][language]
		contentLanguage := language
		if content == "" {
			content = catalogue.Help[contextKey][catalogue.DefaultLanguage]
			contentLanguage = catalogue.DefaultLanguage
		}
		jsonResponse(w, http.StatusOK, map[string]any{
			"help_key": key, "context_key": contextKey, "language": language,
			"content_language": contentLanguage, "content": content,
			"version": version, "updated_at": updatedAt,
		})
	})
	mux.HandleFunc("/api/v1/public/vocabularies", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		language := selectLanguage(r)
		jsonResponse(w, http.StatusOK, map[string]any{"language": language, "vocabularies": vocabularies(language)})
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
	catalogue := readCatalogue()
	values := map[string][]string{
		"source_channel":    {"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"},
		"origin_class":      {"EXTERNAL", "INTERNAL"},
		"relationship_type": {"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"},
		"reminder_status":   {"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"},
		"reminder_channel":  {"EMAIL", "IN_APP"},
		"language":          {"EN", "ES", "VI"},
		"custom_field_type": {"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"},
	}
	result := map[string]any{}
	statuses := []map[string]string{}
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
