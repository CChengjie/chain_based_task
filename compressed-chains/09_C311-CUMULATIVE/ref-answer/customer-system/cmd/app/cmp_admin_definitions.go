package main

import (
	"encoding/json"
	"io"
	"net/http"
	"sort"
	"strings"
	"time"
)

func cmpDefinitionInput(r *http.Request, allowed map[string]bool) (map[string]any, bool) {
	var in map[string]any
	decoder := json.NewDecoder(io.LimitReader(r.Body, 1<<20))
	if decoder.Decode(&in) != nil || in == nil || decoder.Decode(new(any)) != io.EOF {
		return nil, false
	}
	for key := range in {
		if !allowed[key] {
			return nil, false
		}
	}
	return in, true
}
func cmpLocalizedLabels(value any) bool {
	labels, ok := value.(map[string]any)
	if !ok {
		return false
	}
	for _, language := range []string{"EN", "ES", "VI"} {
		text, ok := labels[language].(string)
		if !ok || strings.TrimSpace(text) == "" {
			return false
		}
	}
	return len(labels) == 3
}
func cmpDefinitionVersion(value any) int {
	switch n := value.(type) {
	case int:
		return n
	case float64:
		return int(n)
	}
	return 1
}
func cmpDefinitionLabel(labels any, r *http.Request) any {
	language := strings.ToUpper(strings.Split(strings.Split(r.Header.Get("Accept-Language"), ",")[0], "-")[0])
	if language != "EN" && language != "ES" && language != "VI" {
		language = "EN"
	}
	if values, ok := labels.(map[string]any); ok {
		return values[language]
	}
	if values, ok := labels.(map[string]string); ok {
		return values[language]
	}
	return ""
}
func cmpDefinitionProjection(value map[string]any, r *http.Request) map[string]any {
	out := map[string]any{}
	for key, v := range value {
		out[key] = v
	}
	out["label"] = cmpDefinitionLabel(value["labels"], r)
	return out
}
func cmpCustomDefinitionValid(in map[string]any) bool {
	typ, _ := in["type"].(string)
	switch typ {
	case "TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE":
	default:
		return false
	}
	if !cmpLocalizedLabels(in["labels"]) {
		return false
	}
	for _, key := range []string{"active", "required"} {
		if value, ok := in[key]; ok {
			if _, valid := value.(bool); !valid {
				return false
			}
		}
	}
	if typ == "SINGLE_CHOICE" || typ == "MULTI_CHOICE" {
		options, ok := in["options"].([]any)
		if !ok || len(options) == 0 {
			return false
		}
		known := map[string]bool{}
		for _, raw := range options {
			item, ok := raw.(map[string]any)
			if !ok {
				return false
			}
			value, ok := item["value"].(string)
			if !ok || value == "" || known[value] {
				return false
			}
			known[value] = true
			if active, ok := item["active"]; ok {
				if _, valid := active.(bool); !valid {
					return false
				}
			}
		}
	}
	return true
}
func cmpProjectCustomLocked(s *state, definition map[string]any) {
	moduleID, _ := definition["module_id"].(string)
	module := s.modules[moduleID]
	module.Fields = append([]map[string]any(nil), module.Fields...)
	key, _ := definition["field_key"].(string)
	field := map[string]any{"handle": key, "custom_field_key": key, "unique": false, "multi": false}
	for _, name := range []string{"labels", "type", "required", "default", "active", "options", "min_length", "max_length", "min", "max"} {
		field[name] = definition[name]
	}
	labels, _ := definition["labels"].(map[string]any)
	field["label"] = labels["EN"]
	if field["type"] == "SINGLE_CHOICE" {
		field["type"] = "SELECT"
	}
	if field["type"] == "MULTI_CHOICE" {
		field["type"] = "SELECT"
		field["multi"] = true
	}
	replaced := false
	for i, existing := range module.Fields {
		if existing["custom_field_key"] == key {
			module.Fields[i] = field
			replaced = true
			break
		}
	}
	if !replaced {
		module.Fields = append(module.Fields, field)
	}
	module.Version++
	module.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)
	s.modules[moduleID] = module
}
func registerCustomFieldAdmin(s *state, w http.ResponseWriter, r *http.Request) {
	key := strings.TrimPrefix(r.URL.Path, "/api/v1/admin/custom-fields")
	key = strings.TrimPrefix(key, "/")
	if (key == "" && r.Method != http.MethodGet && r.Method != http.MethodPost) || (key != "" && r.Method != http.MethodPatch) {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	if r.Method == http.MethodGet {
		items := []map[string]any{}
		keys := []string{}
		for key := range s.cmpFields {
			keys = append(keys, key)
		}
		sort.Strings(keys)
		for _, key := range keys {
			items = append(items, cmpDefinitionProjection(s.cmpFields[key], r))
		}
		jsonResponse(w, 200, map[string]any{"items": items})
		return
	}
	allowed := map[string]bool{}
	for _, name := range []string{"field_key", "module_id", "labels", "type", "required", "default", "active", "options", "min_length", "max_length", "min", "max"} {
		allowed[name] = true
	}
	in, ok := cmpDefinitionInput(r, allowed)
	if !ok {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid custom field", false)
		return
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	if key == "" {
		key, _ = in["field_key"].(string)
		moduleID, _ := in["module_id"].(string)
		module, exists := s.modules[moduleID]
		if key == "" || !exists || !cmpCustomDefinitionValid(in) {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid custom field", false)
			return
		}
		if _, exists := s.cmpFields[key]; exists {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "duplicate field key", false)
			return
		}
		for _, field := range module.Fields {
			if field["handle"] == key {
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "field key collides with module field", false)
				return
			}
		}
		for _, name := range []string{"default", "min_length", "max_length", "min", "max"} {
			if _, exists := in[name]; !exists {
				in[name] = nil
			}
		}
		if _, exists := in["options"]; !exists {
			in["options"] = []any{}
		}
		if _, exists := in["required"]; !exists {
			in["required"] = false
		}
		if _, exists := in["active"]; !exists {
			in["active"] = true
		}
		in["version"] = 1
		in["created_at"] = now
		in["updated_at"] = now
		s.cmpFields[key] = in
		cmpProjectCustomLocked(s, in)
		s.recordLocked(actor, key, "custom_field.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "custom_field", "before_values": "{}", "after_values": sysAuditSnapshot(in)}))
		jsonResponse(w, 201, cmpDefinitionProjection(in, r))
		return
	}
	old, exists := s.cmpFields[key]
	if !exists {
		apiErrorCMP(w, 404, "NOT_FOUND", "custom field not found", false)
		return
	}
	if !cmpIfMatch(w, r, cmpDefinitionVersion(old["version"])) {
		return
	}
	if _, supplied := in["field_key"]; supplied {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "field key is immutable", false)
		return
	}
	if _, supplied := in["module_id"]; supplied {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "module is immutable", false)
		return
	}
	if typ, supplied := in["type"]; supplied && typ != old["type"] {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "custom field type is immutable", false)
		return
	}
	updated := map[string]any{}
	for name, value := range old {
		updated[name] = value
	}
	for name, value := range in {
		updated[name] = value
	}
	if !cmpCustomDefinitionValid(updated) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid custom field", false)
		return
	}
	updated["version"] = cmpDefinitionVersion(old["version"]) + 1
	updated["updated_at"] = now
	s.cmpFields[key] = updated
	cmpProjectCustomLocked(s, updated)
	s.recordLocked(actor, key, "custom_field.updated", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "custom_field", "before_values": sysAuditSnapshot(old), "after_values": sysAuditSnapshot(updated)}))
	jsonResponse(w, 200, cmpDefinitionProjection(updated, r))
}

var cmpInitialCategories = [][4]string{{"RESIDENT", "Resident", "Residente", "Cư dân"}, {"BUSINESS", "Business", "Empresa", "Doanh nghiệp"}, {"BUSINESS_OWNER", "Business owner", "Propietario de empresa", "Chủ doanh nghiệp"}, {"VETERAN", "Veteran", "Veterano", "Cựu chiến binh"}, {"NEIGHBORHOOD_ASSOCIATION", "Neighborhood association", "Asociación vecinal", "Hội khu phố"}, {"GOVERNMENT", "Government", "Gobierno", "Chính quyền"}, {"OTHER", "Other", "Otro", "Khác"}}

func cmpEnsureCategoriesLocked(s *state) {
	if s.categories == nil {
		s.categories = map[string]map[string]any{}
	}
	for _, row := range cmpInitialCategories {
		if _, exists := s.categories[row[0]]; !exists {
			s.categories[row[0]] = map[string]any{"code": row[0], "labels": map[string]any{"EN": row[1], "ES": row[2], "VI": row[3]}, "active": true, "updated_at": "2026-09-20T00:00:00Z"}
		}
	}
}
func cmpContactCategoryAssignableLocked(s *state, code string) bool {
	cmpEnsureCategoriesLocked(s)
	category, exists := s.categories[code]
	return exists && category["active"] == true
}
func registerContactCategory(s *state, w http.ResponseWriter, r *http.Request) {
	code := strings.TrimPrefix(strings.TrimPrefix(r.URL.Path, "/api/v1/admin/contact-categories"), "/")
	if (code == "" && r.Method != http.MethodGet && r.Method != http.MethodPost) || (code != "" && r.Method != http.MethodPatch) {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	cmpEnsureCategoriesLocked(s)
	actor := cmpActorLocked(s, r)
	if r.Method == http.MethodGet {
		items := []map[string]any{}
		seen := map[string]bool{}
		for _, row := range cmpInitialCategories {
			items = append(items, cmpDefinitionProjection(s.categories[row[0]], r))
			seen[row[0]] = true
		}
		extra := []string{}
		for key := range s.categories {
			if !seen[key] {
				extra = append(extra, key)
			}
		}
		sort.Strings(extra)
		for _, key := range extra {
			items = append(items, cmpDefinitionProjection(s.categories[key], r))
		}
		jsonResponse(w, 200, map[string]any{"items": items})
		return
	}
	allowed := map[string]bool{"labels": true, "active": true}
	if code == "" {
		allowed["code"] = true
	}
	in, ok := cmpDefinitionInput(r, allowed)
	if !ok {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid category", false)
		return
	}
	if value, exists := in["labels"]; exists && !cmpLocalizedLabels(value) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "labels require EN ES VI", false)
		return
	}
	if value, exists := in["active"]; exists {
		if _, ok := value.(bool); !ok {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid active flag", false)
			return
		}
	}
	if code == "" {
		code, _ = in["code"].(string)
		if code == "" || !cmpLocalizedLabels(in["labels"]) {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "category code and labels required", false)
			return
		}
		if _, exists := s.categories[code]; exists {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "duplicate category code", false)
			return
		}
		if _, exists := in["active"]; !exists {
			in["active"] = true
		}
		in["updated_at"] = time.Now().UTC().Format(time.RFC3339Nano)
		s.categories[code] = in
		s.recordLocked(actor, code, "contact_category.created", map[string]string{"entity_type": "contact_category"})
		jsonResponse(w, 201, cmpDefinitionProjection(in, r))
		return
	}
	old, exists := s.categories[code]
	if !exists {
		apiErrorCMP(w, 404, "NOT_FOUND", "category not found", false)
		return
	}
	updated := map[string]any{}
	for key, value := range old {
		updated[key] = value
	}
	for key, value := range in {
		updated[key] = value
	}
	updated["updated_at"] = time.Now().UTC().Format(time.RFC3339Nano)
	s.categories[code] = updated
	s.recordLocked(actor, code, "contact_category.updated", map[string]string{"entity_type": "contact_category"})
	jsonResponse(w, 200, cmpDefinitionProjection(updated, r))
}
