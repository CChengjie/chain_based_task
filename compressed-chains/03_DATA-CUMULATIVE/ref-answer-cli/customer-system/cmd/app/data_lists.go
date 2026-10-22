package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strconv"
	"strings"
	"time"
)

func dataValidation(w http.ResponseWriter, field, code string) {
	jsonResponse(w, 422, object{"error": "VALIDATION_ERROR", "errors": []object{{"field": field, "code": code}}})
}
func pageSize(w http.ResponseWriter, r *http.Request, def int) (int, bool) {
	vs, exists := r.URL.Query()["page_size"]
	if !exists {
		return def, true
	}
	v := ""
	if len(vs) == 1 {
		v = vs[0]
	}
	if !decimalInteger.MatchString(v) {
		dataValidation(w, "?page_size", "INVALID_FORMAT")
		return 0, false
	}
	n, e := strconv.Atoi(v)
	if e != nil || n < 1 || n > 100 {
		dataValidation(w, "?page_size", "OUT_OF_RANGE")
		return 0, false
	}
	return n, true
}

type listSpec struct {
	Fields   map[string]string
	Sortable []string
	Default  string
	ID       string
	Events   bool
}

func fields(s string) map[string]string {
	m := map[string]string{}
	for _, v := range strings.Fields(s) {
		p := strings.Split(v, ":")
		m[p[0]] = "TEXT"
		if len(p) > 1 {
			m[p[0]] = p[1]
		}
	}
	return m
}

var auditList = listSpec{fields("entity_type entity_id event_type actor_type actor_id occurred_at:DATETIME"), []string{"occurred_at", "entity_type", "event_type"}, "-occurred_at", "event_id", false}
var clientList = listSpec{fields("client_id active:BOOLEAN"), []string{"client_id", "registered_at"}, "client_id", "client_id", false}
var importList = listSpec{fields("model status created_at:DATETIME"), []string{"created_at", "status"}, "-created_at", "operation_id", false}
var sinkList = listSpec{fields("message_id outcome received_at:DATETIME"), []string{"received_at"}, "-received_at", "receipt_id", false}
var eventList = listSpec{fields("resource_type resource_id change_kind occurred_at:DATETIME"), nil, "", "event_id", true}

func splitValues(v string) ([]string, bool) {
	parts := []string{}
	var b strings.Builder
	escaped := false
	for _, c := range v {
		if escaped {
			if c != ',' && c != '\\' {
				return nil, false
			}
			b.WriteRune(c)
			escaped = false
		} else if c == '\\' {
			escaped = true
		} else if c == ',' {
			parts = append(parts, b.String())
			b.Reset()
		} else {
			b.WriteRune(c)
		}
	}
	if escaped {
		return nil, false
	}
	return append(parts, b.String()), true
}
func parseValue(t, v string) (any, bool) {
	switch t {
	case "BOOLEAN":
		if v != "true" && v != "false" {
			return nil, false
		}
		return v == "true", true
	case "DATETIME":
		a, e := time.Parse(time.RFC3339Nano, v)
		if e != nil {
			return nil, false
		}
		return a.UTC().Format(time.RFC3339Nano), true
	case "INTEGER", "DECIMAL":
		n, e := strconv.ParseFloat(v, 64)
		return n, e == nil
	default:
		return v, true
	}
}
func filtersFor(w http.ResponseWriter, r *http.Request, spec listSpec) ([]object, bool) {
	out := []object{}
	for i, raw := range r.URL.Query()["filter"] {
		fail := func() ([]object, bool) {
			jsonResponse(w, 422, object{"error": "INVALID_FILTER", "failing_filter": i})
			return nil, false
		}
		p := strings.SplitN(raw, ":", 3)
		if len(p) != 3 {
			return fail()
		}
		typ, ok := spec.Fields[p[0]]
		if !ok {
			return fail()
		}
		op := p[1]
		if !strings.Contains("|eq|ne|lt|le|gt|ge|in|present|", "|"+op+"|") {
			return fail()
		}
		if (op == "lt" || op == "le" || op == "gt" || op == "ge") && typ != "DATETIME" && typ != "INTEGER" && typ != "DECIMAL" {
			return fail()
		}
		var value any
		if op == "present" {
			if p[2] != "true" && p[2] != "false" {
				return fail()
			}
			value = p[2] == "true"
		} else {
			parts, ok := splitValues(p[2])
			if !ok || op != "in" && len(parts) != 1 {
				return fail()
			}
			values := []any{}
			for _, part := range parts {
				v, ok := parseValue(typ, part)
				if !ok {
					return fail()
				}
				values = append(values, v)
			}
			if op == "in" {
				value = values
			} else {
				value = values[0]
			}
		}
		out = append(out, object{"field": p[0], "op": op, "value": value})
	}
	return out, true
}
func compare(a, b any, typ string) int {
	if typ == "DATETIME" {
		x, _ := time.Parse(time.RFC3339Nano, fmt.Sprint(a))
		y, _ := time.Parse(time.RFC3339Nano, fmt.Sprint(b))
		if x.Before(y) {
			return -1
		}
		if x.After(y) {
			return 1
		}
		return 0
	}
	if typ == "INTEGER" || typ == "DECIMAL" {
		x, _ := strconv.ParseFloat(fmt.Sprint(a), 64)
		y, _ := strconv.ParseFloat(fmt.Sprint(b), 64)
		if x < y {
			return -1
		}
		if x > y {
			return 1
		}
		return 0
	}
	return strings.Compare(fmt.Sprint(a), fmt.Sprint(b))
}
func matches(item object, filters []object, spec listSpec) bool {
	for _, f := range filters {
		key := f["field"].(string)
		op := f["op"].(string)
		v := item[key]
		wanted := f["value"]
		c := compare(v, wanted, spec.Fields[key])
		ok := false
		switch op {
		case "eq":
			ok = c == 0
		case "ne":
			ok = c != 0
		case "lt":
			ok = c < 0
		case "le":
			ok = c <= 0
		case "gt":
			ok = c > 0
		case "ge":
			ok = c >= 0
		case "present":
			ok = (v != nil && v != "") == wanted
		case "in":
			for _, x := range wanted.([]any) {
				if compare(v, x, spec.Fields[key]) == 0 {
					ok = true
				}
			}
		}
		if !ok {
			return false
		}
	}
	return true
}
func (s *state) serveList(w http.ResponseWriter, r *http.Request, items []object, spec listSpec, actor string) {
	size, ok := pageSize(w, r, 50)
	if !ok {
		return
	}
	filters, ok := filtersFor(w, r, spec)
	if !ok {
		return
	}
	sorts := []string{}
	raw, present := r.URL.Query()["sort"]
	sortValue := spec.Default
	if present {
		sortValue = strings.Join(raw, ",")
	}
	if sortValue != "" {
		sorts = strings.Split(sortValue, ",")
	}
	invalid := len(sorts) > 3 || present && len(spec.Sortable) == 0 || present && sortValue == ""
	seen := map[string]bool{}
	for _, key := range sorts {
		k := strings.TrimPrefix(key, "-")
		if !intersect([]string{k}, spec.Sortable) || seen[k] {
			invalid = true
		}
		seen[k] = true
	}
	if invalid {
		code := "INVALID_VALUE"
		if len(sorts) > 3 {
			code = "TOO_MANY_ITEMS"
		}
		jsonResponse(w, 422, object{"error": "INVALID_FILTER", "errors": []object{{"field": "?sort", "code": code}}})
		return
	}
	binding := digest([]any{r.URL.Path, actor, filters, sorts})
	token := r.URL.Query().Get("page_token")
	cursor := dataCursor{Binding: binding}
	if token != "" {
		var found bool
		cursor, found = s.data.Cursors[token]
		if !found || cursor.Binding != binding {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
			return
		}
	}
	filtered := []object{}
	start := 0
	if spec.Events {
		start = cursor.EventOffset
		if start > len(items) {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
			return
		}
	}
	for _, item := range items[start:] {
		if matches(item, filters, spec) {
			filtered = append(filtered, item)
		}
	}
	if !spec.Events {
		sort.SliceStable(filtered, func(i, j int) bool {
			for _, key := range sorts {
				k := strings.TrimPrefix(key, "-")
				typ := spec.Fields[k]
				if strings.HasSuffix(k, "_at") {
					typ = "DATETIME"
				}
				c := compare(filtered[i][k], filtered[j][k], typ)
				if c != 0 {
					if strings.HasPrefix(key, "-") {
						return c > 0
					}
					return c < 0
				}
			}
			return fmt.Sprint(filtered[i][spec.ID]) < fmt.Sprint(filtered[j][spec.ID])
		})
		if token != "" {
			allowed := map[string]bool{}
			for _, item := range filtered {
				allowed[fmt.Sprint(item[spec.ID])] = true
			}
			filtered = []object{}
			for _, item := range cursor.Items {
				if allowed[fmt.Sprint(item[spec.ID])] {
					filtered = append(filtered, item)
				}
			}
		} else {
			b, _ := json.Marshal(filtered)
			_ = json.Unmarshal(b, &cursor.Items)
		}
	}
	total := len(filtered)
	offset := cursor.Offset
	if spec.Events {
		offset = 0
	}
	end := offset + size
	if end > total {
		end = total
	}
	if offset > end {
		apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
		return
	}
	var next any
	if spec.Events {
		scanned := start
		count := 0
		for scanned < len(items) {
			item := items[scanned]
			scanned++
			if matches(item, filters, spec) {
				count++
				if count == size {
					break
				}
			}
		}
		cursor.EventOffset = scanned
		next = opaqueID()
		s.data.Cursors[next.(string)] = cursor
	} else if end < total {
		cursor.Offset = end
		next = opaqueID()
		s.data.Cursors[next.(string)] = cursor
	}
	jsonResponse(w, 200, object{"items": filtered[offset:end], "next_page_token": next, "total_count": total, "applied_filters": filters, "sort": sorts})
}
