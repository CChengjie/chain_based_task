package main

import (
	"fmt"
	"net/http"
	"strconv"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerRPTAuditRead) }
func rptAuditReader(s *state, a string) bool {
	return rptAdmin(s, a) || s.permitted(a, "system.audit.read") || s.permitted(a, "service_agent") || s.permitted(a, "supervisor") || s.permitted(a, "department_manager")
}
func rptTombstoneAuditProjection(s *state, event auditEvent, actorID any) (string, any) {
	object := event.Object
	for key, raw := range s.values {
		if !strings.HasPrefix(key, "rpt.deleted.") || raw == "" {
			continue
		}
		actor := strings.TrimPrefix(key, "rpt.deleted.")
		d, ok := rptDeletionRead(s, actor)
		if !ok {
			continue
		}
		if object == actor {
			object = d.TombstoneID
		}
		if value, ok := actorID.(string); ok && value == actor {
			actorID = d.TombstoneID
		}
	}
	return object, actorID
}
func registerRPTAuditRead(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/audit-events/", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !rptAuditReader(s, actor) {
			apiError(w, 403, "FORBIDDEN", "audit authority required", false)
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/staff/audit-events/")
		index, err := strconv.Atoi(strings.TrimPrefix(id, "AE-"))
		if err != nil || index < 1 || index > len(s.audit) || id != fmt.Sprintf("AE-%012d", index) {
			apiError(w, 404, "NOT_FOUND", "audit event not found", false)
			return
		}
		event := s.audit[index-1]
		if !dataAuditVisibleLocked(s, actor, event) {
			apiError(w, 403, "FORBIDDEN", "audit event outside scope", false)
			return
		}
		if !requireMethod(w, r, "GET") {
			return
		}
		rows := requiredExportRowsLocked(s, "audit-events", time.Time{})
		row := rows[index-1]
		row["id"] = row["event_id"]
		jsonResponse(w, 200, row)
	})
}
