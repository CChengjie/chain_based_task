package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"
)

func rptIntegrationScopeLocked(s *state, client string) (string, string, bool) {
	actor, scoped := s.values["rpt.integration.scope."+client]
	if !scoped {
		return "", "legacy.deployment-wide", true
	}
	u, exists := s.users[actor]
	if !exists || !u.Active || !rptAuthor(s, actor) {
		return "", "", false
	}
	raw, _ := json.Marshal(map[string]any{"actor": actor, "roles": s.roles[actor], "active": u.Active, "department": u.Department, "departments": u.DepartmentCodes, "districts": u.DistrictCodes})
	hash := sha256.Sum256(raw)
	return actor, hex.EncodeToString(hash[:]), true
}
func rptIntegrationRowsLocked(s *state, actor, entity string, since time.Time) []map[string]any {
	rows := requiredExportRowsLocked(s, entity, since)
	if actor == "" {
		return rows
	}
	allowed := map[string]bool{}
	field := "account_id"
	if entity == "service-requests" {
		field = "request_id"
	}
	if entity == "audit-events" {
		field = "event_id"
	}
	for _, row := range rptRows(s, actor, entity) {
		allowed[fmt.Sprint(row[field])] = true
	}
	out := []map[string]any{}
	for _, row := range rows {
		if allowed[fmt.Sprint(row[field])] {
			out = append(out, row)
		}
	}
	return out
}
func rptIntegrationFields(entity string) map[string]string {
	if entity == "service-requests" {
		fields := map[string]string{}
		for _, name := range rptColumns(entity) {
			fields[name] = "string"
		}
		fields["created_at"], fields["updated_at"] = "instant", "instant"
		return fields
	}
	if entity == "constituents" {
		entity = "accounts"
	}
	if entity == "accounts" {
		return map[string]string{"account_id": "string", "actor_type": "string", "email": "string", "display_name": "string", "login_identifier": "string", "preferred_language": "string", "contact_category": "string", "email_opt_out": "boolean", "active": "boolean", "created_at": "instant", "updated_at": "instant"}
	}
	return map[string]string{"event_id": "string", "entity_type": "string", "entity_id": "string", "event_type": "string", "actor_type": "string", "actor_id": "string", "source_channel": "string", "occurred_at": "instant"}
}
func rptIntegrationFilters(w http.ResponseWriter, r *http.Request, entity string) ([]dataListFilter, string, bool) {
	q := r.URL.Query()
	fields := rptIntegrationFields(entity)
	raws := append([]string{}, q["filter"]...)
	for key, values := range q {
		if key == "filter" {
			continue
		}
		if key == "page_size" || key == "page_token" || key == "updated_since" {
			if len(values) != 1 {
				apiError(w, 422, "INVALID_FILTER", "duplicate export parameter", false)
				return nil, "", false
			}
			continue
		}
		if _, ok := fields[key]; !ok || len(values) != 1 {
			apiError(w, 422, "INVALID_FILTER", "unknown export filter", false)
			return nil, "", false
		}
		escaped := strings.NewReplacer("\\", "\\\\", ",", "\\,").Replace(values[0])
		raws = append(raws, key+":eq:"+escaped)
	}
	filters := []dataListFilter{}
	for _, raw := range raws {
		parts := strings.SplitN(raw, ":", 3)
		if len(parts) != 3 {
			apiError(w, 422, "INVALID_FILTER", "malformed export filter", false)
			return nil, "", false
		}
		kind, ok := fields[parts[0]]
		op := parts[1]
		if !ok || !rptHas([]string{"eq", "ne", "in", "present", "lt", "le", "gt", "ge"}, op) || ((op == "lt" || op == "le" || op == "gt" || op == "ge") && kind != "instant") {
			apiError(w, 422, "INVALID_FILTER", "invalid export filter", false)
			return nil, "", false
		}
		values, err := dataListValues(parts[2])
		if err != nil || (op != "in" && len(values) != 1) {
			apiError(w, 422, "INVALID_FILTER", "invalid export value", false)
			return nil, "", false
		}
		var value any
		if op == "present" {
			value, err = dataListValue(parts[2], "boolean")
		} else if op == "in" {
			vs := []any{}
			for _, v := range values {
				item, e := dataListValue(v, kind)
				if e != nil {
					err = e
					break
				}
				vs = append(vs, item)
			}
			value = vs
		} else {
			value, err = dataListValue(values[0], kind)
		}
		if err != nil {
			apiError(w, 422, "INVALID_FILTER", "invalid export value", false)
			return nil, "", false
		}
		filters = append(filters, dataListFilter{parts[0], op, value})
	}
	query := r.URL.Query()
	query.Del("page_token")
	return filters, query.Encode(), true
}
func rptIntegrationFilterRows(rows []map[string]any, filters []dataListFilter, entity string) []map[string]any {
	fields := rptIntegrationFields(entity)
	out := []map[string]any{}
	for _, row := range rows {
		match := true
		for _, f := range filters {
			if !dataListMatch(row, f, fields[f.Field]) {
				match = false
				break
			}
		}
		if match {
			out = append(out, row)
		}
	}
	return out
}
