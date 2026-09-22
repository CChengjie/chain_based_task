package main

import (
	"encoding/base64"
	"encoding/json"
	"net/http"
	"path/filepath"
	"strings"
)

func init() { registrations = append(registrations, registerSYS05) }

func registerSYS05(s *state, mux *http.ServeMux) {
	s.stage = "C311-REF-SYS-05"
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
		cleanName := filepath.Base(input.Name)
		if cleanName != input.Name || len(cleanName) < 1 || len(cleanName) > 120 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		if input.MediaType != "" && input.MediaType != "text/plain" && input.MediaType != "image/png" && input.MediaType != "image/jpeg" && input.MediaType != "application/pdf" {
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
		s.attachments[input.ID] = input
		s.recordLocked(actorFrom(r, s), input.ID, "attachment.created", map[string]string{"name": input.Name})
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"attachment_id": input.ID})
	})
	mux.HandleFunc("/api/v1/system/attachments/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/system/attachments/")
		s.mu.Lock()
		item, ok := s.attachments[id]
		actor := actorFrom(r, s)
		s.mu.Unlock()
		if !ok || (actor != item.Owner && actor != "platform-admin") {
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
		allowed := actor == "platform-admin" || s.permitted(actor, "system.reports.read")
		s.mu.Unlock()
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
