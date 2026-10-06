package main

import (
	"crypto/rand"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"time"
)

//go:embed cmp_catalogue_labels.json
var cmpCatalogueLabels []byte

// The persistent catalogue marker intentionally outlives all seeded resources:
// administrator edits and deletion must never be reset by a restart.
func (s *state) provisionCMPCatalogue() bool {
	const marker = "cmp.catalogue.provisioned.2026.3"
	if s.values[marker] != "" {
		return false
	}
	// A predecessor deployment may already contain the City namespace; associate
	// the missing catalogue there without overwriting any resource of that handle.
	nsID := ""
	for id, n := range s.namespaces {
		if n.Slug == "city311" {
			nsID = id
			break
		}
	}
	ids := make([]string, 7)
	for i := range ids {
		b := make([]byte, 16)
		if _, err := rand.Read(b); err != nil {
			return false
		}
		ids[i] = hex.EncodeToString(b)
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	if nsID == "" {
		nsID = ids[0]
		s.namespaces[nsID] = cmpNamespace{ID: nsID, Slug: "city311", Name: "City311", Enabled: true, Version: 1, ApplicationIDs: []string{"app_staff"}, CreatedAt: now, UpdatedAt: now}
	}
	var labels struct {
		Modules map[string]struct {
			Name   map[string]string            `json:"name"`
			Fields map[string]map[string]string `json:"fields"`
		} `json:"modules"`
		Pages  map[string]map[string]string `json:"pages"`
		Charts map[string]map[string]string `json:"charts"`
	}
	if json.Unmarshal(cmpCatalogueLabels, &labels) != nil {
		return false
	}
	moduleID := func(handle, id string) string {
		for existing, m := range s.modules {
			if m.NamespaceID == nsID && m.Handle == handle {
				return existing
			}
		}
		return id
	}
	contactID, areaID := moduleID("department_contact", ids[1]), moduleID("service_area", ids[2])
	field := func(module, handle, typ string, required, unique, multi bool) map[string]any {
		return map[string]any{"handle": handle, "label": labels.Modules[module].Fields[handle]["EN"], "labels": labels.Modules[module].Fields[handle], "type": typ, "required": required, "unique": unique, "multi": multi, "active": true}
	}
	text := func(module, handle string, required bool, max int) map[string]any {
		f := field(module, handle, "TEXT", required, false, false)
		f["min_length"], f["max_length"] = float64(1), float64(max)
		return f
	}
	selectField := func(module, handle string, required, unique bool, options []string) map[string]any {
		f := field(module, handle, "SELECT", required, unique, false)
		v := []any{}
		for _, code := range options {
			v = append(v, map[string]any{"value": code, "active": true})
		}
		f["options"] = v
		return f
	}
	permissions := func(create, read, update, remove bool) map[string]any {
		return map[string]any{"create": create, "read": read, "update": update, "delete": remove}
	}
	afterHours := field("department_contact", "after_hours", "BOOLEAN", false, false, false)
	afterHours["default"] = false
	contactFields := []map[string]any{selectField("department_contact", "department_code", true, false, []string{"PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES"}), text("department_contact", "contact_name", true, 120), field("department_contact", "contact_email", "EMAIL", true, true, false), text("department_contact", "contact_phone", false, 32), text("department_contact", "role_title", false, 120), afterHours, text("department_contact", "notes", false, 2000)}
	manager := permissions(true, true, true, false)
	manager["condition"] = map[string]any{"kind": "department", "field": "department_code"}
	contactRules := map[string]map[string]any{"platform_administrator": permissions(true, true, true, true), "department_manager": manager, "supervisor": permissions(false, true, false, false), "service_agent": permissions(false, true, false, false)}
	population := field("service_area", "population", "INTEGER", false, false, false)
	population["min"] = float64(0)
	depot := field("service_area", "depot_contact", "RECORD", false, false, false)
	depot["ref_module_id"] = contactID
	extract := field("service_area", "map_extract", "FILE", false, false, true)
	extract["max_items"] = float64(5)
	areaFields := []map[string]any{selectField("service_area", "district_code", true, true, []string{"NORTH", "CENTRAL", "SOUTH"}), text("service_area", "display_name", true, 120), population, selectField("service_area", "collection_day", false, false, []string{"MON", "TUE", "WED", "THU", "FRI"}), depot, text("service_area", "boundary_notes", false, 2000), extract}
	areaRules := map[string]map[string]any{"platform_administrator": permissions(true, true, true, true)}
	for _, role := range []string{"service_agent", "supervisor", "department_manager", "workflow_designer"} {
		areaRules[role] = permissions(false, true, false, false)
	}
	for _, m := range []cmpModule{{ID: contactID, NamespaceID: nsID, Handle: "department_contact", Name: labels.Modules["department_contact"].Name["EN"], Labels: labels.Modules["department_contact"].Name, Fields: contactFields, Permissions: contactRules, Version: 1, CreatedAt: now, UpdatedAt: now}, {ID: areaID, NamespaceID: nsID, Handle: "service_area", Name: labels.Modules["service_area"].Name["EN"], Labels: labels.Modules["service_area"].Name, Fields: areaFields, Permissions: areaRules, Version: 1, CreatedAt: now, UpdatedAt: now}} {
		if _, exists := s.modules[m.ID]; !exists {
			s.modules[m.ID] = m
		}
	}
	for i, def := range []struct {
		handle, module, kind string
		position             any
	}{{"department_contacts", contactID, "RECORD_LIST", 1}, {"service_areas", areaID, "RECORD_LIST", 2}, {"service_area_detail", areaID, "RECORD_DETAIL", nil}} {
		exists := false
		for _, v := range s.pages {
			if v["namespace_id"] == nsID && v["handle"] == def.handle {
				exists = true
			}
		}
		if exists {
			continue
		}
		id := ids[i+3]
		title := labels.Pages[def.handle]["EN"]
		s.pages[id] = map[string]any{"page_id": id, "namespace_id": nsID, "handle": def.handle, "title": title, "labels": labels.Pages[def.handle], "module_id": def.module, "visible": true, "blocks": []any{map[string]any{"kind": def.kind, "title": title, "module_id": def.module, "config": map[string]any{}}}, "navigation_position": def.position, "navigation_parent_id": nil, "version": 1, "created_at": now, "updated_at": now}
	}
	chartExists := false
	for _, v := range s.charts {
		if v["namespace_id"] == nsID && v["handle"] == "contacts_by_department" {
			chartExists = true
		}
	}
	if !chartExists {
		id := ids[6]
		s.charts[id] = map[string]any{"chart_id": id, "namespace_id": nsID, "handle": "contacts_by_department", "name": labels.Charts["contacts_by_department"]["EN"], "labels": labels.Charts["contacts_by_department"], "module_id": contactID, "version": 1, "report_definition": map[string]any{"dimension": "department_code", "metric": "count", "aggregation": "COUNT"}, "created_at": now, "updated_at": now}
	}
	s.values[marker] = now
	return true
}
