package main

import (
	"encoding/json"
	"io"
	"net/http"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerSYS04) }

// Called with the state lock held so authorization and the following access
// observe the same account and permission state.
func sys04Actor(w http.ResponseWriter, r *http.Request, s *state, permission string) (string, bool) {
	actor := actorFrom(r, s)
	if actor == "" {
		jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
		return "", false
	}
	if !s.hasRole(actor, "platform_administrator") && !s.permitted(actor, permission) {
		forbidden(w)
		return "", false
	}
	return actor, true
}

func registerSYS04(s *state, mux routeRegistrar) {
	s.stage = "C311-REF-SYS-04"
	mux.HandleFunc("/api/v1/system/queues/enqueue", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		input := map[string]string{}
		_ = json.NewDecoder(r.Body).Decode(&input)
		s.mu.Lock()
		actor, ok := sys04Actor(w, r, s, "system.queues.write")
		if !ok {
			s.mu.Unlock()
			return
		}
		input["id"], _ = newSessionToken()
		delete(input, "created_at")
		delete(input, "updated_at")
		delete(input, "version")
		s.queues = append(s.queues, input)
		s.recordLocked(actor, "queue", "enqueued", nil)
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"status": "queued"})
	})
	mux.HandleFunc("/api/v1/system/reminders", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (7.8.4, 9.3.6-9.3.7): reminder creation records an
		// append-only audit event and exposes the resulting reminder state.
		if r.Method == http.MethodPost {
			input := map[string]string{}
			_ = json.NewDecoder(r.Body).Decode(&input)
			s.mu.Lock()
			actor, ok := sys04Actor(w, r, s, "system.reminders.write")
			if !ok {
				s.mu.Unlock()
				return
			}
			if input["due_at"] == "" {
				s.mu.Unlock()
				jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
				return
			}
			if input["channel"] == "" {
				input["channel"] = "email"
			}
			input["status"] = "scheduled"
			if input["recipient"] == "" {
				input["recipient"] = actor
			}
			input["id"], _ = newSessionToken()
			delete(input, "created_at")
			delete(input, "updated_at")
			delete(input, "version")
			s.reminders = append(s.reminders, input)
			s.recordLocked(actor, "reminder", "created", nil)
			if err := s.prepareDATARecordsLocked(); err != nil {
				s.transactionError = err
				s.mu.Unlock()
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "reminder unavailable", true)
				return
			}
			out := dataReminderProjectionLocked(s, input)
			s.mu.Unlock()
			jsonResponse(w, 201, out)
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		if _, ok := sys04Actor(w, r, s, "system.reminders.read"); !ok {
			s.mu.Unlock()
			return
		}
		out := []map[string]any{}
		for _, reminder := range s.reminders {
			out = append(out, dataReminderProjectionLocked(s, reminder))
		}
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"reminders": out})
	})
	mux.HandleFunc("/api/v1/system/reminders/", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (9.3.6): lifecycle transitions are explicit and idempotent.
		if r.Method != http.MethodPatch && r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPatch)
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/system/reminders/")
		var input map[string]string
		if json.NewDecoder(r.Body).Decode(&input) != nil {
			input = map[string]string{}
		}
		status := input["status"]
		if status == "" {
			status = input["action"]
		}
		s.mu.Lock()
		actor, ok := sys04Actor(w, r, s, "system.reminders.write")
		if !ok {
			s.mu.Unlock()
			return
		}
		if status != "snoozed" && status != "completed" && status != "cancelled" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		for _, reminder := range s.reminders {
			if reminder["id"] == id {
				reminder["status"] = status
				reminder["updated_at"] = time.Now().UTC().Format(time.RFC3339)
				s.recordLocked(actor, id, "reminder."+status, nil)
				s.mu.Unlock()
				jsonResponse(w, http.StatusOK, reminder)
				return
			}
		}
		s.mu.Unlock()
		jsonResponse(w, http.StatusNotFound, map[string]string{"error": "NOT_FOUND"})
	})
	mux.HandleFunc("/api/v1/system/calendar/import", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (7.4.1-7.4.4): UID is the stable key for repeat import
		// and known cancellation; UTC values retain their Z suffix.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, 1<<20))
		fields := map[string]string{}
		for _, line := range strings.Split(string(body), "\n") {
			if i := strings.IndexByte(line, ':'); i > 0 {
				fields[strings.TrimSpace(line[:i])] = strings.TrimSpace(line[i+1:])
			}
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := sys04Actor(w, r, s, "system.calendar.write")
		if !ok {
			return
		}
		uid := fields["UID"]
		if uid == "" {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		found := false
		for _, reminder := range s.reminders {
			if reminder["uid"] == uid {
				found = true
				if fields["STATUS"] == "CANCELLED" {
					reminder["status"] = "cancelled"
				} else {
					for _, key := range []string{"SUMMARY", "DTSTART", "DTEND", "DESCRIPTION", "STATUS", "RRULE", "LAST-MODIFIED"} {
						if fields[key] != "" {
							reminder[strings.ToLower(key)] = fields[key]
						}
					}
				}
				break
			}
		}
		if !found && fields["STATUS"] != "CANCELLED" {
			id, _ := newSessionToken()
			reminder := map[string]string{"id": id, "uid": uid, "status": "scheduled"}
			for _, key := range []string{"SUMMARY", "DTSTART", "DTEND", "DESCRIPTION", "STATUS", "RRULE", "LAST-MODIFIED"} {
				if fields[key] != "" {
					reminder[strings.ToLower(key)] = fields[key]
				}
			}
			s.reminders = append(s.reminders, reminder)
		}
		s.recordLocked(actor, uid, "calendar.imported", nil)
		jsonResponse(w, http.StatusOK, map[string]any{"updated": found, "ignored": !found && fields["STATUS"] == "CANCELLED"})
	})
	mux.HandleFunc("/api/v1/system/calendar/export", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := sys04Actor(w, r, s, "system.calendar.read"); !ok {
			return
		}
		var out strings.Builder
		out.WriteString("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n")
		for _, reminder := range s.reminders {
			out.WriteString("BEGIN:VEVENT\r\n")
			for _, key := range []string{"uid", "summary", "dtstart", "dtend", "description", "status", "rrule", "last-modified"} {
				if value := reminder[key]; value != "" {
					out.WriteString(strings.ToUpper(key) + ":" + value + "\r\n")
				}
			}
			out.WriteString("END:VEVENT\r\n")
		}
		out.WriteString("END:VCALENDAR\r\n")
		w.Header().Set("Content-Type", "text/calendar; charset=utf-8")
		_, _ = w.Write([]byte(out.String()))
	})
	mux.HandleFunc("/api/v1/system/actionlog", func(w http.ResponseWriter, r *http.Request) {
		// Work-order SYS-04 (9.7.1-9.7.4): audit reads are observable, while the
		// append-only state has no mutation route.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor, ok := sys04Actor(w, r, s, "system.audit.read")
		if !ok {
			s.mu.Unlock()
			return
		}
		events := s.auditItems(actor, r)
		s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"events": events})
	})
	mux.HandleFunc("/api/v1/system/smtp/check", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		_, ok := sys04Actor(w, r, s, "system.mail.check")
		s.mu.Unlock()
		if !ok {
			return
		}
		jsonResponse(w, 503, map[string]string{"error": "MAIL_TEMPORARILY_UNAVAILABLE"})
	})
}
