package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/csv"
	"encoding/json"
	"net/http"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYSAudit) }
func auditJSON(v map[string]any) string {
	if v == nil {
		return "{}"
	}
	b, _ := json.Marshal(v)
	return string(b)
}
func (s *state) auditItems(actor string, r *http.Request) []auditEvent {
	out := []auditEvent{}
	q := r.URL.Query()
	for _, e := range s.audit {
		if !s.inScope(actor, e.Departments, e.Districts) {
			continue
		}
		if q.Get("entity_type") != "" && q.Get("entity_type") != e.EntityType {
			continue
		}
		if q.Get("event_type") != "" && q.Get("event_type") != e.Action {
			continue
		}
		if q.Get("actor_id") != "" && q.Get("actor_id") != e.Actor {
			continue
		}
		instant, _ := time.Parse(time.RFC3339Nano, e.Time)
		if from, err := time.Parse(time.RFC3339, q.Get("from")); err == nil && instant.Before(from) {
			continue
		}
		if to, err := time.Parse(time.RFC3339, q.Get("to")); err == nil && instant.After(to) {
			continue
		}
		out = append(out, e)
	}
	sort.Slice(out, func(i, j int) bool {
		if out[i].Time == out[j].Time {
			return out[i].ID < out[j].ID
		}
		return out[i].Time < out[j].Time
	})
	return out
}
func auditFilters(r *http.Request) map[string]string {
	out := map[string]string{}
	for _, key := range []string{"entity_type", "event_type", "actor_id", "from", "to"} {
		if v := r.URL.Query().Get(key); v != "" {
			out[key] = v
		}
	}
	return out
}
func auditCursor(offset int) string {
	plain := strconv.Itoa(offset)
	h := hmac.New(sha256.New, []byte(os.Getenv("SESSION_SECRET")))
	h.Write([]byte(plain))
	return base64.RawURLEncoding.EncodeToString(append([]byte(plain+":"), h.Sum(nil)...))
}
func readAuditCursor(value string) (int, bool) {
	raw, err := base64.RawURLEncoding.DecodeString(value)
	if err != nil {
		return 0, false
	}
	split := strings.IndexByte(string(raw), ':')
	if split < 1 {
		return 0, false
	}
	n, err := strconv.Atoi(string(raw[:split]))
	return n, err == nil && n >= 0 && hmac.Equal([]byte(auditCursor(n)), []byte(value))
}
func registerSYSAudit(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/audit-events", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "service_agent", "supervisor", "department_manager", "platform_administrator")
		if !ok {
			return
		}
		size := 50
		if value := r.URL.Query().Get("page_size"); value != "" {
			n, e := strconv.Atoi(value)
			if e != nil || n < 1 || n > 100 {
				sysValidationError(w, "page_size", "INVALID_VALUE")
				return
			}
			size = n
		}
		offset := 0
		if value := r.URL.Query().Get("page_token"); value != "" {
			var valid bool
			offset, valid = readAuditCursor(value)
			if !valid {
				sysValidationError(w, "page_token", "INVALID_VALUE")
				return
			}
		}
		items := s.auditItems(actor, r)
		total := len(items)
		if offset > total {
			sysValidationError(w, "page_token", "INVALID_VALUE")
			return
		}
		end := offset + size
		var next any
		if end < total {
			next = auditCursor(end)
		} else {
			end = total
		}
		jsonResponse(w, 200, map[string]any{"items": items[offset:end], "next_page_token": next, "total_count": total, "applied_filters": auditFilters(r), "sort": []string{"occurred_at", "event_id"}})
	})
	mux.HandleFunc("/api/v1/staff/audit-events/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "service_agent", "supervisor", "department_manager", "platform_administrator")
		if !ok {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/staff/audit-events/")
		for _, e := range s.audit {
			if e.ID == id {
				if !s.inScope(actor, e.Departments, e.Districts) {
					forbidden(w)
					return
				}
				jsonResponse(w, 200, e)
				return
			}
		}
		apiError(w, 404, "NOT_FOUND", "audit event not found", false)
	})
	mux.HandleFunc("/api/v1/staff/audit-events/export", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "department_manager", "platform_administrator")
		if !ok {
			return
		}
		items := s.auditItems(actor, r)
		rows := [][]string{{"event_id", "entity_type", "entity_id", "event_type", "actor_type", "actor_id", "occurred_at", "source_channel", "before_values", "after_values", "correlation_id"}}
		for _, e := range items {
			rows = append(rows, []string{e.ID, e.EntityType, e.Object, e.Action, e.ActorType, e.Actor, e.Time, e.Source, auditJSON(e.Before), auditJSON(e.After), e.Correlation})
		}
		filters, _ := json.Marshal(auditFilters(r))
		s.recordLocked(actor, "audit-events", "export.created", map[string]string{"export_kind": "audit-events", "applied_filters": string(filters), "row_count": strconv.Itoa(len(items))})
		writeCSV(w, rows)
	})
	mux.HandleFunc("/api/v1/staff/contact-email-export", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "department_manager", "platform_administrator")
		if !ok {
			return
		}
		items := []user{}
		for _, u := range s.users {
			if u.ActorType == "constituent" && !u.EmailOptOut && s.inScope(actor, u.Departments, u.Districts) {
				items = append(items, u)
			}
		}
		sort.Slice(items, func(i, j int) bool { return strings.ToLower(items[i].Email) < strings.ToLower(items[j].Email) })
		rows := [][]string{{"email", "display_name", "contact_category", "preferred_language"}}
		for _, u := range items {
			rows = append(rows, []string{u.Email, u.DisplayName, u.ContactCategory, u.PreferredLanguage})
		}
		s.recordLocked(actor, "contact-emails", "export.created", map[string]string{"export_kind": "contact-emails", "applied_filters": "{}", "row_count": strconv.Itoa(len(items))})
		writeCSV(w, rows)
	})
}
func writeCSV(w http.ResponseWriter, rows [][]string) {
	w.Header().Set("Content-Type", "text/csv; charset=utf-8")
	writer := csv.NewWriter(w)
	writer.UseCRLF = true
	_ = writer.WriteAll(rows)
}
