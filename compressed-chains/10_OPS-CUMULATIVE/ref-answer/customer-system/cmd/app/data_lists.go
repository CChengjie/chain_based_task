package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

type dataListSpec struct {
	Fields                 map[string]string
	Sortable               map[string]bool
	DefaultSort, ID, Scope string
}
type dataListFilter struct {
	Field string `json:"field"`
	Op    string `json:"op"`
	Value any    `json:"value"`
}
type dataListSnapshot struct {
	Rows    []map[string]any
	Binding string
	Expires time.Time
}

var dataListSnapshots = struct {
	sync.Mutex
	Rows map[string]dataListSnapshot
}{Rows: map[string]dataListSnapshot{}}

func dataListRows(value any) []map[string]any {
	raw, _ := json.Marshal(value)
	rows := []map[string]any{}
	_ = json.Unmarshal(raw, &rows)
	return rows
}

func dataListError(w http.ResponseWriter, status int, errorCode, field, code string, failing int) {
	payload := map[string]any{"error": errorCode, "retryable": false, "errors": []map[string]string{{"field": field, "code": code}}}
	if failing >= 0 {
		payload["failing_filter"] = failing
	}
	jsonResponse(w, status, payload)
}

// DATA 6.7-6.28 and integration-boundary 7.1-7.14: one exact parser for declared lists.
func dataListValues(raw string) ([]string, error) {
	values := []string{}
	var value strings.Builder
	escaped := false
	for _, ch := range raw {
		if escaped {
			if ch != ',' && ch != '\\' {
				return nil, fmt.Errorf("invalid escape")
			}
			value.WriteRune(ch)
			escaped = false
			continue
		}
		if ch == '\\' {
			escaped = true
			continue
		}
		if ch == ',' {
			values = append(values, value.String())
			value.Reset()
		} else {
			value.WriteRune(ch)
		}
	}
	if escaped {
		return nil, fmt.Errorf("invalid escape")
	}
	return append(values, value.String()), nil
}
func dataListValue(raw, kind string) (any, error) {
	switch kind {
	case "boolean":
		if raw != "true" && raw != "false" {
			return nil, fmt.Errorf("invalid boolean")
		}
		return raw == "true", nil
	case "instant":
		if _, err := time.Parse(time.RFC3339, raw); err != nil {
			return nil, err
		}
		return raw, nil
	case "number":
		return strconv.ParseFloat(raw, 64)
	default:
		return raw, nil
	}
}
func dataListCompare(a, b any, kind string) int {
	if a == nil && b != nil {
		return -1
	}
	if a != nil && b == nil {
		return 1
	}
	if a == nil {
		return 0
	}
	switch kind {
	case "instant":
		av, _ := time.Parse(time.RFC3339, fmt.Sprint(a))
		bv, _ := time.Parse(time.RFC3339, fmt.Sprint(b))
		if av.Before(bv) {
			return -1
		}
		if av.After(bv) {
			return 1
		}
		return 0
	case "number":
		av, _ := strconv.ParseFloat(fmt.Sprint(a), 64)
		bv, _ := strconv.ParseFloat(fmt.Sprint(b), 64)
		if av < bv {
			return -1
		}
		if av > bv {
			return 1
		}
		return 0
	default:
		return strings.Compare(fmt.Sprint(a), fmt.Sprint(b))
	}
}
func dataListMatch(row map[string]any, filter dataListFilter, kind string) bool {
	actual, exists := row[filter.Field]
	if filter.Op == "present" {
		return (exists && actual != nil) == filter.Value.(bool)
	}
	if filter.Op == "in" {
		for _, value := range filter.Value.([]any) {
			if dataListCompare(actual, value, kind) == 0 {
				return true
			}
		}
		return false
	}
	cmp := dataListCompare(actual, filter.Value, kind)
	switch filter.Op {
	case "eq":
		return cmp == 0
	case "ne":
		return cmp != 0
	case "lt":
		return actual != nil && cmp < 0
	case "le":
		return actual != nil && cmp <= 0
	case "gt":
		return actual != nil && cmp > 0
	case "ge":
		return actual != nil && cmp >= 0
	}
	return false
}
func dataListResponse(w http.ResponseWriter, r *http.Request, rows []map[string]any, spec dataListSpec) {
	q := r.URL.Query()
	size := 50
	if values, ok := q["page_size"]; ok {
		raw := values[0]
		if raw == "" || strings.IndexFunc(raw, func(ch rune) bool { return ch < '0' || ch > '9' }) >= 0 {
			code := "INVALID_FORMAT"
			if len(raw) > 1 && raw[0] == '-' {
				if _, err := strconv.Atoi(raw); err == nil {
					code = "OUT_OF_RANGE"
				}
			}
			dataListError(w, 422, "VALIDATION_ERROR", "?page_size", code, -1)
			return
		}
		n, err := strconv.Atoi(raw)
		if err != nil || n < 1 || n > 100 {
			dataListError(w, 422, "VALIDATION_ERROR", "?page_size", "OUT_OF_RANGE", -1)
			return
		}
		size = n
	}
	filters := []dataListFilter{}
	for i, raw := range q["filter"] {
		parts := strings.SplitN(raw, ":", 3)
		if len(parts) != 3 {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		kind, ok := spec.Fields[parts[0]]
		op := parts[1]
		if !ok || (op != "eq" && op != "ne" && op != "in" && op != "present" && op != "lt" && op != "le" && op != "gt" && op != "ge") || ((op == "lt" || op == "le" || op == "gt" || op == "ge") && kind != "instant" && kind != "number") {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		values, err := dataListValues(parts[2])
		if err != nil || (op != "in" && len(values) != 1) {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		var value any
		if op == "present" {
			value, err = dataListValue(parts[2], "boolean")
		} else if op == "in" {
			typed := []any{}
			for _, item := range values {
				var v any
				v, err = dataListValue(item, kind)
				if err != nil {
					break
				}
				typed = append(typed, v)
			}
			value = typed
		} else {
			value, err = dataListValue(values[0], kind)
		}
		if err != nil {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		filters = append(filters, dataListFilter{parts[0], op, value})
	}
	ordering := spec.DefaultSort
	if values, ok := q["sort"]; ok {
		ordering = values[0]
	}
	fields := strings.Split(ordering, ",")
	if len(fields) > 3 {
		dataListError(w, 422, "INVALID_FILTER", "?sort", "TOO_MANY_ITEMS", -1)
		return
	}
	for _, field := range fields {
		if !spec.Sortable[strings.TrimPrefix(field, "-")] {
			dataListError(w, 422, "INVALID_FILTER", "?sort", "INVALID_VALUE", -1)
			return
		}
	}
	selected := []map[string]any{}
	for _, row := range rows {
		matches := true
		for _, filter := range filters {
			if !dataListMatch(row, filter, spec.Fields[filter.Field]) {
				matches = false
				break
			}
		}
		if matches {
			selected = append(selected, row)
		}
	}
	sort.SliceStable(selected, func(i, j int) bool {
		for _, field := range fields {
			key := strings.TrimPrefix(field, "-")
			cmp := dataListCompare(selected[i][key], selected[j][key], spec.Fields[key])
			if cmp != 0 {
				if strings.HasPrefix(field, "-") {
					return cmp > 0
				}
				return cmp < 0
			}
		}
		return fmt.Sprint(selected[i][spec.ID]) < fmt.Sprint(selected[j][spec.ID])
	})
	query := r.URL.Query()
	query.Del("page_token")
	binding := r.URL.Path + "?" + query.Encode() + "|" + sessionToken(r) + "|" + spec.Scope
	offset := 0
	key := ""
	token := q.Get("page_token")
	if _, supplied := q["page_token"]; supplied {
		parts := strings.Split(token, ".")
		invalid := func() { dataListError(w, 400, "INVALID_PAGE_TOKEN", "?page_token", "INVALID_VALUE", -1) }
		if len(parts) != 2 {
			invalid()
			return
		}
		n, err := strconv.Atoi(parts[1])
		if err != nil || n < 1 || strconv.Itoa(n) != parts[1] {
			invalid()
			return
		}
		dataListSnapshots.Lock()
		snapshot, ok := dataListSnapshots.Rows[parts[0]]
		dataListSnapshots.Unlock()
		if !ok || snapshot.Binding != binding || time.Now().After(snapshot.Expires) || n >= len(snapshot.Rows) {
			invalid()
			return
		}
		selected = snapshot.Rows
		key = parts[0]
		offset = n
	}
	total := len(selected)
	end := offset + size
	if end > total {
		end = total
	}
	var next any
	if end < total {
		if key == "" {
			var random [24]byte
			if _, err := rand.Read(random[:]); err != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "pagination unavailable", true)
				return
			}
			key = hex.EncodeToString(random[:])
			dataListSnapshots.Lock()
			for existing, snapshot := range dataListSnapshots.Rows {
				if time.Now().After(snapshot.Expires) {
					delete(dataListSnapshots.Rows, existing)
				}
			}
			if len(dataListSnapshots.Rows) >= 1024 {
				dataListSnapshots.Unlock()
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "pagination capacity reached", true)
				return
			}
			dataListSnapshots.Rows[key] = dataListSnapshot{selected, binding, time.Now().Add(10 * time.Minute)}
			dataListSnapshots.Unlock()
		}
		next = key + "." + strconv.Itoa(end)
	}
	jsonResponse(w, 200, map[string]any{"items": selected[offset:end], "next_page_token": next, "total_count": total, "applied_filters": filters, "sort": ordering})
}

func init() { registrations = append(registrations, registerDATAAuditList) }
func registerDATAAuditList(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/audit-events", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		account := s.users[actor]
		admin := account.ActorType == "platform_administrator" || s.permitted(actor, "platform_administrator")
		allowed := admin || s.permitted(actor, "system.audit.read") || s.permitted(actor, "service_agent") || s.permitted(actor, "supervisor") || s.permitted(actor, "department_manager")
		if !allowed {
			s.mu.Unlock()
			apiError(w, 403, "FORBIDDEN", "insufficient authority", false)
			return
		}
		scope, _ := json.Marshal(map[string]any{"administrator": admin, "department": account.Department, "department_codes": account.DepartmentCodes, "district_codes": account.DistrictCodes, "roles": s.roles[actor]})
		rows := requiredExportRowsLocked(s, "audit-events", time.Time{})
		scoped := []map[string]any{}
		for i, row := range rows {
			event := s.audit[i]
			if !dataAuditVisibleLocked(s, actor, event) {
				continue
			}
			scoped = append(scoped, row)
		}
		s.mu.Unlock()
		translatedRequest, translatedOK := dataAuditLegacyFilters(w, r)
		if !translatedOK {
			return
		}
		dataListResponse(w, translatedRequest, scoped, dataListSpec{Fields: map[string]string{"entity_type": "string", "entity_id": "string", "event_type": "string", "actor_type": "string", "actor_id": "string", "source_channel": "string", "occurred_at": "instant"}, Sortable: map[string]bool{"occurred_at": true, "entity_type": true, "event_type": true}, DefaultSort: "-occurred_at", ID: "event_id", Scope: string(scope)})
	})
}

// SYS 15.12 keeps its established named audit filters alongside the later
// DATA typed filter syntax. Both go through the same parser and snapshot binding.
func dataAuditLegacyFilters(w http.ResponseWriter, r *http.Request) (*http.Request, bool) {
	query := r.URL.Query()
	aliases := []struct{ key, field, op string }{{"entity_type", "entity_type", "eq"}, {"event_type", "event_type", "eq"}, {"actor_id", "actor_id", "eq"}, {"source_channel", "source_channel", "eq"}, {"from", "occurred_at", "ge"}, {"to", "occurred_at", "le"}, {"occurred_at_from", "occurred_at", "ge"}, {"occurred_at_to", "occurred_at", "le"}}
	for _, alias := range aliases {
		values, present := query[alias.key]
		if !present {
			continue
		}
		if len(values) != 1 || values[0] == "" {
			dataListError(w, 422, "INVALID_FILTER", "?"+alias.key, "INVALID_VALUE", -1)
			return r, false
		}
		value := strings.NewReplacer("\\", "\\\\", ",", "\\,").Replace(values[0])
		query.Add("filter", alias.field+":"+alias.op+":"+value)
	}
	copy := r.Clone(r.Context())
	copy.URL.RawQuery = query.Encode()
	return copy, true
}
