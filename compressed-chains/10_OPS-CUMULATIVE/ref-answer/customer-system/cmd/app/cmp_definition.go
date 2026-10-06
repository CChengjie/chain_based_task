package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"reflect"
	"sort"
	"strings"
	"time"
)

type cmpDefinition struct {
	Format  string           `json:"format"`
	Modules []map[string]any `json:"modules"`
	Pages   []map[string]any `json:"pages"`
	Charts  []map[string]any `json:"charts"`
}

func cmpDefinitionCopy(value any) map[string]any {
	raw, _ := json.Marshal(value)
	out := map[string]any{}
	json.Unmarshal(raw, &out)
	return out
}
func cmpDefinitionFields(fields []map[string]any, modules map[string]cmpModule) []map[string]any {
	out := []map[string]any{}
	for _, field := range fields {
		v := cmpDefinitionCopy(field)
		if id, ok := v["ref_module_id"].(string); ok {
			v["ref_module_handle"] = modules[id].Handle
			delete(v, "ref_module_id")
		}
		out = append(out, v)
	}
	return out
}
func cmpDefinitionExportLocked(s *state, ns string) cmpDefinition {
	d := cmpDefinition{Format: "city311-compose-namespace/1", Modules: []map[string]any{}, Pages: []map[string]any{}, Charts: []map[string]any{}}
	for _, m := range s.modules {
		if m.NamespaceID != ns {
			continue
		}
		v := map[string]any{"handle": m.Handle, "name": m.Name, "fields": cmpDefinitionFields(m.Fields, s.modules), "permissions": m.Permissions}
		if len(m.Labels) > 0 {
			v["labels"] = m.Labels
		}
		d.Modules = append(d.Modules, v)
	}
	for _, page := range s.pages {
		if page["namespace_id"] != ns {
			continue
		}
		v := map[string]any{}
		for _, key := range []string{"handle", "title", "visible", "blocks", "navigation_position"} {
			v[key] = page[key]
		}
		if labels := page["labels"]; labels != nil {
			raw, _ := json.Marshal(labels)
			if string(raw) != "{}" {
				v["labels"] = labels
			}
		}
		if id, ok := page["module_id"].(string); ok && id != "" {
			v["module_handle"] = s.modules[id].Handle
		}
		if id, ok := page["navigation_parent_id"].(string); ok && id != "" {
			v["navigation_parent_handle"] = s.pages[id]["handle"]
		}
		blocks := []map[string]any{}
		raw, _ := json.Marshal(page["blocks"])
		json.Unmarshal(raw, &blocks)
		for _, block := range blocks {
			if id, ok := block["module_id"].(string); ok && id != "" {
				block["module_handle"] = s.modules[id].Handle
				delete(block, "module_id")
			}
			if config, ok := block["config"].(map[string]any); ok {
				if id, ok := config["chart_id"].(string); ok {
					config["chart_handle"] = s.charts[id]["handle"]
					delete(config, "chart_id")
				}
			}
		}
		v["blocks"] = blocks
		d.Pages = append(d.Pages, v)
	}
	for _, chart := range s.charts {
		if chart["namespace_id"] != ns {
			continue
		}
		v := map[string]any{"handle": chart["handle"], "name": chart["name"], "module_handle": s.modules[fmt.Sprint(chart["module_id"])].Handle}
		def, _ := chart["report_definition"].(map[string]any)
		for _, key := range []string{"dimension", "metric", "aggregation"} {
			v[key] = def[key]
		}
		if labels := chart["labels"]; labels != nil {
			raw, _ := json.Marshal(labels)
			if string(raw) != "{}" {
				v["labels"] = labels
			}
		}
		d.Charts = append(d.Charts, v)
	}
	for _, rows := range [][]map[string]any{d.Modules, d.Pages, d.Charts} {
		sort.Slice(rows, func(i, j int) bool { return fmt.Sprint(rows[i]["handle"]) < fmt.Sprint(rows[j]["handle"]) })
	}
	return d
}
func cmpDefinitionAllowed(v map[string]any, keys ...string) bool {
	allowed := map[string]bool{}
	for _, key := range keys {
		allowed[key] = true
	}
	for key := range v {
		if !allowed[key] {
			return false
		}
	}
	return true
}
func cmpDefinitionID() string {
	raw := make([]byte, 16)
	if _, err := rand.Read(raw); err != nil {
		return ""
	}
	return hex.EncodeToString(raw)
}
func cmpDefinitionStage(s *state, ns string, d cmpDefinition) (*state, string) {
	candidate := &state{modules: map[string]cmpModule{}, pages: map[string]map[string]any{}, charts: map[string]map[string]any{}, namespaces: s.namespaces}
	for id, m := range s.modules {
		if m.NamespaceID != ns {
			candidate.modules[id] = m
		}
	}
	for id, p := range s.pages {
		if p["namespace_id"] != ns {
			candidate.pages[id] = p
		}
	}
	for id, c := range s.charts {
		if c["namespace_id"] != ns {
			candidate.charts[id] = c
		}
	}
	handles := map[string]map[string]string{"modules": {}, "pages": {}, "charts": {}}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	for kind, rows := range map[string][]map[string]any{"modules": d.Modules, "pages": d.Pages, "charts": d.Charts} {
		for i, row := range rows {
			h, ok := row["handle"].(string)
			if !ok || !validSlug(h) || handles[kind][h] != "" {
				return nil, fmt.Sprintf("/%s/%d/handle", kind, i)
			}
			id := cmpDefinitionID()
			if id == "" {
				return nil, "/"
			}
			handles[kind][h] = id
		}
	}
	for i, row := range d.Modules {
		pointer := fmt.Sprintf("/modules/%d", i)
		if !cmpDefinitionAllowed(row, "handle", "name", "fields", "permissions", "labels") {
			return nil, pointer
		}
		h, _ := row["handle"].(string)
		name, _ := row["name"].(string)
		if strings.TrimSpace(name) == "" {
			return nil, pointer + "/name"
		}
		var fields []map[string]any
		raw, _ := json.Marshal(row["fields"])
		if json.Unmarshal(raw, &fields) != nil || fields == nil || !cmpUniqueFieldHandles(fields) {
			return nil, pointer + "/fields"
		}
		types := map[string]bool{"TEXT": true, "INTEGER": true, "DECIMAL": true, "BOOLEAN": true, "DATE": true, "DATETIME": true, "EMAIL": true, "URL": true, "SELECT": true, "USER": true, "RECORD": true, "FILE": true}
		for j, f := range fields {
			p := fmt.Sprintf("%s/fields/%d", pointer, j)
			if !cmpDefinitionAllowed(f, "handle", "label", "type", "required", "unique", "multi", "active", "labels", "options", "ref_module_handle", "min_length", "max_length", "min", "max", "default", "max_items", "custom_field_key") {
				return nil, p
			}
			typ, _ := f["type"].(string)
			if !types[typ] {
				return nil, p + "/type"
			}
			if _, ok := f["label"].(string); !ok {
				return nil, p + "/label"
			}
			for _, key := range []string{"required", "unique", "multi", "active"} {
				if _, ok := f[key].(bool); !ok {
					return nil, p + "/" + key
				}
			}
			if typ == "SELECT" {
				options, ok := f["options"].([]any)
				if !ok || options == nil {
					return nil, p + "/options"
				}
				seen := map[string]bool{}
				for _, raw := range options {
					option, ok := raw.(map[string]any)
					if !ok || !cmpDefinitionAllowed(option, "value", "active") {
						return nil, p + "/options"
					}
					value, ok := option["value"].(string)
					if !ok || value == "" || seen[value] {
						return nil, p + "/options"
					}
					seen[value] = true
					if state, exists := option["active"]; exists {
						if _, ok := state.(bool); !ok {
							return nil, p + "/options"
						}
					}
				}
			}
			if typ == "RECORD" {
				ref, _ := f["ref_module_handle"].(string)
				if handles["modules"][ref] == "" {
					return nil, p + "/ref_module_handle"
				}
				f["ref_module_id"] = handles["modules"][ref]
				delete(f, "ref_module_handle")
			}
		}
		var permissions map[string]map[string]any
		raw, _ = json.Marshal(row["permissions"])
		if json.Unmarshal(raw, &permissions) != nil || permissions == nil || !cmpPermissionsValid(permissions, fields, false) {
			return nil, pointer + "/permissions"
		}
		var labels map[string]string
		raw, _ = json.Marshal(row["labels"])
		if row["labels"] != nil && json.Unmarshal(raw, &labels) != nil {
			return nil, pointer + "/labels"
		}
		id := handles["modules"][h]
		candidate.modules[id] = cmpModule{ID: id, NamespaceID: ns, Handle: h, Name: name, Fields: fields, Permissions: permissions, Labels: labels, Version: 1, CreatedAt: now, UpdatedAt: now}
	}
	for i, row := range d.Charts {
		pointer := fmt.Sprintf("/charts/%d", i)
		if !cmpDefinitionAllowed(row, "handle", "name", "module_handle", "dimension", "metric", "aggregation", "labels") {
			return nil, pointer
		}
		h, _ := row["handle"].(string)
		module, _ := row["module_handle"].(string)
		id := handles["charts"][h]
		chart := map[string]any{"chart_id": id, "namespace_id": ns, "handle": h, "name": row["name"], "labels": row["labels"], "module_id": handles["modules"][module], "version": 1, "created_at": now, "updated_at": now, "report_definition": map[string]any{"dimension": row["dimension"], "metric": row["metric"], "aggregation": row["aggregation"]}}
		candidate.charts[id] = chart
	}
	for id, chart := range candidate.charts {
		if chart["namespace_id"] == ns && !cmpValidateChartLocked(candidate, ns, chart, id) {
			return nil, "/charts"
		}
	}
	for i, row := range d.Pages {
		pointer := fmt.Sprintf("/pages/%d", i)
		if !cmpDefinitionAllowed(row, "handle", "title", "visible", "blocks", "navigation_position", "labels", "module_handle", "navigation_parent_handle") {
			return nil, pointer
		}
		h, _ := row["handle"].(string)
		id := handles["pages"][h]
		p := cmpDefinitionCopy(row)
		delete(p, "module_handle")
		delete(p, "navigation_parent_handle")
		p["page_id"] = id
		p["namespace_id"] = ns
		p["version"] = 1
		p["created_at"] = now
		p["updated_at"] = now
		p["module_id"] = nil
		p["navigation_parent_id"] = nil
		if handle, ok := row["module_handle"].(string); ok {
			if handles["modules"][handle] == "" {
				return nil, pointer + "/module_handle"
			}
			p["module_id"] = handles["modules"][handle]
		}
		if handle, ok := row["navigation_parent_handle"].(string); ok {
			if handles["pages"][handle] == "" {
				return nil, pointer + "/navigation_parent_handle"
			}
			p["navigation_parent_id"] = handles["pages"][handle]
		}
		var blocks []map[string]any
		raw, _ := json.Marshal(p["blocks"])
		if json.Unmarshal(raw, &blocks) != nil || blocks == nil {
			return nil, pointer + "/blocks"
		}
		for j, block := range blocks {
			if !cmpDefinitionAllowed(block, "kind", "title", "config", "module_handle") {
				return nil, fmt.Sprintf("%s/blocks/%d", pointer, j)
			}
			if handle, ok := block["module_handle"].(string); ok {
				if handles["modules"][handle] == "" {
					return nil, pointer + "/blocks"
				}
				block["module_id"] = handles["modules"][handle]
				delete(block, "module_handle")
			}
			if config, ok := block["config"].(map[string]any); ok {
				if handle, ok := config["chart_handle"].(string); ok {
					if handles["charts"][handle] == "" {
						return nil, pointer + "/blocks"
					}
					config["chart_id"] = handles["charts"][handle]
					delete(config, "chart_handle")
				}
			}
		}
		p["blocks"] = blocks
		candidate.pages[id] = p
	}
	for id, page := range candidate.pages {
		if page["namespace_id"] == ns && !cmpValidatePageLocked(candidate, ns, page, id) {
			return nil, "/pages"
		}
	}
	return candidate, ""
}
func handleCMPDefinition(s *state, w http.ResponseWriter, r *http.Request, ns string) {
	if r.Method != http.MethodGet && r.Method != http.MethodPost {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, exists := s.namespaces[ns]; !exists {
		apiErrorCMP(w, 404, "NOT_FOUND", "namespace not found", false)
		return
	}
	if r.Method == http.MethodGet {
		jsonResponse(w, 200, cmpDefinitionExportLocked(s, ns))
		return
	}
	var d cmpDefinition
	decoder := json.NewDecoder(r.Body)
	decoder.DisallowUnknownFields()
	pointer := ""
	if decoder.Decode(&d) != nil || decoder.Decode(new(any)) != io.EOF || d.Format != "city311-compose-namespace/1" || d.Modules == nil || d.Pages == nil || d.Charts == nil {
		pointer = "/"
	}
	var candidate *state
	if pointer == "" {
		candidate, pointer = cmpDefinitionStage(s, ns, d)
	}
	if pointer != "" {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid namespace definition", "retryable": false, "errors": []map[string]string{{"field": pointer, "code": "INVALID_VALUE"}}})
		return
	}
	old := cmpDefinitionExportLocked(s, ns)
	if len(old.Modules)+len(old.Pages)+len(old.Charts) > 0 {
		a := cmpDefinitionCopy(old)
		b := cmpDefinitionCopy(cmpDefinitionExportLocked(candidate, ns))
		if reflect.DeepEqual(a, b) {
			jsonResponse(w, 200, map[string]string{"status": "unchanged"})
			return
		}
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "non-equivalent namespace definition", "retryable": false, "errors": []map[string]string{{"field": "/", "code": "INVALID_VALUE"}}})
		return
	}
	beforeCommit, _ := json.Marshal(s.persisted())
	s.modules, s.pages, s.charts = candidate.modules, candidate.pages, candidate.charts
	for id, m := range s.modules {
		if m.NamespaceID == ns && s.records[id] == nil {
			s.records[id] = map[string]cmpRecord{}
		}
	}
	s.recordLocked(cmpActorLocked(s, r), ns, "namespace.imported", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "namespace"}))
	if s.dbErr != nil {
		var prior persistedState
		if json.Unmarshal(beforeCommit, &prior) == nil {
			s.restore(prior)
		}
		apiErrorCMP(w, 503, "TEMPORARILY_UNAVAILABLE", "namespace definition could not be committed", true)
		return
	}
	jsonResponse(w, 200, map[string]string{"status": "imported"})
}
