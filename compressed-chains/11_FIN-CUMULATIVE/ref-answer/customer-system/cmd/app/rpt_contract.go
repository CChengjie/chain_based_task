package main

import (
	"bytes"
	"crypto/rand"
	"crypto/sha256"
	"encoding/csv"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strings"
	"time"
)

type rptDefinition struct {
	ID          string      `json:"id"`
	CreatorID   string      `json:"creator_id"`
	Creator     string      `json:"-"`
	Entity      string      `json:"entity"`
	Columns     []string    `json:"columns"`
	Filters     []rptFilter `json:"filters"`
	Grouping    []string    `json:"grouping"`
	Sort        []string    `json:"sort"`
	SharedRoles []string    `json:"shared_roles"`
}
type rptFilter struct {
	Field string `json:"field"`
	Op    string `json:"op"`
	Value any    `json:"value"`
}
type rptStored struct {
	Definition rptDefinition `json:"definition"`
	Owner      string        `json:"owner"`
}

func init() { registrations = append(registrations, registerRPTContract) }
func rptAdmin(s *state, a string) bool {
	return s.permitted(a, "platform_administrator") || s.users[a].ActorType == "platform_administrator"
}
func rptAuthor(s *state, a string) bool {
	return rptAdmin(s, a) || s.permitted(a, "department_manager") || s.permitted(a, "supervisor") || s.permitted(a, "service_agent") || s.permitted(a, "reports.write")
}
func rptActor(s *state, w http.ResponseWriter, r *http.Request) (string, bool) {
	a := actorFrom(r, s)
	if a == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	if !rptAuthor(s, a) {
		apiError(w, 403, "FORBIDDEN", "report authority required", false)
		return "", false
	}
	return a, true
}
func rptColumns(entity string) []string {
	if entity == "service-requests" {
		return strings.Split("id,request_id,request_number,status,service_type,summary,description,department_code,district_code,source_channel,origin_class,priority,assignee,duplicate_group,created_at,updated_at", ",")
	}
	if entity == "constituents" {
		entity = "accounts"
	}
	if entity == "accounts" {
		return strings.Split("id,account_id,actor_type,login_identifier,email,display_name,preferred_language,active,roles,department_codes,district_codes,contact_category,email_opt_out,created_at,updated_at", ",")
	}
	if entity == "audit-events" {
		return strings.Split("id,event_id,entity_type,entity_id,event_type,actor_type,actor_id,occurred_at,source_channel,before_values,after_values,correlation_id", ",")
	}
	return nil
}

// Compare authority as well as existing record membership: an empty foreign
// department still represents wider scope and cannot be silently shared.
func rptAuthorityWithin(s *state, viewer, owner string) bool {
	if rptAdmin(s, owner) {
		return rptAuthor(s, viewer)
	}
	if rptAdmin(s, viewer) {
		return false
	}
	o, v := s.users[owner], s.users[viewer]
	od, vd := o.DepartmentCodes, v.DepartmentCodes
	if len(od) == 0 && o.Department != "" {
		od = []string{o.Department}
	}
	if len(vd) == 0 && v.Department != "" {
		vd = []string{v.Department}
	}
	for _, d := range vd {
		if !rptHas(od, d) {
			return false
		}
	}
	if !s.permitted(owner, "department_manager") {
		if s.permitted(viewer, "department_manager") {
			return false
		}
		for _, d := range v.DistrictCodes {
			if !rptHas(o.DistrictCodes, d) {
				return false
			}
		}
	}
	return true
}
func rptHas(xs []string, k string) bool {
	for _, x := range xs {
		if x == k {
			return true
		}
	}
	return false
}
func rptValidate(d rptDefinition) bool {
	fields := rptColumns(d.Entity)
	if fields == nil || len(d.Columns) == 0 || len(d.Columns) > 20 || len(d.Grouping) > 1 || len(d.Sort) > 3 {
		return false
	}
	for _, f := range append(append(append([]string{}, d.Columns...), d.Grouping...), d.Sort...) {
		if !rptHas(fields, strings.TrimPrefix(f, "-")) {
			return false
		}
	}
	for _, f := range d.Filters {
		if !rptHas(fields, f.Field) || !rptHas([]string{"eq", "ne", "ge", "le", "gt", "lt"}, f.Op) {
			return false
		}
		if strings.HasSuffix(f.Field, "_at") {
			if _, e := time.Parse(time.RFC3339, fmt.Sprint(f.Value)); e != nil {
				return false
			}
		}
	}
	return true
}
func rptID() string {
	b := make([]byte, 16)
	if _, e := rand.Read(b); e != nil {
		panic(e)
	}
	return hex.EncodeToString(b)
}
func rptRead(s *state, id string) (rptStored, bool) {
	var x rptStored
	raw, ok := s.values["rpt.report."+id]
	if !ok || json.Unmarshal([]byte(raw), &x) != nil {
		return rptStored{}, false
	}
	return x, true
}
func rptWrite(s *state, x rptStored) {
	b, _ := json.Marshal(x)
	s.values["rpt.report."+x.Definition.ID] = string(b)
	s.saveLocked()
}
func rptUsable(s *state, a string, x rptStored) bool {
	if a == x.Owner {
		return true
	}
	for _, role := range x.Definition.SharedRoles {
		if s.permitted(a, role) {
			return true
		}
	}
	return false
}
func rptVisibleUser(s *state, a, key string, u user) bool {
	if rptAdmin(s, a) || a == key {
		return true
	}
	own := s.users[a]
	deps := own.DepartmentCodes
	if len(deps) == 0 && own.Department != "" {
		deps = []string{own.Department}
	}
	target := u.DepartmentCodes
	if len(target) == 0 && u.Department != "" {
		target = []string{u.Department}
	}
	matched := false
	for _, d := range target {
		if rptHas(deps, d) {
			matched = true
		}
	}
	if !matched {
		return false
	}
	if s.permitted(a, "department_manager") {
		return true
	}
	for _, d := range u.DistrictCodes {
		if rptHas(own.DistrictCodes, d) {
			return true
		}
	}
	return false
}
func rptRows(s *state, a, entity string) []map[string]any {
	if entity == "service-requests" {
		return rptCityRequestRowsLocked(s, a)
	}
	if entity == "constituents" {
		all := rptRows(s, a, "accounts")
		out := []map[string]any{}
		for _, row := range all {
			if row["actor_type"] == "constituent" {
				out = append(out, row)
			}
		}
		return out
	}
	all := requiredExportRowsLocked(s, entity, time.Time{})
	out := []map[string]any{}
	if entity == "audit-events" {
		for i, row := range all {
			if dataAuditVisibleLocked(s, a, s.audit[i]) {
				row["id"] = row["event_id"]
				out = append(out, row)
			}
		}
		return out
	}
	for _, row := range all {
		for k, u := range s.users {
			id := u.ID
			if id == "" {
				digest := sha256.Sum256([]byte(strings.ToLower(k)))
				id = hex.EncodeToString(digest[:16])
			}
			if id == fmt.Sprint(row["account_id"]) && rptVisibleUser(s, a, k, u) {
				row["id"] = row["account_id"]
				out = append(out, row)
				break
			}
		}
	}
	return out
}
func rptCompare(x, y any) int {
	a, b := fmt.Sprint(x), fmt.Sprint(y)
	if ta, e := time.Parse(time.RFC3339, a); e == nil {
		if tb, e := time.Parse(time.RFC3339, b); e == nil {
			if ta.Before(tb) {
				return -1
			}
			if ta.After(tb) {
				return 1
			}
			return 0
		}
	}
	return strings.Compare(a, b)
}
func rptRun(s *state, a string, d rptDefinition) []map[string]any {
	rows := rptRows(s, a, d.Entity)
	out := []map[string]any{}
	for _, row := range rows {
		match := true
		for _, f := range d.Filters {
			c := rptCompare(row[f.Field], f.Value)
			switch f.Op {
			case "eq":
				match = match && c == 0
			case "ne":
				match = match && c != 0
			case "ge":
				match = match && c >= 0
			case "le":
				match = match && c <= 0
			case "gt":
				match = match && c > 0
			case "lt":
				match = match && c < 0
			}
		}
		if match {
			out = append(out, row)
		}
	}
	sort.SliceStable(out, func(i, j int) bool {
		for _, f := range append(append([]string{}, d.Grouping...), d.Sort...) {
			desc := strings.HasPrefix(f, "-")
			f = strings.TrimPrefix(f, "-")
			c := rptCompare(out[i][f], out[j][f])
			if c != 0 {
				if desc {
					return c > 0
				}
				return c < 0
			}
		}
		return fmt.Sprint(out[i]["id"]) < fmt.Sprint(out[j]["id"])
	})
	return out
}
func rptProject(rows []map[string]any, d rptDefinition) []map[string]any {
	out := []map[string]any{}
	for _, row := range rows {
		item := map[string]any{"id": row["id"]}
		for _, c := range d.Columns {
			item[c] = row[c]
		}
		out = append(out, item)
	}
	return out
}
func rptCSV(w http.ResponseWriter, cols []string, rows []map[string]any) {
	var b bytes.Buffer
	c := csv.NewWriter(&b)
	c.UseCRLF = true
	_ = c.Write(cols)
	for _, row := range rows {
		v := []string{}
		for _, f := range cols {
			str := ""
			if row[f] != nil {
				switch row[f].(type) {
				case []string, []any, map[string]any:
					data, _ := json.Marshal(row[f])
					str = string(data)
				default:
					str = fmt.Sprint(row[f])
				}
			}
			v = append(v, str)
		}
		_ = c.Write(v)
	}
	c.Flush()
	w.Header().Set("Content-Type", "text/csv; charset=utf-8")
	w.WriteHeader(200)
	_, _ = w.Write(b.Bytes())
}
func rptAudit(s *state, a, id string, rows []map[string]any) {
	ids := []string{}
	for _, row := range rows {
		ids = append(ids, fmt.Sprint(row["id"]))
	}
	b, _ := json.Marshal(map[string]any{"report_id": id, "snapshot_ids": ids, "row_count": len(ids)})
	s.recordLocked(a, id, "report_export", map[string]string{"entity_type": "report", "source_channel": "api", "after_values": string(b), "department_code": s.users[a].Department})
}
func registerRPTContract(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/report-builder", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := rptActor(s, w, r); !ok {
			return
		}
		entity := r.URL.Query().Get("entity")
		if entity == "" {
			entity = "accounts"
		}
		fields := rptColumns(entity)
		if fields == nil {
			apiError(w, 422, "INVALID_FILTER", "unsupported entity", false)
			return
		}
		jsonResponse(w, 200, map[string]any{"fields": fields, "filters": fields, "grouping": fields, "sorting": fields})
	})
	mux.HandleFunc("/api/v1/staff/reports", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		a, ok := rptActor(s, w, r)
		if !ok {
			return
		}
		if r.Method == "GET" {
			out := []rptDefinition{}
			for key := range s.values {
				if strings.HasPrefix(key, "rpt.report.") {
					x, exists := rptRead(s, strings.TrimPrefix(key, "rpt.report."))
					if exists && rptUsable(s, a, x) {
						out = append(out, x.Definition)
					}
				}
			}
			sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
			jsonResponse(w, 200, map[string]any{"items": out})
			return
		}
		if !requireMethod(w, r, "POST") {
			return
		}
		var d rptDefinition
		if json.NewDecoder(http.MaxBytesReader(w, r.Body, 1048576)).Decode(&d) != nil || !rptValidate(d) {
			apiError(w, 422, "VALIDATION_ERROR", "invalid report definition", false)
			return
		}
		d.ID = rptID()
		d.CreatorID = sysAccountAuditEntity(s, a)
		d.SharedRoles = []string{}
		if d.Grouping == nil {
			d.Grouping = []string{}
		}
		if d.Filters == nil {
			d.Filters = []rptFilter{}
		}
		if d.Sort == nil {
			d.Sort = []string{}
		}
		rptWrite(s, rptStored{d, a})
		if _, durable := rptRead(s, d.ID); !durable {
			apiError(w, 503, "COMMIT_FAILED", "report could not be committed", true)
			return
		}
		jsonResponse(w, 201, d)
	})
	mux.HandleFunc("/api/v1/staff/reports/", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		a, ok := rptActor(s, w, r)
		if !ok {
			return
		}
		parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/staff/reports/"), "/")
		x, exists := rptRead(s, parts[0])
		if !exists {
			apiError(w, 404, "NOT_FOUND", "report not found", false)
			return
		}
		if !rptUsable(s, a, x) {
			apiError(w, 403, "FORBIDDEN", "report permission denied", false)
			return
		}
		op := ""
		if len(parts) > 1 {
			op = parts[1]
		}
		if op == "" {
			if !requireMethod(w, r, "GET") {
				return
			}
			jsonResponse(w, 200, x.Definition)
			return
		}
		if op == "share" {
			if !requireMethod(w, r, "POST") {
				return
			}
			if a != x.Owner {
				apiError(w, 403, "FORBIDDEN", "creator required", false)
				return
			}
			var body struct {
				Role string `json:"role"`
			}
			if json.NewDecoder(r.Body).Decode(&body) != nil || body.Role == "" {
				apiError(w, 422, "VALIDATION_ERROR", "role required", false)
				return
			}
			found := false
			allowed := true
			for key, roles := range s.roles {
				if roles[body.Role] {
					found = true
					if !rptAuthor(s, key) || !rptAuthorityWithin(s, key, a) {
						allowed = false
					}
					viewer := rptRows(s, key, x.Definition.Entity)
					owner := rptRows(s, a, x.Definition.Entity)
					visible := map[string]bool{}
					for _, row := range owner {
						visible[fmt.Sprint(row["id"])] = true
					}
					for _, row := range viewer {
						if !visible[fmt.Sprint(row["id"])] {
							allowed = false
						}
					}
					if rptAdmin(s, key) && !rptAdmin(s, a) {
						allowed = false
					}
				}
			}
			if !found || !allowed {
				apiError(w, 403, "FORBIDDEN", "sharing role has wider authority", false)
				return
			}
			if !rptHas(x.Definition.SharedRoles, body.Role) {
				x.Definition.SharedRoles = append(x.Definition.SharedRoles, body.Role)
				rptWrite(s, x)
			}
			jsonResponse(w, 200, x.Definition)
			return
		}
		if !rptHas([]string{"run", "export", "csv"}, op) {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		if r.Method != "GET" && r.Method != "POST" {
			requireMethod(w, r, "GET")
			return
		}
		d := x.Definition
		if r.Method == "POST" {
			var body struct {
				Filters []rptFilter `json:"filters"`
			}
			if json.NewDecoder(r.Body).Decode(&body) != nil {
				apiError(w, 422, "VALIDATION_ERROR", "invalid run", false)
				return
			}
			if body.Filters != nil {
				d.Filters = body.Filters
			}
			if !rptValidate(d) {
				apiError(w, 422, "INVALID_FILTER", "invalid run filters", false)
				return
			}
		}
		rows := rptRun(s, a, d)
		projected := rptProject(rows, d)
		if op == "export" || op == "csv" {
			rptAudit(s, a, d.ID, rows)
		}
		if op == "csv" {
			rptCSV(w, d.Columns, projected)
			return
		}
		jsonResponse(w, 200, map[string]any{"items": projected, "generated_at": time.Now().UTC().Format(time.RFC3339), "report_id": d.ID})
	})
}
