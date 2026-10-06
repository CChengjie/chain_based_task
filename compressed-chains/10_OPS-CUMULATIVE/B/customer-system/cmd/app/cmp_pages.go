package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"sort"
	"strings"
	"time"
)

func cmpPageTitle(page map[string]any, r *http.Request) any {
	language := strings.ToUpper(r.URL.Query().Get("language"))
	if language != "EN" && language != "ES" && language != "VI" {
		if cookie, err := r.Cookie("city311_language"); err == nil {
			language = strings.ToUpper(cookie.Value)
		}
	}
	if language != "EN" && language != "ES" && language != "VI" {
		language = "EN"
	}
	labels := map[string]string{}
	raw, _ := json.Marshal(page["labels"])
	json.Unmarshal(raw, &labels)
	if labels[language] != "" {
		return labels[language]
	}
	if labels["EN"] != "" {
		return labels["EN"]
	}
	return page["title"]
}
func cmpPageProjection(page map[string]any, r *http.Request) map[string]any {
	out := map[string]any{}
	for k, v := range page {
		out[k] = v
	}
	out["title"] = cmpPageTitle(page, r)
	return out
}
func cmpCanOpenPageLocked(s *state, actor string, page map[string]any) bool {
	admin := s.roles[actor]["platform_administrator"] || s.users[actor].ActorType == "platform_administrator" || actor == "platform-admin"
	if page["visible"] == false && !admin {
		return false
	}
	moduleAllowed := func(id string) bool {
		m, exists := s.modules[id]
		return exists && cmpPermissionAllowedLocked(s, actor, m, "read", nil)
	}
	if id, ok := page["module_id"].(string); ok && id != "" && !moduleAllowed(id) {
		return false
	}
	raw, _ := json.Marshal(page["blocks"])
	var blocks []map[string]any
	json.Unmarshal(raw, &blocks)
	for _, block := range blocks {
		if id, ok := block["module_id"].(string); ok && id != "" && !moduleAllowed(id) {
			return false
		}
		if block["kind"] == "CHART" {
			config, _ := block["config"].(map[string]any)
			chartID, _ := config["chart_id"].(string)
			chart := s.charts[chartID]
			if chart == nil {
				return false
			}
			if id, ok := chart["module_id"].(string); ok && id != "" && !moduleAllowed(id) {
				return false
			}
		}
	}
	return true
}
func cmpValidatePageLocked(s *state, ns string, page map[string]any, id string) bool {
	handle, _ := page["handle"].(string)
	title, _ := page["title"].(string)
	if !regexp.MustCompile(`^[a-z][a-z0-9_-]{0,63}$`).MatchString(handle) || strings.TrimSpace(title) == "" {
		return false
	}
	if _, ok := page["visible"].(bool); !ok {
		return false
	}

	if value := page["module_id"]; value != nil {
		if _, ok := value.(string); !ok {
			return false
		}
	}
	if value := page["navigation_parent_id"]; value != nil {
		if _, ok := value.(string); !ok {
			return false
		}
	}
	if value := page["labels"]; value != nil {
		raw, _ := json.Marshal(value)
		var labels map[string]string
		if json.Unmarshal(raw, &labels) != nil || labels == nil {
			return false
		}
		for language := range labels {
			if language != "EN" && language != "ES" && language != "VI" {
				return false
			}
		}
	}
	if module, ok := page["module_id"].(string); ok && module != "" {
		m, exists := s.modules[module]
		if !exists || m.NamespaceID != ns {
			return false
		}
	}
	raw, _ := json.Marshal(page["blocks"])
	var blocks []map[string]any
	if json.Unmarshal(raw, &blocks) != nil || blocks == nil {
		return false
	}
	for _, block := range blocks {
		for key := range block {
			if key != "kind" && key != "title" && key != "config" && key != "module_id" {
				return false
			}
		}
		if _, ok := block["title"].(string); !ok {
			return false
		}
		config, ok := block["config"].(map[string]any)
		if !ok {
			return false
		}
		switch block["kind"] {
		case "RECORD_LIST", "RECORD_DETAIL":
			module, _ := block["module_id"].(string)
			m, exists := s.modules[module]
			if !exists || m.NamespaceID != ns {
				return false
			}
		case "CHART":
			chartID, _ := config["chart_id"].(string)
			chart, exists := s.charts[chartID]
			if !exists || chart["namespace_id"] != ns {
				return false
			}
		case "CONTENT", "FILE":
		default:
			return false
		}
	}
	if position := page["navigation_position"]; position != nil {
		number, ok := strconvPagePosition(position)
		if !ok || number < 0 || number != float64(int(number)) {
			return false
		}
	}
	if parent, ok := page["navigation_parent_id"].(string); ok && parent != "" {
		seen := map[string]bool{id: true}
		for parent != "" {
			if seen[parent] {
				return false
			}
			seen[parent] = true
			item, exists := s.pages[parent]
			if !exists || item["namespace_id"] != ns {
				return false
			}
			parent, _ = item["navigation_parent_id"].(string)
		}
	}
	for other, existing := range s.pages {
		if other != id && existing["namespace_id"] == ns && existing["handle"] == handle {
			return false
		}
	}
	return true
}
func handleCMPPages(s *state, w http.ResponseWriter, r *http.Request, ns string, rest []string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	if len(rest) == 0 && r.Method == http.MethodGet {
		items := []map[string]any{}
		for _, page := range s.pages {
			if page["namespace_id"] == ns {
				items = append(items, cmpPageProjection(page, r))
			}
		}
		sort.Slice(items, func(i, j int) bool { return fmt.Sprint(items[i]["page_id"]) < fmt.Sprint(items[j]["page_id"]) })
		jsonResponse(w, 200, map[string]any{"items": items})
		return
	}
	if len(rest) > 1 {
		apiErrorCMP(w, 404, "NOT_FOUND", "page not found", false)
		return
	}
	id := ""
	var page map[string]any
	if len(rest) == 1 {
		id = rest[0]
		page = s.pages[id]
		if page == nil || page["namespace_id"] != ns {
			apiErrorCMP(w, 404, "NOT_FOUND", "page not found", false)
			return
		}
	}
	if len(rest) == 1 && r.Method == http.MethodGet {
		if !cmpCanOpenPageLocked(s, actor, page) {
			apiErrorCMP(w, 403, "FORBIDDEN", "page read authority required", false)
			return
		}
		jsonResponse(w, 200, cmpPageProjection(page, r))
		return
	}
	if len(rest) == 1 && (r.Method == http.MethodPatch || r.Method == http.MethodDelete) {
		if !cmpIfMatch(w, r, cmpDefinitionVersion(page)) {
			return
		}
	}
	if len(rest) == 1 && r.Method == http.MethodDelete {
		delete(s.pages, id)
		s.recordLocked(actor, id, "page.deleted", map[string]string{"entity_type": "page"})
		jsonResponse(w, 200, map[string]string{"status": "deleted"})
		return
	}
	if (len(rest) == 0 && r.Method != http.MethodPost) || (len(rest) == 1 && r.Method != http.MethodPatch) {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var body map[string]any
	decoder := json.NewDecoder(r.Body)
	if decoder.Decode(&body) != nil || body == nil {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid page definition", false)
		return
	}
	for key := range body {
		if key != "handle" && key != "title" && key != "labels" && key != "module_id" && key != "visible" && key != "blocks" && key != "navigation_position" && key != "navigation_parent_id" {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "unknown page member", false)
			return
		}
		if len(rest) == 1 && key == "handle" {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "page handle is immutable", false)
			return
		}
	}
	next := map[string]any{"visible": true, "labels": map[string]string{}, "module_id": nil, "blocks": []any{}, "navigation_position": nil, "navigation_parent_id": nil}
	if page != nil {
		for k, v := range page {
			next[k] = v
		}
	}
	for k, v := range body {
		next[k] = v
	}
	if !cmpValidatePageLocked(s, ns, next, id) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid page definition", false)
		return
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	status := 200
	if page == nil {
		random := make([]byte, 16)
		if _, err := rand.Read(random); err != nil {
			apiErrorCMP(w, 503, "TEMPORARILY_UNAVAILABLE", "page identifier unavailable", true)
			return
		}
		id = hex.EncodeToString(random)
		next["created_at"] = now
		next["version"] = 1
		status = 201
	} else {
		next["version"] = cmpDefinitionVersion(page) + 1
	}
	next["page_id"], next["namespace_id"], next["updated_at"] = id, ns, now
	s.pages[id] = next
	s.recordLocked(actor, id, "page.changed", map[string]string{"entity_type": "page"})
	jsonResponse(w, status, cmpPageProjection(next, r))
}
func handleCMPNavigation(s *state, w http.ResponseWriter, r *http.Request, ns string) {
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	children := map[string][]map[string]any{}
	for id, page := range s.pages {
		if page["namespace_id"] != ns || page["visible"] != true || page["navigation_position"] == nil || !cmpCanOpenPageLocked(s, actor, page) {
			continue
		}
		parent, _ := page["navigation_parent_id"].(string)
		children[parent] = append(children[parent], map[string]any{"page_id": id, "handle": page["handle"], "title": cmpPageTitle(page, r), "position": page["navigation_position"], "children": []any{}})
	}
	var tree func(string, map[string]bool) []map[string]any
	tree = func(parent string, seen map[string]bool) []map[string]any {
		out := []map[string]any{}
		for _, item := range children[parent] {
			id := item["page_id"].(string)
			if seen[id] {
				continue
			}
			seen[id] = true
			item["children"] = tree(id, seen)
			out = append(out, item)
		}
		sort.Slice(out, func(i, j int) bool {
			a, _ := strconvPagePosition(out[i]["position"])
			b, _ := strconvPagePosition(out[j]["position"])
			if a == b {
				return out[i]["page_id"].(string) < out[j]["page_id"].(string)
			}
			return a < b
		})
		return out
	}
	jsonResponse(w, 200, map[string]any{"namespace_id": ns, "items": tree("", map[string]bool{})})
}
func strconvPagePosition(value any) (float64, bool) {
	switch n := value.(type) {
	case float64:
		return n, true
	case int:
		return float64(n), true
	}
	return 0, false
}
