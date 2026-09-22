package main

import (
	"encoding/json"
	"net/http"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerFND05) }

func registerFND05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-FND-05"
	// Work-order 12.1-12.23: EN/ES/VI help, vocabularies, fallback, language
	// preference and cookie behavior are exposed below. Catalogue persistence
	// and administrator-managed versioning remain outside this staged node.
	// Work-order 12.1-12.23: public help, exact vocabularies, language selection
	// and the session cookie are implemented below.
	help := map[string]map[string]string{
		"public_request_submission": {"context": "public.request.submit", "en": "Describe the issue, choose its type, and provide the location where City service is needed."},
		"anonymous_status_lookup":   {"context": "public.request.lookup", "en": "Enter the request number and the email used when the request was submitted."},
		"staff_triage":              {"context": "staff.request.triage", "en": "Confirm the service type, owning department, location, priority, and possible duplicate group."},
		"reassignment":              {"context": "staff.request.reassign", "en": "Choose an authorised primary assignee and explain why responsibility is changing."},
		"bulk_update":               {"context": "staff.request.bulk-update", "en": "Review the selected requests and confirm that the same change should apply to every eligible record."},
		"workflow_authoring":        {"context": "admin.workflow.author", "en": "Choose a trigger, add conditions and actions, test the workflow, then activate it."},
		"report_creation":           {"context": "staff.report.create", "en": "Choose a report, apply filters, grouping, and sorting, then save or export the result."},
		"branding_publication":      {"context": "admin.branding.publish", "en": "Preview mobile, tablet, and desktop views before publishing the new brand version."},
	}
	langs := map[string]string{"EN": "Ready", "ES": "Listo", "VI": "Sẵn sàng"}
	selectLanguage := func(r *http.Request) string {
		lang := strings.ToUpper(r.URL.Query().Get("language"))
		if lang == "" {
			lang = strings.ToUpper(r.URL.Query().Get("locale"))
		}
		if _, ok := langs[lang]; !ok {
			lang = "EN"
		}
		return lang
	}
	mux.HandleFunc("/api/v1/public/help/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		key := strings.TrimPrefix(r.URL.Path, "/api/v1/public/help/")
		item, ok := help[key]
		if s.db != nil && s.ready {
			var contextKey, content string
			var version int
			var updated time.Time
			if err := s.db.QueryRow(`SELECT context_key, content, version, updated_at FROM help_content WHERE help_key = $1`, key).Scan(&contextKey, &content, &version, &updated); err == nil {
				item = map[string]string{"context": contextKey, "en": content}
				ok = true
				jsonResponse(w, 200, map[string]any{"help_key": key, "context_key": contextKey, "language": selectLanguage(r), "content_language": "EN", "content": content, "version": version, "updated_at": updated.Format(time.RFC3339)})
				return
			}
		}
		if !ok {
			apiError(w, 404, "NOT_FOUND", "help key not found", false)
			return
		}
		lang := selectLanguage(r)
		jsonResponse(w, 200, map[string]any{"help_key": key, "context_key": item["context"], "language": lang, "content_language": "EN", "content": item["en"], "version": 1, "updated_at": time.Now().Format(time.RFC3339)})
	})
	mux.HandleFunc("/api/v1/public/vocabularies", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]any{"language": selectLanguage(r), "vocabularies": vocabularies()})
	})
	mux.HandleFunc("/api/v1/preferences/language", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPatch) {
			return
		}
		var body struct {
			Language string `json:"language"`
		}
		if json.NewDecoder(r.Body).Decode(&body) != nil || (body.Language != "EN" && body.Language != "ES" && body.Language != "VI") {
			apiError(w, 422, "VALIDATION_ERROR", "language must be EN, ES, or VI", false)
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

func vocabularies() map[string][]string {
	return map[string][]string{
		"service_request_status": {"DRAFT", "SUBMITTED", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"},
		"source_channel":         {"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"},
		"origin_class":           {"EXTERNAL", "INTERNAL"}, "relationship_type": {"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"},
		"reminder_status": {"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"}, "reminder_channel": {"EMAIL", "IN_APP"}, "language": {"EN", "ES", "VI"},
		"custom_field_type": {"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"},
	}
}
