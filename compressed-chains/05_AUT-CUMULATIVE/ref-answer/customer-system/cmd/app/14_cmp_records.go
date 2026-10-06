package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"
)

type cmpRevision struct {
	Version    int                       `json:"version"`
	ChangeKind string                    `json:"change_kind"`
	ChangedBy  string                    `json:"changed_by"`
	ChangedAt  string                    `json:"changed_at"`
	Changes    map[string]map[string]any `json:"changes"`
}

func cmpAuthorize(s *state, w http.ResponseWriter, r *http.Request, admin bool) bool {
	s.mu.Lock()
	actor := cmpActorLocked(s, r)
	account := s.users[actor]
	allowed := actor == "platform-admin" || account.ActorType == "platform_administrator" || s.roles[actor]["platform_administrator"]
	s.mu.Unlock()
	if actor == "" {
		apiErrorCMP(w, 401, "UNAUTHENTICATED", "sign in required", false)
		return false
	}
	if account.ActorType == "constituent" {
		apiErrorCMP(w, 403, "FORBIDDEN", "staff authority required", false)
		return false
	}
	if admin && !allowed {
		apiErrorCMP(w, 403, "FORBIDDEN", "administrator authority required", false)
		return false
	}
	return true
}

func cmpActorLocked(s *state, r *http.Request) string {
	if s.sessionTimes == nil {
		// Legacy in-memory CMP fixtures predate SYS session lifetimes.
		return s.sessions[sessionToken(r)]
	}
	return actorFrom(r, s)
}

func cmpRecordBody(r *http.Request) (map[string]any, bool) {
	var body struct {
		Values map[string]any `json:"values"`
	}
	d := json.NewDecoder(r.Body)
	d.DisallowUnknownFields()
	if d.Decode(&body) != nil || body.Values == nil {
		return nil, false
	}
	return body.Values, true
}

func cmpActiveValues(m cmpModule, values map[string]any) map[string]any {
	filtered := make(map[string]any, len(values))
	for key, value := range values {
		filtered[key] = value
	}
	for _, field := range m.Fields {
		if field["active"] == false {
			if handle, ok := field["handle"].(string); ok {
				delete(filtered, handle)
			}
		}
	}
	return filtered
}

func cmpIfMatch(w http.ResponseWriter, r *http.Request, current int) bool {
	match := r.Header.Get("If-Match")
	if match == "" {
		apiErrorCMP(w, 428, "EXPECTED_VERSION_REQUIRED", "If-Match is required", false)
		return false
	}
	if !regexp.MustCompile(`^"[0-9]+"$`).MatchString(match) {
		apiErrorCMP(w, 428, "EXPECTED_VERSION_REQUIRED", "If-Match must be a quoted decimal", false)
		return false
	}
	n, _ := strconv.Atoi(strings.Trim(match, "\""))
	if n != current {
		jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "stale version", "retryable": false, "current_version": current})
		return false
	}
	return true
}

// Work-order 6.1-6.14, 7.1-7.11 and 8.1-8.11: validate before mutation, version every write.
func handleCMPRecords(s *state, w http.ResponseWriter, r *http.Request, m cmpModule, rest []string) {
	if !cmpAuthorize(s, w, r, false) {
		return
	}
	if len(rest) == 0 {
		if r.Method == http.MethodGet {
			s.mu.Lock()
			items := make([]cmpRecord, 0, len(s.records[m.ID]))
			actor := cmpActorLocked(s, r)
			for _, rec := range s.records[m.ID] {
				if !cmpPermissionAllowedLocked(s, actor, s.modules[m.ID], "read", &rec) {
					continue
				}
				items = append(items, rec)
			}
			s.mu.Unlock()
			sort.Slice(items, func(i, j int) bool { return items[i].ID < items[j].ID })
			cmpRecordListResponse(s, w, r, m, items)
			return
		}
		if r.Method != http.MethodPost {
			apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
			return
		}
		values, ok := cmpRecordBody(r)
		if !ok {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "values are required", false)
			return
		}
		values = cmpActiveValues(m, values)
		if issues := cmpFieldErrors(m, values, nil); len(issues) > 0 {
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid record", "retryable": false, "errors": issues})
			return
		}
		idBytes := make([]byte, 16)
		if _, err := rand.Read(idBytes); err != nil {
			apiErrorCMP(w, 500, "INTERNAL_ERROR", "record identifier unavailable", true)
			return
		}
		s.mu.Lock()
		actor := cmpActorLocked(s, r)
		s.mu.Unlock()
		now := time.Now().UTC().Format(time.RFC3339Nano)
		rec := cmpRecord{ID: hex.EncodeToString(idBytes), NamespaceID: m.NamespaceID, ModuleID: m.ID, Values: values, Version: 1, CreatedAt: now, UpdatedAt: now, CreatedBy: actor, UpdatedBy: actor}
		s.mu.Lock()
		if issues := cmpRecordFieldErrorsLocked(s, m, values, nil, ""); len(issues) > 0 {
			s.mu.Unlock()
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid record", "retryable": false, "errors": issues})
			return
		}
		if !cmpPermissionAllowedLocked(s, actor, s.modules[m.ID], "create", &rec) {
			s.mu.Unlock()
			apiErrorCMP(w, 403, "FORBIDDEN", "record permission required", false)
			return
		}
		prepared, writes, attachmentIssues := cmpAttachmentPrepare(s, m, values, nil, actor)
		if len(attachmentIssues) > 0 {
			s.mu.Unlock()
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid attachment", "retryable": false, "errors": attachmentIssues})
			return
		}
		if !cmpAttachmentCommit(s, writes) {
			s.mu.Unlock()
			apiErrorCMP(w, 500, "INTERNAL_ERROR", "attachment store unavailable", true)
			return
		}
		rec.Values = prepared
		if s.records[m.ID] == nil {
			s.records[m.ID] = map[string]cmpRecord{}
		}
		s.records[m.ID][rec.ID] = rec
		s.revisions[rec.ID] = []cmpRevision{{Version: 1, ChangeKind: "CREATED", ChangedBy: actor, ChangedAt: now, Changes: cmpChanges(nil, values)}}
		cmpRecordDomainMetadataLocked(s, m, rec, "CREATED")
		autQueueDomainEventLocked(s, m, rec, "CREATED", actor)
		s.recordLocked(actor, rec.ID, "record.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "record", "before_values": "{}", "after_values": sysAuditSnapshot(rec)}))
		s.mu.Unlock()
		jsonResponse(w, 201, rec)
		return
	}
	id := rest[0]
	s.mu.Lock()
	rec, exists := s.records[m.ID][id]
	history := append([]cmpRevision(nil), s.revisions[id]...)
	s.mu.Unlock()
	if len(rest) == 2 && rest[1] == "revisions" && r.Method == http.MethodGet {
		if !exists && len(history) == 0 {
			apiErrorCMP(w, 404, "NOT_FOUND", "record not found", false)
			return
		}
		sort.Slice(history, func(i, j int) bool { return history[i].Version > history[j].Version })
		jsonResponse(w, 200, map[string]any{"record_id": id, "items": history})
		return
	}
	if len(rest) != 1 || !exists {
		apiErrorCMP(w, 404, "NOT_FOUND", "record not found", false)
		return
	}
	if r.Method == http.MethodGet {
		jsonResponse(w, 200, rec)
		return
	}
	if r.Method != http.MethodPatch && r.Method != http.MethodDelete {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		return
	}
	if !cmpIfMatch(w, r, rec.Version) {
		return
	}
	var values map[string]any
	if r.Method == http.MethodPatch {
		var ok bool
		values, ok = cmpRecordBody(r)
		if !ok {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "values are required", false)
			return
		}
		values = cmpActiveValues(m, values)
		if issues := cmpFieldErrors(m, values, rec.Values); len(issues) > 0 {
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid record", "retryable": false, "errors": issues})
			return
		}
	}
	s.mu.Lock()
	actor := cmpActorLocked(s, r)
	s.mu.Unlock()
	now := time.Now().UTC().Format(time.RFC3339Nano)
	s.mu.Lock()
	defer s.mu.Unlock()
	current, ok := s.records[m.ID][id]
	if !ok {
		apiErrorCMP(w, 404, "NOT_FOUND", "record not found", false)
		return
	}
	operation := "update"
	if r.Method == http.MethodDelete {
		operation = "delete"
	}
	if !cmpPermissionAllowedLocked(s, actor, s.modules[m.ID], operation, &current) {
		apiErrorCMP(w, 403, "FORBIDDEN", "record permission required", false)
		return
	}
	if current.Version != rec.Version {
		jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "stale version", "retryable": false, "current_version": current.Version})
		return
	}
	if r.Method == http.MethodPatch {
		if issues := cmpRecordFieldErrorsLocked(s, m, values, current.Values, id); len(issues) > 0 {
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid record", "retryable": false, "errors": issues})
			return
		}
	}
	if r.Method == http.MethodPatch {
		prepared, writes, attachmentIssues := cmpAttachmentPrepare(s, m, values, current.Values, actor)
		if len(attachmentIssues) > 0 {
			jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid attachment", "retryable": false, "errors": attachmentIssues})
			return
		}
		if !cmpAttachmentCommit(s, writes) {
			apiErrorCMP(w, 500, "INTERNAL_ERROR", "attachment store unavailable", true)
			return
		}
		values = prepared
	}
	changes := map[string]map[string]any{}
	kind := "UPDATED"
	if r.Method == http.MethodDelete {
		kind = "DELETED"
		changes = cmpChanges(current.Values, nil)
		delete(s.records[m.ID], id)
	} else {
		next := make(map[string]any, len(current.Values)+len(values))
		for k, v := range current.Values {
			next[k] = v
		}
		for k, v := range values {
			changes[k] = map[string]any{"before": next[k], "after": v}
			next[k] = v
		}
		current.Values = next
		current.Version++
		current.UpdatedAt = now
		current.UpdatedBy = actor
		s.records[m.ID][id] = current
	}
	version := rec.Version + 1
	s.revisions[id] = append(s.revisions[id], cmpRevision{Version: version, ChangeKind: kind, ChangedBy: actor, ChangedAt: now, Changes: changes})
	cmpRecordDomainMetadataLocked(s, m, current, kind)
	autQueueDomainEventLocked(s, m, current, kind, actor)
	afterAudit := sysAuditSnapshot(current)
	if kind == "DELETED" {
		afterAudit = "{}"
	}
	s.recordLocked(actor, id, "record."+strings.ToLower(kind), sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "record", "before_values": sysAuditSnapshot(rec), "after_values": afterAudit}))
	if kind == "DELETED" {
		w.WriteHeader(http.StatusNoContent)
	} else {
		jsonResponse(w, 200, current)
	}
}

func cmpChanges(before, after map[string]any) map[string]map[string]any {
	out := map[string]map[string]any{}
	for k, v := range after {
		out[k] = map[string]any{"before": before[k], "after": v}
	}
	for k, v := range before {
		if _, ok := after[k]; !ok {
			out[k] = map[string]any{"before": v, "after": nil}
		}
	}
	return out
}
