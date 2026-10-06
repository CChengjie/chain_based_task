package main

import (
	"bytes"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strings"
	"time"
)

func sysExportActor(s *state, w http.ResponseWriter, r *http.Request) (string, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	a := actorFrom(r, s)
	if a == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	if s.permitted(a, "platform_administrator") || s.permitted(a, "department_manager") || s.users[a].ActorType == "platform_administrator" {
		return a, true
	}
	apiError(w, 403, "FORBIDDEN", "role required", false)
	return "", false
}
func init() { registrations = append(registrations, registerSYSExportsAPI) }
func registerSYSExportsAPI(s *state, mux *http.ServeMux) {
	for _, kind := range []string{"audit-events", "contact-emails"} {
		kind := kind
		path := "/api/v1/staff/audit-events/export"
		if kind == "contact-emails" {
			path = "/api/v1/staff/contact-email-export"
		}
		mux.HandleFunc(path, func(w http.ResponseWriter, r *http.Request) {
			if !requireMethod(w, r, "POST") {
				return
			}
			actor, ok := sysExportActor(s, w, r)
			if !ok {
				return
			}
			var input map[string]any
			if json.NewDecoder(r.Body).Decode(&input) != nil {
				attachmentValidation(w, "body")
				return
			}
			filters := input["filters"]
			if filters == nil {
				filters = map[string]any{}
			}
			filterMap, ok := filters.(map[string]any)
			if !ok {
				attachmentValidation(w, "filters")
				return
			}
			for key, values := range r.URL.Query() {
				if len(values) != 1 {
					attachmentValidation(w, "filters")
					return
				}
				filterMap[key] = values[0]
			}
			allowed := map[string]bool{"event_type": true, "actor_id": true, "entity_type": true, "entity_id": true, "occurred_at_from": true, "occurred_at_to": true}
			for key, value := range filterMap {
				if !allowed[key] {
					attachmentValidation(w, "filters")
					return
				}
				if _, ok := value.(string); !ok {
					attachmentValidation(w, "filters")
					return
				}
				if strings.HasPrefix(key, "occurred_at_") {
					if _, e := time.Parse(time.RFC3339, value.(string)); e != nil {
						attachmentValidation(w, "filters")
						return
					}
				}
			}
			s.mu.Lock()
			columns := strings.Split("event_id,entity_type,entity_id,event_type,actor_type,actor_id,occurred_at,source_channel,before_values,after_values,correlation_id", ",")
			rows := []map[string]any{}
			if kind == "audit-events" {
				all := requiredExportRowsLocked(s, kind, time.Time{})
				for i, row := range all {
					if !dataAuditVisibleLocked(s, actor, s.audit[i]) {
						continue
					}
					match := true
					for k, v := range filterMap {
						if k == "occurred_at_from" {
							match = match && fmt.Sprint(row["occurred_at"]) >= v.(string)
						} else if k == "occurred_at_to" {
							match = match && fmt.Sprint(row["occurred_at"]) <= v.(string)
						} else {
							match = match && fmt.Sprint(row[k]) == v.(string)
						}
					}
					if match {
						rows = append(rows, row)
					}
				}
				sort.Slice(rows, func(i, j int) bool {
					a, b := fmt.Sprint(rows[i]["occurred_at"]), fmt.Sprint(rows[j]["occurred_at"])
					if a == b {
						return fmt.Sprint(rows[i]["event_id"]) < fmt.Sprint(rows[j]["event_id"])
					}
					return a < b
				})
			} else {
				columns = []string{"email", "display_name", "contact_category", "preferred_language"}
				for _, u := range s.users {
					if u.ActorType == "constituent" && !u.EmailOptOut && u.Email != "" {
						rows = append(rows, map[string]any{"email": u.Email, "display_name": u.DisplayName, "contact_category": u.ContactCategory, "preferred_language": u.PreferredLanguage})
					}
				}
				sort.Slice(rows, func(i, j int) bool {
					return strings.ToLower(fmt.Sprint(rows[i]["email"])) < strings.ToLower(fmt.Sprint(rows[j]["email"]))
				})
			}
			var buffer bytes.Buffer
			out := csv.NewWriter(&buffer)
			out.UseCRLF = true
			_ = out.Write(columns)
			for _, row := range rows {
				values := []string{}
				for _, column := range columns {
					value := row[column]
					text := ""
					if column == "before_values" || column == "after_values" {
						b, _ := json.Marshal(value)
						text = string(b)
					} else if value != nil {
						text = fmt.Sprint(value)
					}
					values = append(values, text)
				}
				_ = out.Write(values)
			}
			out.Flush()
			after := map[string]any{"export_kind": kind, "applied_filters": filterMap, "row_count": len(rows), "occurred_at": time.Now().UTC().Format(time.RFC3339)}
			b, _ := json.Marshal(after)
			s.recordLocked(actor, kind, "export.completed", map[string]string{"entity_type": "export", "after_values": string(b), "export_kind": kind, "row_count": fmt.Sprint(len(rows)), "correlation_id": w.Header().Get("X-Request-Id")})
			s.mu.Unlock()
			w.Header().Set("Content-Type", "text/csv; charset=utf-8")
			w.WriteHeader(200)
			_, _ = w.Write(buffer.Bytes())
		})
	}
}

// Strip every stored authority value from persisted audit snapshots.
func sysExportSafeValues(raw string) map[string]any {
	result := map[string]any{}
	_ = json.Unmarshal([]byte(raw), &result)
	if result == nil {
		return map[string]any{}
	}
	var clean func(any) any
	clean = func(value any) any {
		switch v := value.(type) {
		case map[string]any:
			out := map[string]any{}
			for key, item := range v {
				k := strings.ToLower(key)
				// A literal omission marker is not a stored secret. Preserve
				// only this exact scalar to identify the redacted changed field;
				// arbitrary passwords, hashes and nested structures stay excluded.
				if k == "password" && func() bool { value, ok := item.(string); return ok && value == "[REDACTED]" }() {
					out[key] = "[REDACTED]"
					continue
				}
				if strings.Contains(k, "password") || strings.Contains(k, "secret") || strings.Contains(k, "token") || strings.Contains(k, "federated_subject") || k == "session" || k == "cookie" || k == "authorization" {
					continue
				}
				out[key] = clean(item)
			}
			return out
		case []any:
			out := make([]any, len(v))
			for i, item := range v {
				out[i] = clean(item)
			}
			return out
		default:
			return v
		}
	}
	return clean(result).(map[string]any)
}
