package main

import (
	"bytes"
	"encoding/json"
	"math"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"time"
)

type cmpListBuffer struct {
	header http.Header
	status int
	bytes.Buffer
}

func (b *cmpListBuffer) Header() http.Header    { return b.header }
func (b *cmpListBuffer) WriteHeader(status int) { b.status = status }
func (b *cmpListBuffer) Write(value []byte) (int, error) {
	if b.status == 0 {
		b.status = 200
	}
	return b.Buffer.Write(value)
}

// Adapt module field values to the shared typed filter and bound snapshot
// implementation. Only public record representations leave this boundary.
func cmpRecordListResponse(s *state, w http.ResponseWriter, r *http.Request, m cmpModule, records []cmpRecord) {
	types := map[string]string{}
	sortable := map[string]bool{"_cmp_id": true}
	fields := map[string]string{"_cmp_id": "string"}
	for _, f := range m.Fields {
		if f["active"] == false {
			continue
		}
		h, _ := f["handle"].(string)
		typ, _ := f["type"].(string)
		types[h] = typ
		kind := "string"
		switch typ {
		case "BOOLEAN":
			kind = "boolean"
		case "INTEGER", "DECIMAL":
			kind = "number"
		case "DATE", "DATETIME":
			kind = "instant"
		}
		fields["cmp_value_"+h] = kind
		if typ != "FILE" {
			sortable["cmp_value_"+h] = true
		}
	}
	q := r.URL.Query()
	originalSort := q.Get("sort")
	translated := url.Values{}
	for k, v := range q {
		translated[k] = append([]string{}, v...)
	}
	translated.Del("filter")
	for i, raw := range q["filter"] {
		p := strings.SplitN(raw, ":", 3)
		if len(p) != 3 {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		typ, exists := types[p[0]]
		if !exists || (typ == "FILE" && p[1] != "present") {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return
		}
		if typ == "DATE" && p[1] != "present" {
			values, err := dataListValues(p[2])
			if err != nil {
				dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
				return
			}
			for j, v := range values {
				if _, err = time.Parse("2006-01-02", v); err != nil {
					dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
					return
				}
				values[j] = v + "T00:00:00Z"
			}
			p[2] = strings.Join(values, ",")
		}
		if (typ == "INTEGER" || typ == "DECIMAL") && p[1] != "present" {
			values, err := dataListValues(p[2])
			if err != nil {
				dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
				return
			}
			for _, v := range values {
				n, err := strconv.ParseFloat(v, 64)
				if err != nil || math.IsNaN(n) || math.IsInf(n, 0) {
					dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
					return
				}
			}
		}
		p[0] = "cmp_value_" + p[0]
		translated.Add("filter", strings.Join(p, ":"))
	}
	if _, exists := q["sort"]; exists {
		order := strings.Split(originalSort, ",")
		for i, key := range order {
			h := strings.TrimPrefix(key, "-")
			if _, found := types[h]; !found || types[h] == "FILE" {
				cmpRecordListQueryError(w, "?sort", "INVALID_FILTER", "INVALID_VALUE")
				return
			}
			prefix := ""
			if strings.HasPrefix(key, "-") {
				prefix = "-"
			}
			order[i] = prefix + "cmp_value_" + h
		}
		translated.Set("sort", strings.Join(order, ","))
	}
	rows := []map[string]any{}
	for _, rec := range records {
		row := map[string]any{"_cmp_id": rec.ID, "_cmp_record": rec}
		for h, typ := range types {
			value := rec.Values[h]
			if typ == "DATE" {
				if text, ok := value.(string); ok {
					value = text + "T00:00:00Z"
				}
			}
			if typ == "FILE" {
				raw, _ := json.Marshal(value)
				var attachments []any
				json.Unmarshal(raw, &attachments)
				if len(attachments) == 0 {
					value = nil
				}
			}
			row["cmp_value_"+h] = value
		}
		rows = append(rows, row)
	}
	s.mu.Lock()
	actor := cmpActorLocked(s, r)
	scope, _ := json.Marshal(map[string]any{"account": s.users[actor].ID, "roles": s.roles[actor], "departments": s.users[actor].DepartmentCodes, "districts": s.users[actor].DistrictCodes, "permissions": s.modules[m.ID].Permissions, "module_version": s.modules[m.ID].Version})
	s.mu.Unlock()
	request := r.Clone(r.Context())
	request.URL = new(url.URL)
	*request.URL = *r.URL
	request.URL.RawQuery = translated.Encode()

	// A stable snapshot must not outlive a record-level permission restriction.
	if token := q.Get("page_token"); token != "" {
		key := strings.SplitN(token, ".", 2)[0]
		dataListSnapshots.Lock()
		snapshot, exists := dataListSnapshots.Rows[key]
		dataListSnapshots.Unlock()
		if exists {
			visible := map[string]bool{}
			for _, record := range records {
				visible[record.ID] = true
			}
			for _, row := range snapshot.Rows {
				if id, ok := row["_cmp_id"].(string); ok && !visible[id] {
					dataListError(w, 400, "INVALID_PAGE_TOKEN", "?page_token", "INVALID_VALUE", -1)
					return
				}
			}
		}
	}
	buffer := &cmpListBuffer{header: http.Header{}}
	dataListResponse(buffer, request, dataListRows(rows), dataListSpec{Fields: fields, Sortable: sortable, DefaultSort: "_cmp_id", ID: "_cmp_id", Scope: string(scope)})
	for key, values := range buffer.header {
		w.Header()[key] = values
	}
	var body map[string]any
	if json.Unmarshal(buffer.Bytes(), &body) != nil {
		w.WriteHeader(buffer.status)
		w.Write(buffer.Bytes())
		return
	}
	if buffer.status != 200 {
		if errors, ok := body["errors"].([]any); ok && len(errors) > 0 {
			if first, ok := errors[0].(map[string]any); ok {
				if parameter, ok := first["field"].(string); ok && (parameter == "?page_size" || parameter == "?sort") {
					body["parameter"] = parameter
					for _, raw := range errors {
						raw.(map[string]any)["field"] = ""
					}
				}
			}
		}
		body["message"] = "invalid record list query"
		jsonResponse(w, buffer.status, body)
		return
	}
	items := []any{}
	for _, raw := range body["items"].([]any) {
		items = append(items, raw.(map[string]any)["_cmp_record"])
	}
	body["items"] = items
	for _, raw := range body["applied_filters"].([]any) {
		f := raw.(map[string]any)
		h := strings.TrimPrefix(f["field"].(string), "cmp_value_")
		f["field"] = h
		if types[h] == "DATE" {
			if v, ok := f["value"].(string); ok {
				f["value"] = strings.TrimSuffix(v, "T00:00:00Z")
			}
			if vs, ok := f["value"].([]any); ok {
				for i, v := range vs {
					vs[i] = strings.TrimSuffix(v.(string), "T00:00:00Z")
				}
			}
		}
	}
	if originalSort == "" {
		body["sort"] = "record_id"
	} else {
		body["sort"] = originalSort
	}
	jsonResponse(w, 200, body)
}

func cmpRecordListQueryError(w http.ResponseWriter, parameter, errorCode, code string) {
	jsonResponse(w, 422, map[string]any{"error": errorCode, "message": "invalid record list query", "retryable": false, "parameter": parameter, "errors": []map[string]string{{"field": "", "code": code}}})
}
