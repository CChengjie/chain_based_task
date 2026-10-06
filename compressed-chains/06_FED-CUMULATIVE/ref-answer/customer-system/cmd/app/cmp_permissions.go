package main

import (
	"encoding/json"
	"net/http"
	"strings"
)

func cmpDefaultPermissions() map[string]map[string]any {
	return map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}}
}
func cmpPermissionsValid(rules map[string]map[string]any, fields []map[string]any, allowRemoval bool) bool {
	for role, rule := range rules {
		switch role {
		case "platform_administrator", "workflow_designer", "service_agent", "supervisor", "department_manager":
		default:
			return false
		}
		if rule == nil {
			if allowRemoval {
				continue
			}
			return false
		}
		for _, key := range []string{"create", "read", "update", "delete"} {
			if _, ok := rule[key].(bool); !ok {
				return false
			}
		}
		for key := range rule {
			if key != "create" && key != "read" && key != "update" && key != "delete" && key != "condition" {
				return false
			}
		}
		if raw, exists := rule["condition"]; exists {
			condition, ok := raw.(map[string]any)
			if !ok {
				return false
			}
			switch condition["kind"] {
			case "creator":
				if len(condition) != 1 {
					return false
				}
			case "department", "district":
				field, ok := condition["field"].(string)
				if !ok || len(condition) != 2 {
					return false
				}
				found := false
				for _, definition := range fields {
					if definition["handle"] == field && definition["active"] != false {
						found = true
					}
				}
				if !found {
					return false
				}
			default:
				return false
			}
		}
	}
	return true
}

// Caller holds s.mu. Consult live membership and the live module every time.
func cmpPermissionAllowedLocked(s *state, actor string, m cmpModule, operation string, record *cmpRecord) bool {
	if actor == "" {
		return false
	}
	rules := m.Permissions
	if rules == nil {
		return false
	}
	account := s.users[actor]
	for role, rule := range rules {
		hasRole := s.roles[actor][role] || (role == "platform_administrator" && account.ActorType == "platform_administrator")
		if !hasRole || rule == nil || rule[operation] != true {
			continue
		}
		raw, conditional := rule["condition"]
		if !conditional || record == nil {
			return true
		}
		condition, _ := raw.(map[string]any)
		if condition["kind"] == "creator" {
			if record.CreatedBy == actor || (account.ID != "" && record.CreatedBy == account.ID) {
				return true
			}
			continue
		}
		field, _ := condition["field"].(string)
		members := account.DepartmentCodes
		if len(members) == 0 && account.Department != "" {
			members = []string{account.Department}
		}
		if condition["kind"] == "district" {
			members = account.DistrictCodes
		}
		values := []any{record.Values[field]}
		if list, ok := record.Values[field].([]any); ok {
			values = list
		}
		for _, value := range values {
			for _, member := range members {
				if value == member {
					return true
				}
			}
		}
	}
	return false
}
func cmpRecordRequestPermission(s *state, w http.ResponseWriter, r *http.Request, moduleID, recordID string) bool {
	operation := "read"
	switch r.Method {
	case http.MethodPost:
		if recordID == "" {
			operation = "create"
		} else {
			operation = "update"
		}
	case http.MethodPatch, http.MethodPut:
		operation = "update"
	case http.MethodDelete:
		operation = "delete"
	}
	if strings.HasSuffix(r.URL.Path, "/comments") {
		operation = "read"
	}
	s.mu.Lock()
	actor := cmpActorLocked(s, r)
	m, exists := s.modules[moduleID]
	var record *cmpRecord
	if recordID != "" {
		if rec, found := s.records[moduleID][recordID]; found {
			record = &rec
		}
	}
	allowed := !exists || cmpPermissionAllowedLocked(s, actor, m, operation, record)
	s.mu.Unlock()
	if !allowed {
		apiErrorCMP(w, 403, "FORBIDDEN", "record permission required", false)
	}
	return allowed
}

// Permission rules are a separate operation, not the versioned module PATCH.
func handleCMPPermissions(s *state, w http.ResponseWriter, r *http.Request, moduleID string) {
	if r.Method != http.MethodGet && r.Method != http.MethodPatch {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	m, exists := s.modules[moduleID]
	if !exists {
		apiErrorCMP(w, 404, "NOT_FOUND", "module not found", false)
		return
	}
	if m.Permissions == nil {
		m.Permissions = cmpDefaultPermissions()
	}
	if r.Method == http.MethodGet {
		jsonResponse(w, 200, map[string]any{"module_id": m.ID, "version": m.Version, "rules": m.Permissions})
		return
	}
	var body struct {
		Rules map[string]map[string]any `json:"rules"`
	}
	decoder := json.NewDecoder(r.Body)
	decoder.DisallowUnknownFields()
	if decoder.Decode(&body) != nil || body.Rules == nil || !cmpPermissionsValid(body.Rules, m.Fields, true) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid permission rules", false)
		return
	}
	next := make(map[string]map[string]any, len(m.Permissions))
	for role, rule := range m.Permissions {
		next[role] = rule
	}
	actor := cmpActorLocked(s, r)
	for role, rule := range body.Rules {
		before, _ := json.Marshal(map[string]any{"role": role, "rule": next[role]})
		after, _ := json.Marshal(map[string]any{"role": role, "rule": rule})
		if rule == nil {
			delete(next, role)
		} else {
			next[role] = rule
		}
		s.recordLocked(actor, m.ID, "module.permission.changed", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "module", "role": role, "before_values": string(before), "after_values": string(after)}))
	}
	m.Permissions = next
	m.Version++
	s.modules[m.ID] = m
	s.saveLocked()
	jsonResponse(w, 200, map[string]any{"module_id": m.ID, "version": m.Version, "rules": next})
}

// Parse method/action names only from declared route segments.
func cmpRecordRouteParts(parts []string) (moduleID, recordID string) {
	if len(parts) >= 4 && parts[1] == "modules" && parts[3] == "records" {
		moduleID = parts[2]
		if len(parts) >= 5 {
			recordID = strings.TrimSpace(parts[4])
		}
	}
	return
}
