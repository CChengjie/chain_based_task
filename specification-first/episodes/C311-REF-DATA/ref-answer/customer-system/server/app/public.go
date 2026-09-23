package app

import (
	"context"
	"encoding/json"
	"io"
	"net/http"
	"time"
)

const languageCookie = "city311_language"

type fieldError struct {
	Field string `json:"field"`
	Code  string `json:"code"`
}

// selectLanguage applies provisions 12.15 and 12.16.
func selectLanguage(request *http.Request) string {
	if value := request.URL.Query().Get("language"); supportedLanguage(value) {
		return value
	}
	if cookie, err := request.Cookie(languageCookie); err == nil && supportedLanguage(cookie.Value) {
		return cookie.Value
	}
	return defaultLanguage
}

func (server *service) help(writer http.ResponseWriter, request *http.Request) {
	if !server.ready() || (server.city == nil && server.helpStore == nil) {
		writeUnavailable(writer)
		return
	}
	if server.city != nil {
		server.publishedHelp(writer, request)
		return
	}

	ctx, cancel := context.WithTimeout(request.Context(), 2*time.Second)
	defer cancel()
	record, found, err := server.helpStore.Help(ctx, request.PathValue("help_key"))
	if err != nil {
		server.logger.Event("warn", "database", "help_read_failed", map[string]any{"error_type": errorType(err)})
		writeUnavailable(writer)
		return
	}
	if !found {
		writeJSON(writer, http.StatusNotFound, map[string]any{
			"error":     "NOT_FOUND",
			"message":   "The requested help item was not found.",
			"retryable": false,
		})
		return
	}

	language := server.selectLanguageWithAccount(request)
	content, contentLanguage := localised(record.Content, language)
	writeJSON(writer, http.StatusOK, map[string]any{
		"help_key":         record.HelpKey,
		"context_key":      record.ContextKey,
		"language":         language,
		"content_language": contentLanguage,
		"content":          content,
		"version":          record.Version,
		"updated_at":       record.UpdatedAt.UTC().Format(time.RFC3339Nano),
	})
}

type statusItem struct {
	Value         string `json:"value"`
	Label         string `json:"label"`
	LabelLanguage string `json:"label_language"`
}

type valueItem struct {
	Value string `json:"value"`
}

type vocabularySummary struct {
	ServiceRequestStatus []statusItem `json:"service_request_status"`
	SourceChannel        []valueItem  `json:"source_channel"`
	OriginClass          []valueItem  `json:"origin_class"`
	RelationshipType     []valueItem  `json:"relationship_type"`
	ReminderStatus       []valueItem  `json:"reminder_status"`
	ReminderChannel      []valueItem  `json:"reminder_channel"`
	Language             []valueItem  `json:"language"`
	CustomFieldType      []valueItem  `json:"custom_field_type"`
}

func (server *service) vocabularies(writer http.ResponseWriter, request *http.Request) {
	language := server.selectLanguageWithAccount(request)
	summary := vocabularySummary{}
	for _, status := range publicVocabularies[0].Values {
		label, labelLanguage := localised(server.catalogue.ServiceRequestStatus[status], language)
		summary.ServiceRequestStatus = append(summary.ServiceRequestStatus, statusItem{Value: status, Label: label, LabelLanguage: labelLanguage})
	}
	targets := []*[]valueItem{&summary.SourceChannel, &summary.OriginClass, &summary.RelationshipType, &summary.ReminderStatus, &summary.ReminderChannel, &summary.Language, &summary.CustomFieldType}
	for index, target := range targets {
		for _, value := range publicVocabularies[index+1].Values {
			*target = append(*target, valueItem{Value: value})
		}
	}

	writeJSON(writer, http.StatusOK, map[string]any{
		"language":     language,
		"vocabularies": summary,
	})
}

func (server *service) setLanguage(writer http.ResponseWriter, request *http.Request) {
	body := map[string]json.RawMessage{}
	if err := json.NewDecoder(io.LimitReader(request.Body, 4096)).Decode(&body); err != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}

	raw, present := body["language"]
	var language string
	if !present || string(raw) == "null" {
		writeValidationError(writer, fieldError{Field: "/language", Code: "REQUIRED"})
		return
	}
	if err := json.Unmarshal(raw, &language); err != nil || !supportedLanguage(language) {
		if err == nil && language == "" {
			writeValidationError(writer, fieldError{Field: "/language", Code: "REQUIRED"})
			return
		}
		writeValidationError(writer, fieldError{Field: "/language", Code: "INVALID_VALUE"})
		return
	}

	http.SetCookie(writer, &http.Cookie{
		Name:     languageCookie,
		Value:    language,
		Path:     "/",
		HttpOnly: true,
		SameSite: http.SameSiteLaxMode,
	})
	if server.city != nil {
		if account, _ := server.accountForRequest(request); account != nil {
			_ = server.city.Update(request.Context(), func(state *CityState) error {
				if current := state.Accounts[account.ID]; current != nil {
					before := current.PreferredLanguage
					current.PreferredLanguage = language
					touchAccount(current)
					state.addAudit(account, "account", current.ID, "account.language.updated", requestIDFrom(request), map[string]any{"preferred_language": before}, map[string]any{"preferred_language": language}, nil)
				}
				return nil
			})
		}
	}
	writeJSON(writer, http.StatusOK, map[string]string{"language": language})
}

func (server *service) publishedHelp(writer http.ResponseWriter, request *http.Request) {
	key := request.PathValue("help_key")
	var record *AdminRecord
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		if found := state.Records["HELP:"+key]; found != nil {
			copy := *found
			record = &copy
		}
		return nil
	})
	if record == nil || record.Published == nil {
		server.notFound(writer, "The requested help item was not found.")
		return
	}
	language := server.selectLanguageWithAccount(request)
	translations, _ := record.Published.(map[string]any)
	content, contentLanguage := translations[language], language
	if content == nil {
		content, contentLanguage = translations["EN"], "EN"
	}
	contextKey := key
	for _, item := range helpItems {
		if item.HelpKey == key {
			contextKey = item.ContextKey
			break
		}
	}
	writeJSON(writer, http.StatusOK, map[string]any{
		"help_key":         key,
		"context_key":      contextKey,
		"language":         language,
		"content_language": contentLanguage,
		"content":          content,
		"version":          record.Version,
		"updated_at":       record.UpdatedAt,
	})
}

func writeValidationError(writer http.ResponseWriter, errors ...fieldError) {
	writeJSON(writer, http.StatusUnprocessableEntity, map[string]any{
		"error":     "VALIDATION_ERROR",
		"message":   "The request contains invalid fields.",
		"retryable": false,
		"errors":    errors,
	})
}

func writeUnavailable(writer http.ResponseWriter) {
	writeJSON(writer, http.StatusServiceUnavailable, map[string]any{
		"error":     "TEMPORARILY_UNAVAILABLE",
		"message":   "The database dependency is unavailable.",
		"retryable": true,
	})
}
