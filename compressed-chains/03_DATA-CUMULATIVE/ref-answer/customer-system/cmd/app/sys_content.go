package main

import (
	"encoding/json"
	"net/http"
	"strconv"
	"strings"
	"time"
)

var helpContexts = map[string]string{
	"public_request_submission": "public.request.submit", "anonymous_status_lookup": "public.request.lookup",
	"staff_triage": "staff.request.triage", "reassignment": "staff.request.reassign",
	"bulk_update": "staff.request.bulk-update", "workflow_authoring": "admin.workflow.author",
	"report_creation": "staff.report.create", "branding_publication": "admin.branding.publish",
}
var contentKeys = []string{"HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"}

type contentPublication struct {
	Version     int               `json:"version"`
	PublishedAt string            `json:"published_at"`
	PublishedBy string            `json:"published_by"`
	State       map[string]string `json:"state"`
}
type contentRecord struct {
	Kind      string               `json:"kind"`
	Key       *string              `json:"key"`
	Draft     map[string]string    `json:"draft"`
	Published map[string]string    `json:"published"`
	Version   int                  `json:"version"`
	UpdatedAt string               `json:"updated_at"`
	History   []contentPublication `json:"-"`
}
type storedContentRecord struct {
	Record  contentRecord        `json:"record"`
	History []contentPublication `json:"history"`
}

func copyContent(value map[string]string) map[string]string {
	if value == nil {
		return nil
	}
	result := map[string]string{}
	for key, text := range value {
		result[key] = text
	}
	return result
}
func (s *state) putContent(record contentRecord) {
	key := ""
	if record.Key != nil {
		key = *record.Key
	}
	b, _ := json.Marshal(storedContentRecord{Record: record, History: record.History})
	s.values["content/"+record.Kind+"/"+key] = string(b)
}
func (s *state) content(kind, key string) (contentRecord, bool) {
	var stored storedContentRecord
	raw, ok := s.values["content/"+kind+"/"+key]
	if !ok || json.Unmarshal([]byte(raw), &stored) != nil {
		return contentRecord{}, false
	}
	stored.Record.History = stored.History
	return stored.Record, true
}
func initSYSContentLocked(s *state) {
	if s.values == nil {
		s.values = map[string]string{}
	}
	catalogue := readCatalogue()
	var directory struct {
		Branding map[string]string `json:"branding"`
	}
	if err := json.Unmarshal(directoryBytes, &directory); err != nil {
		panic(err)
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	add := func(kind, key string, value map[string]string, published bool) {
		if _, exists := s.content(kind, key); exists {
			return
		}
		record := contentRecord{Kind: kind, Draft: copyContent(value), Version: 1, UpdatedAt: now}
		if key != "" {
			k := key
			record.Key = &k
		}
		if published {
			record.Published = copyContent(value)
			record.History = []contentPublication{{Version: 1, PublishedAt: now, PublishedBy: "system", State: copyContent(value)}}
		}
		s.putContent(record)
	}
	add("BRANDING", "", directory.Branding, false)
	for _, key := range contentKeys {
		add("CONTENT", key, catalogue.Content[key], false)
	}
	for key, context := range helpContexts {
		add("HELP", key, catalogue.Help[context], true)
	}
}
func contentNotFound(w http.ResponseWriter) {
	apiError(w, 404, "NOT_FOUND", "published record not found", false)
}
func servePublicContentLocked(w http.ResponseWriter, r *http.Request, s *state, kind, key string) {
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	record, exists := s.content(kind, key)
	if !exists || record.Published == nil {
		contentNotFound(w)
		return
	}
	if kind == "BRANDING" {
		jsonResponse(w, 200, record.Published)
		return
	}
	language := s.selectedLanguageLocked(r)
	text, textLanguage := record.Published[language], language
	if text == "" {
		text, textLanguage = record.Published["EN"], "EN"
	}
	response := map[string]any{"language": language, "content_language": textLanguage, "content": text, "version": record.Version, "updated_at": record.UpdatedAt}
	if kind == "HELP" {
		response["help_key"] = key
		response["context_key"] = helpContexts[key]
	} else {
		response["content_key"] = key
	}
	jsonResponse(w, 200, response)
}

// Content mutations share the surrounding transaction with their audit event.
func handleSYSContent(w http.ResponseWriter, r *http.Request, s *state) bool {
	path := r.URL.Path
	if path == "/api/v1/public/branding" || strings.HasPrefix(path, "/api/v1/public/content/") {
		s.mu.Lock()
		defer s.mu.Unlock()
		r.Pattern = "/api/v1/public/branding"
		kind, key := "BRANDING", ""
		if path != "/api/v1/public/branding" {
			kind, key = "CONTENT", strings.TrimPrefix(path, "/api/v1/public/content/")
			r.Pattern = "/api/v1/public/content/{content_key}"
		}
		servePublicContentLocked(w, r, s, kind, key)
		return true
	}
	kind, key, operation := "", "", ""
	for _, family := range []string{"branding", "content", "help"} {
		prefix := "/api/v1/admin/" + family
		if path == prefix || strings.HasPrefix(path, prefix+"/") {
			kind = strings.ToUpper(family)
			rest := strings.TrimPrefix(path, prefix)
			parts := strings.Split(strings.TrimPrefix(rest, "/"), "/")
			if kind == "BRANDING" {
				operation = parts[0]
				if len(parts) > 1 {
					return false
				}
			} else {
				key = parts[0]
				if len(parts) == 2 {
					operation = parts[1]
				}
				if len(parts) > 2 {
					return false
				}
			}
			break
		}
	}
	if kind == "" {
		return false
	}
	r.Pattern = "/api/v1/admin/" + strings.ToLower(kind)
	if kind != "BRANDING" && key != "" {
		r.Pattern += "/{key}"
	}
	switch operation {
	case "preview", "publish", "rollback", "versions":
		r.Pattern += "/" + operation
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	actor, ok := requireRoleLocked(w, r, s, "platform_administrator")
	if !ok {
		return true
	}
	if kind == "CONTENT" && key == "" {
		if !requireMethod(w, r, http.MethodGet) {
			return true
		}
		items := []contentRecord{}
		for _, contentKey := range contentKeys {
			if record, exists := s.content(kind, contentKey); exists {
				items = append(items, record)
			}
		}
		jsonResponse(w, 200, map[string]any{"items": items})
		return true
	}
	record, exists := s.content(kind, key)
	if !exists {
		contentNotFound(w)
		return true
	}
	switch operation {
	case "":
		if r.Method == http.MethodGet {
			jsonResponse(w, 200, record)
			return true
		}
		if !requireMethod(w, r, http.MethodPatch) {
			return true
		}
	case "preview", "publish", "rollback":
		if !requireMethod(w, r, http.MethodPost) {
			return true
		}
	case "versions":
		if !requireMethod(w, r, http.MethodGet) {
			return true
		}
		history := []contentPublication{}
		for i := len(record.History) - 1; i >= 0; i-- {
			history = append(history, record.History[i])
		}
		jsonResponse(w, 200, map[string]any{"items": history})
		return true
	default:
		contentNotFound(w)
		return true
	}
	if operation == "preview" {
		jsonResponse(w, 200, map[string]any{"kind": record.Kind, "key": record.Key, "preview_version": record.Version + 1, "state": record.Draft, "generated_at": time.Now().UTC().Format(time.RFC3339Nano)})
		return true
	}
	expected := r.Header.Get("If-Match")
	if !dataQuotedVersion.MatchString(expected) {
		apiError(w, 428, "EXPECTED_VERSION_REQUIRED", "expected version is required", false)
		return true
	}
	if expected != strconv.Quote(strconv.Itoa(record.Version)) {
		jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "record version has changed", "retryable": false, "current_version": record.Version})
		return true
	}
	before := record
	if operation == "" {
		var input map[string]json.RawMessage
		if !decodeCredentialBody(r, &input) || input == nil {
			sysValidationError(w, "body", "INVALID_VALUE")
			return true
		}
		if draft, exists := input["draft"]; exists {
			var fields map[string]json.RawMessage
			if len(input) != 1 || json.Unmarshal(draft, &fields) != nil || fields == nil {
				sysValidationError(w, "draft", "INVALID_VALUE")
				return true
			}
			input = fields
		}
		draft := copyContent(record.Draft)
		if draft == nil {
			draft = map[string]string{}
		}
		for field, raw := range input {
			var value string
			allowed := field == "EN" || field == "ES" || field == "VI"
			if kind == "BRANDING" {
				_, allowed = record.Draft[field]
			}
			if !allowed || json.Unmarshal(raw, &value) != nil {
				sysValidationError(w, field, "INVALID_VALUE")
				return true
			}
			if field == "font_family" && value != "System Sans" && value != "Inter" && value != "Source Sans 3" {
				sysValidationError(w, field, "INVALID_VALUE")
				return true
			}
			draft[field] = value
		}
		record.Draft = draft
		record.Version++
	} else {
		if operation == "rollback" {
			if len(record.History) < 2 {
				sysValidationError(w, "version", "INVALID_VALUE")
				return true
			}
			record.Published = copyContent(record.History[len(record.History)-2].State)
		} else {
			record.Published = copyContent(record.Draft)
		}
		record.Version++
		record.History = append(record.History, contentPublication{Version: record.Version, PublishedAt: time.Now().UTC().Format(time.RFC3339Nano), PublishedBy: s.users[actor].ID, State: copyContent(record.Published)})
	}
	record.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)
	s.putContent(record)
	action := operation
	if action == "" {
		action = "draft.changed"
	}
	s.recordLocked(actor, kind+"/"+key, strings.ToLower(kind)+"."+action, nil)
	event := &s.audit[len(s.audit)-1]
	event.Before = map[string]any{"version": before.Version, "updated_at": before.UpdatedAt}
	event.After = map[string]any{"version": record.Version, "updated_at": record.UpdatedAt}
	if operation == "" {
		event.Before["draft"], event.After["draft"] = before.Draft, record.Draft
	} else {
		event.Before["published"], event.After["published"] = before.Published, record.Published
	}
	s.saveLocked()
	jsonResponse(w, 200, record)
	return true
}
