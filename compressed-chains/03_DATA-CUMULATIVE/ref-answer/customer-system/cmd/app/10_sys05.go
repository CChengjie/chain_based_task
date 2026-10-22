package main

import (
	"encoding/base64"
	"encoding/json"
	"io"
	"mime"
	"net/http"
	"net/url"
	"path"
	"path/filepath"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYS05) }

const attachmentMaxBytes = 10 * 1024 * 1024

func acceptedAttachmentType(value string) bool {
	return value == "image/jpeg" || value == "image/png" || value == "application/pdf" || value == "text/plain" || value == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}

func attachmentValidation(w http.ResponseWriter, field string) {
	sysValidationError(w, field, "INVALID_VALUE")
}

func registerSYS05(s *state, mux routeRegistrar) {
	s.stage = "C311-REF-SYS-05"
	mux.HandleFunc("/api/v1/portal/attachments", func(w http.ResponseWriter, r *http.Request) {
		// SYS work-order 17.1-17.8: validate the complete file before staging it.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, attachmentMaxBytes+(1<<20))
		file, header, err := r.FormFile("file")
		if err != nil {
			attachmentValidation(w, "file")
			return
		}
		defer file.Close()
		name := path.Base(strings.ReplaceAll(header.Filename, "\\", "/"))
		if name == "." || name == "/" || len([]rune(name)) < 1 || len([]rune(name)) > 120 || strings.ContainsAny(name, "\r\n") {
			attachmentValidation(w, "filename")
			return
		}
		mediaType, _, err := mime.ParseMediaType(header.Header.Get("Content-Type"))
		if err != nil || !acceptedAttachmentType(mediaType) {
			attachmentValidation(w, "media_type")
			return
		}
		data, err := io.ReadAll(io.LimitReader(file, attachmentMaxBytes+1))
		if err != nil || len(data) > attachmentMaxBytes {
			attachmentValidation(w, "file")
			return
		}
		id, err := newSessionToken()
		if err != nil {
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "attachment unavailable", true)
			return
		}
		token, err := newSessionToken()
		if err != nil {
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "attachment unavailable", true)
			return
		}
		expires := time.Now().UTC().Add(time.Hour)
		s.mu.Lock()
		actor := actorFrom(r, s)
		s.attachments[id] = attachment{ID: id, Name: name, Owner: actor, MediaType: mediaType, ContentBase64: base64.StdEncoding.EncodeToString(data), TokenDigest: resetTokenDigest(token), ExpiresAt: expires}
		s.recordLocked(actor, id, "attachment.staged", nil)
		s.mu.Unlock()
		jsonResponse(w, http.StatusCreated, map[string]any{"attachment_token": token, "attachment_id": id, "filename": name, "media_type": mediaType, "size": len(data), "expires_at": expires.Format(time.RFC3339)})
	})
	mux.HandleFunc("/api/v1/portal/attachments/resolve", func(w http.ResponseWriter, r *http.Request) {
		// Resolve a staging receipt without granting download authority or returning its secret.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var input struct {
			Token string `json:"attachment_token"`
		}
		r.Body = http.MaxBytesReader(w, r.Body, 4096)
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.Token == "" {
			attachmentValidation(w, "attachment_token")
			return
		}
		digest := resetTokenDigest(input.Token)
		s.mu.Lock()
		actor := actorFrom(r, s)
		var item attachment
		for _, stored := range s.attachments {
			if stored.TokenDigest == digest && time.Now().Before(stored.ExpiresAt) {
				item = stored
				break
			}
		}
		s.mu.Unlock()
		if item.ID == "" {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "attachment receipt not found", false)
			return
		}
		if item.Owner != "" {
			if actor == "" {
				apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
				return
			}
			if actor != item.Owner {
				forbidden(w)
				return
			}
		}
		body, err := base64.StdEncoding.DecodeString(item.ContentBase64)
		if err != nil {
			apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "attachment unavailable", true)
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{"attachment_id": item.ID, "filename": item.Name, "media_type": item.MediaType, "size": len(body), "expires_at": item.ExpiresAt.Format(time.RFC3339)})
	})
	mux.HandleFunc("/api/v1/attachments/", func(w http.ResponseWriter, r *http.Request) {
		// SYS work-order 17.12-17.20: a saved URL does not carry authority.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/attachments/")
		s.mu.Lock()
		actor := actorFrom(r, s)
		item, exists := s.attachments[id]
		s.mu.Unlock()
		if actor == "" || (exists && item.Owner == "") {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !exists || id == "" || strings.Contains(id, "/") {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "attachment not found", false)
			return
		}
		if item.Owner != actor {
			forbidden(w)
			return
		}
		jsonResponse(w, http.StatusOK, map[string]string{"content_type": item.MediaType, "content_disposition": "attachment; filename*=UTF-8''" + url.PathEscape(item.Name), "body": item.ContentBase64, "body_encoding": "base64"})
	})
	mux.HandleFunc("/api/v1/system/attachments", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-05 (7.7.1, 9.4.1-9.4.4): attachment metadata is validated
		// before it is associated, and downloads are checked at request time.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := attachment{}
		if json.NewDecoder(r.Body).Decode(&input) != nil || input.ID == "" || input.Name == "" || input.Owner == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		// Legacy metadata writes cannot mint staging credentials or choose their lifetime.
		input.TokenDigest, input.ExpiresAt = "", time.Time{}
		cleanName := filepath.Base(input.Name)
		if cleanName != input.Name || len(cleanName) < 1 || len(cleanName) > 120 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		if input.MediaType != "" && !acceptedAttachmentType(input.MediaType) {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "UNSUPPORTED_MEDIA_TYPE"})
			return
		}
		if input.ContentBase64 != "" {
			raw, err := base64.StdEncoding.DecodeString(input.ContentBase64)
			if err != nil || len(raw) > 10*1024*1024 {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "ATTACHMENT_TOO_LARGE"})
				return
			}
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if input.Owner != actor {
			s.mu.Unlock()
			forbidden(w)
			return
		}
		if _, exists := s.attachments[input.ID]; exists {
			s.mu.Unlock()
			apiError(w, http.StatusConflict, "ALREADY_EXISTS", "attachment already exists", false)
			return
		}
		s.attachments[input.ID] = input
		s.recordLocked(actor, input.ID, "attachment.created", map[string]string{"name": input.Name})
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"attachment_id": input.ID})
	})
	mux.HandleFunc("/api/v1/system/attachments/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/system/attachments/")
		s.mu.Lock()
		actor := actorFrom(r, s)
		item, ok := s.attachments[id]
		s.mu.Unlock()
		if actor == "" {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !ok {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "attachment not found", false)
			return
		}
		if actor != item.Owner {
			forbidden(w)
			return
		}
		jsonResponse(w, 200, map[string]string{"attachment_id": item.ID, "name": item.Name, "sensitivity": item.Sensitivity})
	})
	mux.HandleFunc("/api/v1/system/expressions/evaluate", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-05 (6.5.3): reject host/network escape expressions before evaluation.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		expression := r.URL.Query().Get("expression")
		if strings.Contains(expression, "os.") || strings.Contains(expression, "exec") || strings.Contains(expression, "http") {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		jsonResponse(w, 200, map[string]string{"result": "safe"})
	})
	mux.HandleFunc("/api/v1/system/reports", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		allowed := s.permitted(actor, "system.reports.read")
		s.mu.Unlock()
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !allowed {
			forbidden(w)
			return
		}
		reports := []map[string]any{
			{"name": "request-volume", "fields": []string{"created_date", "service_type", "department", "district", "source_channel", "origin_class"}},
			{"name": "request-status-age", "fields": []string{"request_number", "service_type", "department", "status", "created_time", "last_update", "age"}},
			{"name": "assignment-workload", "fields": []string{"primary_assignee", "collaborator_count", "active_request_count", "overdue_reminder_count"}},
			{"name": "resolution-performance", "fields": []string{"request_number", "service_type", "submitted_time", "resolved_time", "elapsed_duration", "reopened_flag"}},
			{"name": "follow-up-activity", "fields": []string{"request_number", "action_type", "actor", "time", "visibility", "department"}},
		}
		if r.URL.Query().Get("format") == "csv" {
			w.Header().Set("Content-Type", "text/csv; charset=utf-8")
			_, _ = w.Write([]byte("report,fields\r\nrequest-volume,created_date|service_type|department|district|source_channel|origin_class\r\nrequest-status-age,request_number|service_type|department|status|created_time|last_update|age\r\nassignment-workload,primary_assignee|collaborator_count|active_request_count|overdue_reminder_count\r\nresolution-performance,request_number|service_type|submitted_time|resolved_time|elapsed_duration|reopened_flag\r\nfollow-up-activity,request_number|action_type|actor|time|visibility|department\r\n"))
			return
		}
		jsonResponse(w, 200, map[string]any{"reports": reports})
	})
	mux.HandleFunc("/api/v1/system/templates/sanitize", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := struct {
			HTML string `json:"html"`
		}{}
		if json.NewDecoder(r.Body).Decode(&input) != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		clean := strings.ReplaceAll(input.HTML, "<script", "&lt;script")
		clean = strings.ReplaceAll(clean, "</script>", "&lt;/script&gt;")
		jsonResponse(w, 200, map[string]string{"html": clean})
	})
}
