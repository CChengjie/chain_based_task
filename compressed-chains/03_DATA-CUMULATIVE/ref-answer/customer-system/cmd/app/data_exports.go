package main

import (
	"net/http"
	"net/url"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

func requiredExportRowsLocked(s *state, entity string, since time.Time) []map[string]any {
	rows := []map[string]any{}
	if entity == "accounts" {
		for _, u := range s.users {
			updated := u.UpdatedAt
			if updated == "" {
				updated = u.CreatedAt
			}
			if !requiredExportAtOrAfter(updated, since) {
				continue
			}
			row := dataAccountFields(u)
			if u.ActorType == "constituent" {
				row["department_codes"] = []string{}
				row["district_codes"] = []string{}
			}
			row["account_id"], row["created_at"], row["updated_at"] = u.ID, u.CreatedAt, updated
			if u.LoginIdentifier == "" {
				row["login_identifier"] = nil
			}
			rows = append(rows, row)
		}
		sort.Slice(rows, func(i, j int) bool { return rows[i]["account_id"].(string) < rows[j]["account_id"].(string) })
	} else {
		for _, e := range s.audit {
			if requiredExportAtOrAfter(e.Time, since) {
				row := dataAuditFields(e)
				row["event_id"] = e.ID
				rows = append(rows, row)
			}
		}
		sort.Slice(rows, func(i, j int) bool { return rows[i]["event_id"].(string) < rows[j]["event_id"].(string) })
	}
	return rows
}
func requiredExportAtOrAfter(value string, since time.Time) bool {
	if since.IsZero() {
		return true
	}
	v, e := time.Parse(time.RFC3339Nano, value)
	return e == nil && !v.Before(since)
}
func dataExportLocked(w http.ResponseWriter, r *http.Request, s *state, clientID, entity string) {
	if entity != "accounts" && entity != "audit-events" {
		apiError(w, 404, "NOT_FOUND", "export entity not found", false)
		return
	}
	s.ensureDATAStateLocked()
	if s.data.Rates == nil {
		s.data.Rates = map[string][]time.Time{}
	}
	now := time.Now().UTC()
	recent := []time.Time{}
	for _, instant := range s.data.Rates[clientID] {
		if now.Sub(instant) < time.Minute {
			recent = append(recent, instant)
		}
	}
	if len(recent) >= 60 {
		retry := int((time.Minute - now.Sub(recent[0]) + time.Second - 1) / time.Second)
		w.Header().Set("Retry-After", strconv.Itoa(max(1, retry)))
		apiError(w, 429, "RATE_LIMITED", "request rate exceeded", true)
		return
	}
	s.data.Rates[clientID] = append(recent, now)
	size := dataDefaultPageSize()
	q := r.URL.Query()
	if value, ok := q["page_size"]; ok {
		if len(value) != 1 {
			apiError(w, 422, "INVALID_FILTER", "invalid page size", false)
			return
		}
		n, e := strconv.Atoi(value[0])
		if e != nil || n < 1 || n > 100 {
			apiError(w, 422, "INVALID_FILTER", "invalid page size", false)
			return
		}
		size = n
	}
	var since time.Time
	raw := q.Get("updated_since")
	if raw != "" {
		var e error
		since, e = time.Parse(time.RFC3339Nano, raw)
		if e != nil {
			apiError(w, 422, "INVALID_FILTER", "invalid updated_since", false)
			return
		}
	}
	bound := url.Values{"entity": {entity}, "page_size": {strconv.Itoa(size)}, "updated_since": {raw}}
	binding := dataCursorBinding("export", clientID, bound.Encode())
	token := q.Get("page_token")
	var cursor dataCursor
	if token != "" {
		var ok bool
		cursor, ok = s.dataCursorLocked(token)
		if !ok || cursor.Binding != binding || cursor.Offset >= len(cursor.Rows) {
			apiError(w, 400, "INVALID_PAGE_TOKEN", "invalid export token", false)
			return
		}
	} else {
		cursor = dataCursor{Binding: binding, GeneratedAt: now.Format(time.RFC3339Nano), Rows: requiredExportRowsLocked(s, entity, since)}
	}
	end := min(cursor.Offset+size, len(cursor.Rows))
	items := cursor.Rows[cursor.Offset:end]
	if items == nil {
		items = []map[string]any{}
	}
	var next any
	if end < len(cursor.Rows) {
		id, e := newSessionToken()
		if e != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "cursor unavailable", true)
			return
		}
		continuation := cursor
		continuation.Offset = end
		s.storeDATACursorLocked(id, continuation)
		next = id
	}
	s.recordLocked(clientID, entity, "export.read", map[string]string{"entity": entity, "updated_since": raw, "page_size": strconv.Itoa(size), "row_count": strconv.Itoa(len(items)), "instant": now.Format(time.RFC3339Nano)})
	jsonResponse(w, 200, map[string]any{"items": items, "next_page_token": next, "generated_at": cursor.GeneratedAt})
}
func registerDATAExports(s *state, mux routeRegistrar) {
	verifier := newIntegrationBearerVerifier(os.Getenv("OIDC_ISSUER_URL"), os.Getenv("OAUTH_AUDIENCE"), nil)
	mux.HandleFunc("/api/v1/export/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		entity := strings.TrimPrefix(r.URL.Path, "/api/v1/export/")
		if entity != "accounts" && entity != "audit-events" {
			apiError(w, 404, "NOT_FOUND", "export entity not found", false)
			return
		}
		clientID, code := verifier.verify(r, "crm.export", s.lookupIntegrationClient)
		if code != "" {
			status := 401
			if code == "INSUFFICIENT_SCOPE" {
				status = 403
			}
			apiError(w, status, code, "integration authentication failed", false)
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		s.requestActor = clientID
		dataExportLocked(w, r, s, clientID, entity)
	})
}
func init() { registrations = append(registrations, registerDATAExports) }
