package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math"
	"net/http"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"
)

func cmpValidateChartLocked(s *state, ns string, chart map[string]any, id string) bool {
	handle, _ := chart["handle"].(string)
	name, _ := chart["name"].(string)
	module, _ := chart["module_id"].(string)
	m, exists := s.modules[module]
	if !regexp.MustCompile(`^[a-z][a-z0-9_-]{0,63}$`).MatchString(handle) || strings.TrimSpace(name) == "" || !exists || m.NamespaceID != ns {
		return false
	}
	def, ok := chart["report_definition"].(map[string]any)
	if !ok || len(def) != 3 {
		return false
	}
	dimension, ok := def["dimension"].(string)
	if !ok {
		return false
	}
	metric, ok := def["metric"].(string)
	if !ok {
		return false
	}
	dimensionValid, metricValid := dimension == "created_at", metric == "count"
	for _, field := range m.Fields {
		if field["active"] == false {
			continue
		}
		if field["handle"] == dimension {
			dimensionValid = true
		}
		if field["handle"] == metric && (field["type"] == "INTEGER" || field["type"] == "DECIMAL") {
			metricValid = true
		}
	}
	if !dimensionValid || !metricValid {
		return false
	}
	switch def["aggregation"] {
	case "COUNT", "SUM", "AVG", "MIN", "MAX":
	default:
		return false
	}
	for other, v := range s.charts {
		if other != id && v["namespace_id"] == ns && v["handle"] == handle {
			return false
		}
	}
	return true
}
func cmpChartProjection(chart map[string]any, r *http.Request) map[string]any {
	out := map[string]any{}
	for k, v := range chart {
		out[k] = v
	}
	out["name"] = cmpPageTitle(map[string]any{"title": chart["name"], "labels": chart["labels"]}, r)
	return out
}
func handleCMPCharts(s *state, w http.ResponseWriter, r *http.Request, ns string, rest []string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	if len(rest) == 0 && r.Method == http.MethodGet {
		items := []map[string]any{}
		for _, chart := range s.charts {
			if chart["namespace_id"] == ns {
				items = append(items, cmpChartProjection(chart, r))
			}
		}
		sort.Slice(items, func(i, j int) bool { return fmt.Sprint(items[i]["chart_id"]) < fmt.Sprint(items[j]["chart_id"]) })
		jsonResponse(w, 200, map[string]any{"items": items})
		return
	}
	if len(rest) > 2 {
		apiErrorCMP(w, 404, "NOT_FOUND", "chart not found", false)
		return
	}
	id := ""
	var chart map[string]any
	if len(rest) > 0 {
		id = rest[0]
		chart = s.charts[id]
		if chart == nil || chart["namespace_id"] != ns {
			apiErrorCMP(w, 404, "NOT_FOUND", "chart not found", false)
			return
		}
	}
	if len(rest) == 2 {
		if rest[1] != "report" || r.Method != http.MethodGet {
			apiErrorCMP(w, 404, "NOT_FOUND", "chart report not found", false)
			return
		}
		cmpChartReportLocked(s, w, r, ns, chart, actor)
		return
	}
	if len(rest) == 1 && r.Method == http.MethodGet {
		jsonResponse(w, 200, cmpChartProjection(chart, r))
		return
	}
	if len(rest) == 1 && (r.Method == http.MethodPatch || r.Method == http.MethodDelete) {
		if !cmpIfMatch(w, r, cmpDefinitionVersion(chart)) {
			return
		}
	}
	if len(rest) == 1 && r.Method == http.MethodDelete {
		delete(s.charts, id)
		s.recordLocked(actor, id, "chart.deleted", map[string]string{"entity_type": "chart"})
		jsonResponse(w, 200, map[string]string{"status": "deleted"})
		return
	}
	if (len(rest) == 0 && r.Method != http.MethodPost) || (len(rest) == 1 && r.Method != http.MethodPatch) {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var body map[string]any
	if json.NewDecoder(r.Body).Decode(&body) != nil || body == nil {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid chart definition", false)
		return
	}
	for key := range body {
		if key != "handle" && key != "name" && key != "labels" && key != "module_id" && key != "report_definition" {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "unknown chart member", false)
			return
		}
		if len(rest) == 1 && key == "handle" {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "chart handle is immutable", false)
			return
		}
	}
	next := map[string]any{"labels": map[string]string{}}
	for k, v := range chart {
		next[k] = v
	}
	for k, v := range body {
		next[k] = v
	}
	if !cmpValidateChartLocked(s, ns, next, id) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid chart definition", false)
		return
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	status := 200
	if chart == nil {
		b := make([]byte, 16)
		if _, err := rand.Read(b); err != nil {
			apiErrorCMP(w, 503, "TEMPORARILY_UNAVAILABLE", "chart identifier unavailable", true)
			return
		}
		id = hex.EncodeToString(b)
		next["version"], next["created_at"] = 1, now
		status = 201
	} else {
		next["version"] = cmpDefinitionVersion(chart) + 1
	}
	next["chart_id"], next["namespace_id"], next["updated_at"] = id, ns, now
	s.charts[id] = next
	s.recordLocked(actor, id, "chart.changed", map[string]string{"entity_type": "chart"})
	jsonResponse(w, status, cmpChartProjection(next, r))
}
func cmpChartReportLocked(s *state, w http.ResponseWriter, r *http.Request, ns string, chart map[string]any, actor string) {
	id, _ := chart["chart_id"].(string)
	if !cmpValidateChartLocked(s, ns, chart, id) {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "chart fields unavailable", false)
		return
	}
	module := chart["module_id"].(string)
	m := s.modules[module]
	definition := chart["report_definition"].(map[string]any)
	dimension, metric, aggregation := definition["dimension"].(string), definition["metric"].(string), definition["aggregation"].(string)
	allowed := false
	rules := m.Permissions
	if rules == nil {
		rules = cmpDefaultPermissions()
	}
	for role, rule := range rules {
		hasRole := s.roles[actor][role] || (role == "platform_administrator" && s.users[actor].ActorType == "platform_administrator")
		_, conditional := rule["condition"]
		if hasRole && rule["read"] == true && !conditional {
			allowed = true
		}
	}
	type group struct {
		dimension      any
		count, numeric int
		sum, min, max  float64
	}
	groups := map[string]*group{}
	for _, record := range s.records[module] {
		if !cmpPermissionAllowedLocked(s, actor, m, "read", &record) {
			continue
		}
		allowed = true
		value := record.Values[dimension]
		if dimension == "created_at" {
			value = record.CreatedAt
		}
		key, _ := json.Marshal(value)
		g := groups[string(key)]
		if g == nil {
			g = &group{dimension: value, min: math.Inf(1), max: math.Inf(-1)}
			groups[string(key)] = g
		}
		g.count++
		number := 1.
		valid := metric == "count"
		if !valid {
			var err error
			number, err = strconv.ParseFloat(fmt.Sprint(record.Values[metric]), 64)
			valid = err == nil && !math.IsNaN(number) && !math.IsInf(number, 0)
		}
		if valid {
			g.numeric++
			g.sum += number
			g.min = math.Min(g.min, number)
			g.max = math.Max(g.max, number)
		}
	}
	if !allowed {
		apiErrorCMP(w, 403, "FORBIDDEN", "chart read authority required", false)
		return
	}
	rows := []map[string]any{}
	for _, g := range groups {
		var value any
		switch aggregation {
		case "COUNT":
			value = g.count
		case "SUM":
			value = g.sum
		case "AVG":
			if g.numeric > 0 {
				value = g.sum / float64(g.numeric)
			}
		case "MIN":
			if g.numeric > 0 {
				value = g.min
			}
		case "MAX":
			if g.numeric > 0 {
				value = g.max
			}
		}
		rows = append(rows, map[string]any{"dimension": g.dimension, "value": value, "record_count": g.count})
	}
	sort.Slice(rows, func(i, j int) bool {
		return cmpChartDimensionText(rows[i]["dimension"]) < cmpChartDimensionText(rows[j]["dimension"])
	})
	jsonResponse(w, 200, map[string]any{"chart_id": id, "module_id": module, "dimension": dimension, "metric": metric, "aggregation": aggregation, "rows": rows})
}

func cmpChartDimensionText(value any) string {
	if value == nil {
		return "null"
	}
	return fmt.Sprint(value)
}
