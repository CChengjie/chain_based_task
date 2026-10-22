package main

import (
	"bytes"
	"encoding/base64"
	"encoding/csv"
	"encoding/json"
	"net/http"
	"sort"
	"strconv"
	"strings"
	"time"
)

func intersects(a, b []string) bool {
	for _, s := range a {
		if contains(b, s) {
			return true
		}
	}
	return false
}
func scoped(a *Account, deps, dists []string) bool {
	if has(a, "platform_administrator") {
		return true
	}
	if !intersects(a.Departments, deps) {
		return false
	}
	if has(a, "department_manager") {
		return true
	}
	return len(dists) == 0 || len(a.Districts) == 0 || intersects(a.Districts, dists)
}
func auditVisible(a *Account, e object) bool {
	return scoped(a, list(e["department_codes"]), list(e["district_codes"]))
}
func auditFilters(r *http.Request) object {
	o := object{}
	for _, k := range []string{"entity_type", "event_type", "actor_id", "from", "to", "start_time", "end_time"} {
		if v := r.URL.Query().Get(k); v != "" {
			o[k] = v
		}
	}
	return o
}
func filtered(events []object, a *Account, f object) []object {
	out := []object{}
	for _, e := range events {
		if !auditVisible(a, e) {
			continue
		}
		match := true
		for k, v := range f {
			switch k {
			case "from", "start_time":
				if instantBefore(str(e, "occurred_at"), v.(string)) {
					match = false
				}
			case "to", "end_time":
				if instantBefore(v.(string), str(e, "occurred_at")) {
					match = false
				}
			default:
				if e[k] != v {
					match = false
				}
			}
		}
		if match {
			out = append(out, e)
		}
	}
	sort.Slice(out, func(i, j int) bool {
		if out[i]["occurred_at"] == out[j]["occurred_at"] {
			return str(out[i], "event_id") < str(out[j], "event_id")
		}
		return instantBefore(str(out[i], "occurred_at"), str(out[j], "occurred_at"))
	})
	return out
}
func (s *state) auditAPI(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	export := strings.HasSuffix(r.URL.Path, "/export") || strings.HasSuffix(r.URL.Path, "contact-email-export")
	if export {
		if !permit(w, a, "department_manager", "platform_administrator") || !requireMethod(w, r, "POST") {
			return
		}
		f := auditFilters(r)
		if r.ContentLength > 0 {
			b := readBody(w, r)
			if b == nil {
				return
			}
			if nested, ok := b["filters"].(map[string]any); ok {
				b = nested
			}
			for k, v := range b {
				if contains([]string{"entity_type", "event_type", "actor_id", "from", "to", "start_time", "end_time"}, k) {
					if _, ok := v.(string); !ok {
						validation(w, k, "INVALID_VALUE")
						return
					}
					f[k] = v
				}
			}
		}
		var buf bytes.Buffer
		c := csv.NewWriter(&buf)
		c.UseCRLF = true
		count := 0
		kind := "audit-events"
		if strings.HasSuffix(r.URL.Path, "contact-email-export") {
			kind = "contact-emails"
			_ = c.Write([]string{"email", "display_name", "contact_category", "preferred_language"})
			accounts := []*Account{}
			for _, u := range d.Accounts {
				if u.Type == "constituent" && !u.OptOut && scoped(a, u.Departments, u.Districts) {
					accounts = append(accounts, u)
				}
			}
			sort.Slice(accounts, func(i, j int) bool { return strings.ToLower(accounts[i].Email) < strings.ToLower(accounts[j].Email) })
			for _, u := range accounts {
				_ = c.Write([]string{u.Email, u.Name, u.Category, u.Language})
				count++
			}
		} else {
			headers := []string{"event_id", "entity_type", "entity_id", "event_type", "actor_type", "actor_id", "occurred_at", "source_channel", "before_values", "after_values", "correlation_id"}
			_ = c.Write(headers)
			for _, e := range filtered(d.Audit, a, f) {
				row := []string{}
				for _, k := range headers {
					v := str(e, k)
					if k == "before_values" || k == "after_values" {
						b, _ := json.Marshal(e[k])
						v = string(b)
						if v == "null" {
							v = "{}"
						}
					}
					row = append(row, v)
				}
				_ = c.Write(row)
				count++
			}
		}
		c.Flush()
		d.event(r, a, "EXPORT", randomID(), "EXPORT_CREATED", nil, object{"export_kind": kind, "applied_filters": f, "row_count": count}, a.Departments, a.Districts)
		w.Header().Set("Content-Type", "text/csv; charset=utf-8")
		w.Header().Set("Content-Disposition", `attachment; filename="`+kind+`.csv"`)
		w.WriteHeader(200)
		_, _ = w.Write(buf.Bytes())
		return
	}
	if !requireMethod(w, r, "GET") {
		return
	}
	if id := r.PathValue("id"); id != "" {
		for _, e := range d.Audit {
			if str(e, "event_id") == id {
				if !auditVisible(a, e) {
					apiError(w, 403, "FORBIDDEN", "record outside scope", false)
					return
				}
				jsonResponse(w, 200, e)
				return
			}
		}
		apiError(w, 404, "NOT_FOUND", "event not found", false)
		return
	}
	size := 50
	if v := r.URL.Query().Get("page_size"); v != "" {
		n, e := strconv.Atoi(v)
		if e != nil || n < 1 || n > 100 {
			validation(w, "page_size", "INVALID_VALUE")
			return
		}
		size = n
	}
	f := auditFilters(r)
	items := filtered(d.Audit, a, f)
	start := 0
	if token := r.URL.Query().Get("page_token"); token != "" {
		b, e := base64.RawURLEncoding.DecodeString(token)
		if e != nil {
			validation(w, "page_token", "INVALID_VALUE")
			return
		}
		found := false
		for i, v := range items {
			if str(v, "event_id") == string(b) {
				start = i + 1
				found = true
				break
			}
		}
		if !found {
			validation(w, "page_token", "INVALID_VALUE")
			return
		}
	}
	end := start + size
	var next any
	if end < len(items) {
		next = base64.RawURLEncoding.EncodeToString([]byte(str(items[end-1], "event_id")))
	} else {
		end = len(items)
	}
	jsonResponse(w, 200, object{"items": items[start:end], "next_page_token": next, "total_count": len(items), "applied_filters": f, "sort": []string{"occurred_at:asc", "event_id:asc"}})
}

func instantBefore(a, b string) bool {
	x, ex := time.Parse(time.RFC3339Nano, a)
	y, ey := time.Parse(time.RFC3339Nano, b)
	return ex == nil && ey == nil && x.Before(y)
}
