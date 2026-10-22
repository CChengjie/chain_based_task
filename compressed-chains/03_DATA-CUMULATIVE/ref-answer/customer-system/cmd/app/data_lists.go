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

type dataFilter struct {
	Field string `json:"field"`
	Op    string `json:"op"`
	Value any    `json:"value"`
}
type dataListSpec struct {
	Fields   map[string]string
	Sortable map[string]bool
	Default  []string
	ID       string
	Events   bool
}

var dataLists = map[string]dataListSpec{
	"audit":    {map[string]string{"entity_type": "TEXT", "entity_id": "TEXT", "event_type": "TEXT", "actor_type": "TEXT", "actor_id": "TEXT", "occurred_at": "DATETIME"}, map[string]bool{"occurred_at": true, "entity_type": true, "event_type": true}, []string{"-occurred_at"}, "event_id", false},
	"clients":  {map[string]string{"client_id": "TEXT", "active": "BOOLEAN"}, map[string]bool{"client_id": true, "registered_at": true}, []string{"client_id"}, "id", false},
	"imports":  {map[string]string{"model": "TEXT", "status": "TEXT", "created_at": "DATETIME"}, map[string]bool{"created_at": true, "status": true}, []string{"-created_at"}, "operation_id", false},
	"receipts": {map[string]string{"message_id": "TEXT", "outcome": "TEXT", "received_at": "DATETIME"}, map[string]bool{"received_at": true}, []string{"-received_at"}, "receipt_id", false},
	"events":   {map[string]string{"resource_type": "TEXT", "resource_id": "TEXT", "change_kind": "TEXT", "occurred_at": "DATETIME"}, map[string]bool{}, []string{}, "event_id", true},
}

func dataFilterValue(raw, kind string) (any, bool) {
	switch kind {
	case "BOOLEAN":
		if raw == "true" {
			return true, true
		}
		if raw == "false" {
			return false, true
		}
		return nil, false
	case "INTEGER":
		n, e := strconv.ParseInt(raw, 10, 64)
		return n, e == nil
	case "DECIMAL":
		n, e := strconv.ParseFloat(raw, 64)
		return n, e == nil
	case "DATETIME":
		_, e := time.Parse(time.RFC3339Nano, raw)
		return raw, e == nil
	case "DATE":
		_, e := time.Parse("2006-01-02", raw)
		return raw, e == nil
	default:
		return raw, true
	}
}
func dataInValues(raw string) ([]string, bool) {
	out := []string{}
	var b strings.Builder
	escaped := false
	for _, c := range raw {
		if escaped {
			if c != ',' && c != '\\' {
				return nil, false
			}
			b.WriteRune(c)
			escaped = false
			continue
		}
		if c == '\\' {
			escaped = true
			continue
		}
		if c == ',' {
			out = append(out, b.String())
			b.Reset()
			continue
		}
		b.WriteRune(c)
	}
	if escaped {
		return nil, false
	}
	return append(out, b.String()), true
}
func parseDATAFilters(raw []string, spec dataListSpec) ([]dataFilter, int) {
	out := []dataFilter{}
	for i, v := range raw {
		parts := strings.SplitN(v, ":", 3)
		if len(parts) != 3 {
			return nil, i
		}
		kind, ok := spec.Fields[parts[0]]
		if !ok {
			return nil, i
		}
		filter := dataFilter{Field: parts[0], Op: parts[1]}
		switch filter.Op {
		case "eq", "ne", "lt", "le", "gt", "ge":
			if filter.Op != "eq" && filter.Op != "ne" && kind != "INTEGER" && kind != "DECIMAL" && kind != "DATE" && kind != "DATETIME" {
				return nil, i
			}
			var values []string
			values, ok = dataInValues(parts[2])
			if ok && len(values) == 1 {
				filter.Value, ok = dataFilterValue(values[0], kind)
			} else {
				ok = false
			}
		case "present":
			filter.Value, ok = dataFilterValue(parts[2], "BOOLEAN")
		case "in":
			var values []string
			values, ok = dataInValues(parts[2])
			items := []any{}
			if ok {
				for _, v := range values {
					value, valid := dataFilterValue(v, kind)
					if !valid {
						ok = false
						break
					}
					items = append(items, value)
				}
			}
			filter.Value = items
		default:
			return nil, i
		}
		if !ok {
			return nil, i
		}
		out = append(out, filter)
	}
	return out, -1
}
func dataCompare(a, b any, kind string) int {
	if a == nil {
		if b == nil {
			return 0
		}
		return -1
	}
	if b == nil {
		return 1
	}
	if kind == "DATETIME" || kind == "DATE" {
		layout := time.RFC3339Nano
		if kind == "DATE" {
			layout = "2006-01-02"
		}
		x, _ := time.Parse(layout, fmt.Sprint(a))
		y, _ := time.Parse(layout, fmt.Sprint(b))
		if x.Before(y) {
			return -1
		}
		if x.After(y) {
			return 1
		}
		return 0
	}
	if kind == "INTEGER" || kind == "DECIMAL" {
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
func dataMatches(row map[string]any, filters []dataFilter, spec dataListSpec) bool {
	for _, f := range filters {
		v, present := row[f.Field]
		present = present && v != nil
		cmp := dataCompare(v, f.Value, spec.Fields[f.Field])
		ok := false
		switch f.Op {
		case "present":
			ok = present == f.Value.(bool)
		case "eq":
			ok = present && cmp == 0
		case "ne":
			ok = !present || cmp != 0
		case "lt":
			ok = present && cmp < 0
		case "le":
			ok = present && cmp <= 0
		case "gt":
			ok = present && cmp > 0
		case "ge":
			ok = present && cmp >= 0
		case "in":
			for _, candidate := range f.Value.([]any) {
				if present && dataCompare(v, candidate, spec.Fields[f.Field]) == 0 {
					ok = true
					break
				}
			}
		}
		if !ok {
			return false
		}
	}
	return true
}

// Called under the request transaction and state lock. Cursor state is durable;
// list cursors pin an immutable result, while event cursors retain the log offset.
func serveDATAListLocked(w http.ResponseWriter, r *http.Request, s *state, name, actor string, rows []map[string]any) {
	s.ensureDATAStateLocked()
	spec := dataLists[name]
	q := r.URL.Query()
	size := 50
	if values, ok := q["page_size"]; ok {
		if len(values) != 1 || values[0] == "" {
			dataIssue(w, "?page_size", "INVALID_FORMAT")
			return
		}
		v := values[0]
		for _, c := range strings.TrimPrefix(v, "-") {
			if c < '0' || c > '9' {
				dataIssue(w, "?page_size", "INVALID_FORMAT")
				return
			}
		}
		n, e := strconv.Atoi(v)
		if e != nil || n < 1 || n > 100 {
			dataIssue(w, "?page_size", "OUT_OF_RANGE")
			return
		}
		size = n
	}
	filters, bad := parseDATAFilters(q["filter"], spec)
	if bad >= 0 {
		jsonResponse(w, 422, map[string]any{"error": "INVALID_FILTER", "message": "invalid list filter", "retryable": false, "failing_filter": bad})
		return
	}
	order := append([]string{}, spec.Default...)
	if values, ok := q["sort"]; ok {
		if len(values) != 1 {
			invalidDATASort(w, "INVALID_VALUE")
			return
		}
		order = strings.Split(values[0], ",")
		if len(order) > 3 {
			invalidDATASort(w, "TOO_MANY_ITEMS")
			return
		}
		seen := map[string]bool{}
		for _, v := range order {
			field := strings.TrimPrefix(v, "-")
			if !spec.Sortable[field] || seen[field] || v == "" {
				invalidDATASort(w, "INVALID_VALUE")
				return
			}
			seen[field] = true
		}
	}
	q.Del("page_token")
	binding := dataCursorBinding(name, actor, q.Encode())
	token := r.URL.Query().Get("page_token")
	offset := 0
	var cursor dataCursor
	if token != "" {
		var ok bool
		cursor, ok = s.dataCursorLocked(token)
		if !ok || cursor.Binding != binding {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
			return
		}
		offset = cursor.Offset
	}
	selected := []map[string]any{}
	if spec.Events {
		if offset > len(rows) {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
			return
		}
		index := offset
		for index < len(rows) && len(selected) < size {
			if dataMatches(rows[index], filters, spec) {
				selected = append(selected, rows[index])
			}
			index++
		}
		total := 0
		for _, row := range rows {
			if dataMatches(row, filters, spec) {
				total++
			}
		}
		next, _ := newSessionToken()
		s.data.Cursors[next] = dataCursor{Binding: binding, Offset: index}
		jsonResponse(w, 200, map[string]any{"items": selected, "next_page_token": next, "total_count": total, "applied_filters": filters, "sort": order})
		return
	}
	if token != "" {
		selected = cursor.Rows
	} else {
		for _, row := range rows {
			if dataMatches(row, filters, spec) {
				selected = append(selected, row)
			}
		}
		sort.Slice(selected, func(i, j int) bool {
			for _, v := range order {
				field := strings.TrimPrefix(v, "-")
				kind := spec.Fields[field]
				if strings.HasSuffix(field, "_at") {
					kind = "DATETIME"
				}
				cmp := dataCompare(selected[i][field], selected[j][field], kind)
				if cmp != 0 {
					if strings.HasPrefix(v, "-") {
						return cmp > 0
					}
					return cmp < 0
				}
			}
			return fmt.Sprint(selected[i][spec.ID]) < fmt.Sprint(selected[j][spec.ID])
		})
		// Detach caller maps so later mutations cannot change a cursor's rows.
		b, _ := json.Marshal(selected)
		_ = json.Unmarshal(b, &selected)
	}
	if offset > len(selected) {
		apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid page token", false)
		return
	}
	end := min(offset+size, len(selected))
	var next any
	if end < len(selected) {
		v, _ := newSessionToken()
		s.storeDATACursorLocked(v, dataCursor{Binding: binding, Rows: selected, SnapshotID: cursor.SnapshotID, Offset: end})
		next = v
	}
	jsonResponse(w, 200, map[string]any{"items": selected[offset:end], "next_page_token": next, "total_count": len(selected), "applied_filters": filters, "sort": order})
}
func invalidDATASort(w http.ResponseWriter, code string) {
	jsonResponse(w, 422, map[string]any{"error": "INVALID_FILTER", "message": "invalid sort", "retryable": false, "errors": []importIssue{{"?sort", code}}})
}
func registerDATAEvents(s *state, mux routeRegistrar) {
	mux.HandleFunc("/api/gateway/events", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := dataAdminLocked(w, r, s)
		if !ok {
			return
		}
		rows := []map[string]any{}
		for _, event := range s.data.Events {
			rows = append(rows, dataObject(event))
		}
		serveDATAListLocked(w, r, s, "events", actor, rows)
	})
}
func init() { registrations = append(registrations, registerDATAEvents) }
