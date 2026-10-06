package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/mail"
	"sort"
	"strconv"
	"strings"
	"time"
)

const c311NamespaceSlug = "city311-domain"

func init() { registrations = append(registrations, registerC311Domain) }
func c311ModuleIDLocked(s *state) string {
	for _, m := range s.modules {
		if m.Handle == "service_requests" && s.namespaces[m.NamespaceID].Slug == c311NamespaceSlug {
			return m.ID
		}
	}
	now := autNow().UTC().Format(time.RFC3339Nano)
	ns := cmpNamespace{ID: cmpDefinitionID(), Slug: c311NamespaceSlug, Name: "City311", Enabled: true, Version: 1, CreatedAt: now, UpdatedAt: now}
	s.namespaces[ns.ID] = ns
	m := cmpModule{ID: cmpDefinitionID(), NamespaceID: ns.ID, Handle: "service_requests", Name: "City311 service requests", Version: 1, CreatedAt: now, UpdatedAt: now, Permissions: map[string]map[string]any{"platform_administrator": {"read": true}, "service_agent": {"read": true, "condition": map[string]any{"kind": "creator"}}}, Fields: []map[string]any{}}
	for _, f := range []string{"summary", "description", "service_type", "requester_email", "requester_name", "owner_actor", "department_code", "district_code", "source_channel", "origin_class", "status", "request_number", "priority", "assignee", "duplicate_group", "history", "relationships", "collaborators", "location", "notes", "external_work_order_id", "external_status_url", "external_status", "external_version", "notes"} {
		m.Fields = append(m.Fields, map[string]any{"handle": f, "label": f, "type": "TEXT", "active": true, "required": false, "unique": false, "multi_value": false})
	}
	s.modules[m.ID] = m
	s.records[m.ID] = map[string]cmpRecord{}
	return m.ID
}
func c311RequestLocked(s *state, id string) (cmpRecord, bool) {
	for mid, m := range s.modules {
		if m.Handle == "service_requests" && s.namespaces[m.NamespaceID].Slug == c311NamespaceSlug {
			r, ok := s.records[mid][id]
			return r, ok
		}
	}
	return cmpRecord{}, false
}
func c311Projection(r cmpRecord) map[string]any {
	p := map[string]any{}
	for k, v := range r.Values {
		p[k] = v
	}
	for _, k := range []string{"history", "relationships", "collaborators", "location", "notes"} {
		if raw, ok := r.Values[k].(string); ok && raw != "" {
			var v any
			if json.Unmarshal([]byte(raw), &v) == nil {
				p[k] = v
			}
		}
	}
	p["request_id"] = r.ID
	p["version"] = r.Version
	p["created_at"] = r.CreatedAt
	p["updated_at"] = r.UpdatedAt
	p["links"] = map[string]string{"self": "/api/v1/staff/service-requests/" + r.ID}
	return p
}
func c311VisibleLocked(s *state, actor string, r cmpRecord) bool {
	if actor == "" {
		return false
	}
	u := s.users[actor]
	if !u.Active {
		return false
	}
	if s.roles[actor]["platform_administrator"] || u.ActorType == "platform_administrator" {
		return true
	}
	if u.ActorType == "constituent" {
		return r.Values["owner_actor"] == actor
	}
	if u.ActorType != "staff" {
		return false
	}
	dept := anyString(r.Values["department_code"])
	district := anyString(r.Values["district_code"])
	departments := u.DepartmentCodes
	if len(departments) == 0 && u.Department != "" {
		departments = []string{strings.ToUpper(strings.ReplaceAll(u.Department, "-", "_"))}
	}
	return c311Contains(departments, dept) && (s.roles[actor]["department_manager"] || district == "" || c311Contains(u.DistrictCodes, district))
}
func c311Clone(r cmpRecord) cmpRecord {
	raw, _ := json.Marshal(r)
	var out cmpRecord
	_ = json.Unmarshal(raw, &out)
	return out
}
func c311CommitMutationLocked(s *state, before, next cmpRecord, actor, eventType string) error {
	snapshot, _ := json.Marshal(s.persisted())
	if before.ID != "" {
		next.UpdatedAt = autNow().UTC().Format(time.RFC3339Nano)
	}
	next.UpdatedBy = actor
	if before.ID != "" {
		next.Version = before.Version + 1
	}
	s.records[next.ModuleID][next.ID] = next
	s.recordLocked(actor, next.ID, eventType, map[string]string{"entity_type": "service_request", "source_channel": anyString(next.Values["source_channel"]), "before_values": sysAuditSnapshot(c311Projection(before)), "after_values": sysAuditSnapshot(c311Projection(next))})
	if s.dbErr != nil {
		err := s.dbErr
		var prior persistedState
		if json.Unmarshal(snapshot, &prior) == nil {
			s.restore(prior)
		}
		s.dbErr = err
		return err
	}
	return nil
}
func c311StoreRequestLocked(s *state, r cmpRecord) error {
	s.records[r.ModuleID][r.ID] = r
	s.saveLocked()
	return s.dbErr
}
func c311History(r *cmpRecord, status string) {
	history := []map[string]string{}
	_ = json.Unmarshal([]byte(anyString(r.Values["history"])), &history)
	history = append(history, map[string]string{"action": status, "date_time": autNow().UTC().Format(time.RFC3339Nano), "department": anyString(r.Values["department_code"])})
	raw, _ := json.Marshal(history)
	r.Values["history"] = string(raw)
}
func c311ReadBody(w http.ResponseWriter, r *http.Request) (map[string]any, bool) {
	var body map[string]any
	if json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&body) != nil || body == nil {
		sysValidationError(w, "body", "INVALID_FORMAT")
		return nil, false
	}
	return body, true
}
func c311Expected(w http.ResponseWriter, r *http.Request, rec cmpRecord) bool {
	return cmpIfMatch(w, r, rec.Version)
}
func c311Create(s *state, w http.ResponseWriter, r *http.Request, actor, channel string, draft bool) {
	body, ok := c311ReadBody(w, r)
	if !ok {
		return
	}
	key := r.Header.Get("Idempotency-Key")
	if key == "" {
		sysValidationError(w, "Idempotency-Key", "REQUIRED")
		return
	}
	if !draft {
		if err := c311Validate(body); err != "" {
			sysValidationError(w, err, "INVALID_VALUE")
			return
		}
	}
	raw, _ := json.Marshal(body)
	sum := sha256.Sum256(raw)
	fingerprint := hex.EncodeToString(sum[:])
	s.mu.Lock()
	defer s.mu.Unlock()
	idem := "c311.idempotency." + channel + "." + actor + "." + key
	if previous := s.values[idem]; previous != "" {
		var p map[string]any
		_ = json.Unmarshal([]byte(previous), &p)
		if p["fingerprint"] != fingerprint {
			apiError(w, 409, "IDEMPOTENCY_CONFLICT", "idempotency key differs", false)
			return
		}
		jsonResponse(w, 200, p["response"])
		return
	}
	snapshot, _ := json.Marshal(s.persisted())
	mid := c311ModuleIDLocked(s)
	now := autNow().UTC().Format(time.RFC3339Nano)
	rec := cmpRecord{ID: cmpDefinitionID(), ModuleID: mid, NamespaceID: s.modules[mid].NamespaceID, CreatedBy: actor, UpdatedBy: actor, CreatedAt: now, UpdatedAt: now, Version: 1, Values: map[string]any{"status": "DRAFT", "source_channel": channel, "origin_class": "EXTERNAL", "owner_actor": actor, "district_code": "", "priority": "NORMAL", "history": "[]", "relationships": "[]", "collaborators": "[]"}}
	c311ApplyBody(&rec, body)
	if channel == "STAFF_IN_PERSON" {
		owner := ""
		for key, u := range s.users {
			if u.Email == rec.Values["requester_email"] && u.ActorType == "constituent" && u.Active {
				owner = key
				break
			}
		}
		if owner == "" {
			var prior persistedState
			_ = json.Unmarshal(snapshot, &prior)
			s.restore(prior)
			sysValidationError(w, "requester/email", "CONSTITUENT_NOT_FOUND")
			return
		}
		rec.Values["owner_actor"] = owner
		if !c311VisibleLocked(s, actor, rec) {
			var prior persistedState
			_ = json.Unmarshal(snapshot, &prior)
			s.restore(prior)
			apiError(w, 403, "FORBIDDEN", "intake outside scope", false)
			return
		}
	}
	if !draft {
		c311SubmitNumberLocked(s, &rec)
		c311History(&rec, "SUBMITTED")
	}
	mailID := ""
	if !draft {
		mailID = c311QueueConfirmationLocked(s, rec, actor)
	}
	response := c311Projection(rec)
	receipt, _ := json.Marshal(map[string]any{"fingerprint": fingerprint, "response": response})
	s.values[idem] = string(receipt)
	if err := c311CommitMutationLocked(s, cmpRecord{}, rec, actor, "service_request.created"); err != nil {
		var prior persistedState
		if json.Unmarshal(snapshot, &prior) == nil {
			s.restore(prior)
		}
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "persistence unavailable", true)
		return
	}
	if mailID != "" {
		go s.attemptSysMail(mailID)
	}
	jsonResponse(w, 201, response)
}
func c311SubmitNumberLocked(s *state, r *cmpRecord) {
	year := autNow().UTC().Year()
	key := fmt.Sprintf("c311.number.%d", year)
	n, _ := strconv.Atoi(s.values[key])
	if n < 40 {
		n = 40
	}
	n++
	s.values[key] = strconv.Itoa(n)
	r.Values["request_number"] = fmt.Sprintf("SR-%d-%05d", year, n)
	r.Values["status"] = "SUBMITTED"
}
func c311ApplyBody(rec *cmpRecord, b map[string]any) {
	for _, k := range []string{"summary", "description", "service_type"} {
		if v, ok := b[k]; ok {
			rec.Values[k] = v
		}
	}
	if requester, ok := b["requester"].(map[string]any); ok {
		for _, k := range []string{"email", "name"} {
			if v, ok := requester[k]; ok {
				rec.Values["requester_"+k] = v
			}
		}
	}
	if location, ok := b["location"]; ok {
		raw, _ := json.Marshal(location)
		rec.Values["location"] = string(raw)
	}
	routing := map[string]string{"TREE_MAINTENANCE": "PUBLIC_WORKS", "POTHOLE": "STREETS", "MISSED_TRASH": "SANITATION", "GENERAL_INQUIRY": "GENERAL_SERVICES"}
	rec.Values["department_code"] = routing[anyString(rec.Values["service_type"])]
}
func c311Validate(b map[string]any) string {
	if len([]rune(strings.TrimSpace(anyString(b["summary"])))) < 5 || len([]rune(anyString(b["summary"]))) > 160 {
		return "summary"
	}
	if len([]rune(strings.TrimSpace(anyString(b["description"])))) < 10 {
		return "description"
	}
	stype := anyString(b["service_type"])
	if !c311Contains([]string{"TREE_MAINTENANCE", "POTHOLE", "MISSED_TRASH", "GENERAL_INQUIRY"}, stype) {
		return "service_type"
	}
	rq, ok := b["requester"].(map[string]any)
	address, emailErr := mail.ParseAddress(anyString(rq["email"]))
	if !ok || emailErr != nil || address.Address != anyString(rq["email"]) {
		return "requester/email"
	}
	if stype != "GENERAL_INQUIRY" {
		loc, ok := b["location"].(map[string]any)
		if !ok || strings.TrimSpace(anyString(loc["address"])) == "" {
			return "location/address"
		}
		lat, lok := loc["latitude"].(float64)
		lon, ook := loc["longitude"].(float64)
		if !lok || !ook || lat < -90 || lat > 90 || lon < -180 || lon > 180 {
			return "location/coordinates"
		}
	}
	return ""
}
func c311ReadIntegration(s *state, w http.ResponseWriter, r *http.Request, id string) bool {
	s.mu.Lock()
	rec, ok := c311RequestLocked(s, id)
	s.mu.Unlock()
	if !ok {
		return false
	}
	if !requireMethod(w, r, "GET") {
		return true
	}
	jsonResponse(w, 200, c311Projection(rec))
	return true
}
func registerC311Domain(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/portal/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == "GET" {
			actor := actorFrom(r, s)
			if actor == "" {
				apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
				return
			}
			s.mu.Lock()
			defer s.mu.Unlock()
			items := []map[string]any{}
			for mid, m := range s.modules {
				if m.Handle == "service_requests" && s.namespaces[m.NamespaceID].Slug == c311NamespaceSlug {
					for _, rec := range s.records[mid] {
						if rec.Values["owner_actor"] == actor {
							items = append(items, c311Projection(rec))
						}
					}
				}
			}
			jsonResponse(w, 200, map[string]any{"items": items})
			return
		}
		if !requireMethod(w, r, "POST") {
			return
		}
		actor := actorFrom(r, s)
		channel := "PORTAL_ANONYMOUS"
		if actor != "" {
			channel = "PORTAL_AUTHENTICATED"
		}
		c311Create(s, w, r, actor, channel, false)
	})
	mux.HandleFunc("/api/v1/portal/service-request-drafts", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
			return
		}
		c311Create(s, w, r, actor, "PORTAL_AUTHENTICATED", true)
	})
	mux.HandleFunc("/api/v1/portal/service-request-drafts/", func(w http.ResponseWriter, r *http.Request) { c311Draft(s, w, r) })
	mux.HandleFunc("/api/v1/public/service-request-status", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		b, ok := c311ReadBody(w, r)
		if !ok {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		for mid, m := range s.modules {
			if m.Handle != "service_requests" || s.namespaces[m.NamespaceID].Slug != c311NamespaceSlug {
				continue
			}
			for _, rec := range s.records[mid] {
				if rec.Values["request_number"] == b["request_number"] && rec.Values["requester_email"] == b["email"] && rec.Values["status"] != "DRAFT" {
					p := c311Projection(rec)
					jsonResponse(w, 200, map[string]any{"request_detail": map[string]any{"request_number": p["request_number"], "status": p["status"], "history": p["history"]}})
					return
				}
			}
		}
		jsonResponse(w, 404, map[string]any{"request_detail": nil})
	})
	mux.HandleFunc("/api/v1/staff/service-requests", func(w http.ResponseWriter, r *http.Request) {
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
			return
		}
		s.mu.Lock()
		staffAllowed := c311StaffLocked(s, actor)
		s.mu.Unlock()
		if !staffAllowed {
			apiError(w, 403, "FORBIDDEN", "staff required", false)
			return
		}
		if r.Method == "POST" {
			s.mu.Lock()
			writer := c311WriterLocked(s, actor)
			s.mu.Unlock()
			if !writer {
				apiError(w, 403, "FORBIDDEN", "request operator required", false)
				return
			}
			s.mu.Lock()
			staff := s.users[actor].ActorType == "staff" || s.roles[actor]["platform_administrator"]
			s.mu.Unlock()
			if !staff {
				apiError(w, 403, "FORBIDDEN", "staff required", false)
				return
			}
			c311Create(s, w, r, actor, "STAFF_IN_PERSON", false)
			return
		}
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		items := []map[string]any{}
		for mid, m := range s.modules {
			if m.Handle == "service_requests" && s.namespaces[m.NamespaceID].Slug == c311NamespaceSlug {
				for _, rec := range s.records[mid] {
					if c311VisibleLocked(s, actor, rec) {
						items = append(items, c311Projection(rec))
					}
				}
			}
		}
		sort.Slice(items, func(i, j int) bool { return anyString(items[i]["request_id"]) < anyString(items[j]["request_id"]) })
		jsonResponse(w, 200, map[string]any{"items": items})
	})
	mux.HandleFunc("/api/v1/staff/service-requests/", func(w http.ResponseWriter, r *http.Request) { c311StaffResource(s, w, r) })
}

func c311Contains(xs []string, v string) bool {
	for _, x := range xs {
		if x == v {
			return true
		}
	}
	return false
}
func c311Input(rec cmpRecord) map[string]any {
	p := c311Projection(rec)
	p["requester"] = map[string]any{"email": rec.Values["requester_email"], "name": rec.Values["requester_name"]}
	return p
}
func c311Draft(s *state, w http.ResponseWriter, r *http.Request) {
	actor := actorFrom(r, s)
	if actor == "" {
		apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
		return
	}
	parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/portal/service-request-drafts/"), "/")
	var body map[string]any
	if r.Method == "PATCH" {
		var ok bool
		body, ok = c311ReadBody(w, r)
		if !ok {
			return
		}
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	rec, ok := c311RequestLocked(s, parts[0])
	if !ok || rec.Values["owner_actor"] != actor || rec.Values["status"] != "DRAFT" {
		apiError(w, 404, "NOT_FOUND", "draft unavailable", false)
		return
	}
	if len(parts) == 1 && r.Method == "GET" {
		jsonResponse(w, 200, c311Projection(rec))
		return
	}
	if !c311Expected(w, r, rec) {
		return
	}
	before := c311Clone(rec)
	snapshot, _ := json.Marshal(s.persisted())
	mailID := ""
	switch {
	case len(parts) == 1 && r.Method == "PATCH":
		c311ApplyBody(&rec, body)
	case len(parts) == 1 && r.Method == "DELETE":
		delete(s.records[rec.ModuleID], rec.ID)
		s.recordLocked(actor, rec.ID, "service_request.draft_deleted", nil)
		if s.dbErr != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "persistence unavailable", true)
			return
		}
		w.WriteHeader(204)
		return
	case len(parts) == 2 && parts[1] == "submit" && r.Method == "POST":
		if field := c311Validate(c311Input(rec)); field != "" {
			sysValidationError(w, field, "INVALID_VALUE")
			return
		}
		c311SubmitNumberLocked(s, &rec)
		c311History(&rec, "SUBMITTED")
		mailID = c311QueueConfirmationLocked(s, rec, actor)
	default:
		apiError(w, 405, "METHOD_NOT_ALLOWED", "operation unavailable", false)
		return
	}
	if c311CommitMutationLocked(s, before, rec, actor, "service_request.draft_updated") != nil {
		var prior persistedState
		if json.Unmarshal(snapshot, &prior) == nil {
			s.restore(prior)
		}
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "persistence unavailable", true)
		return
	}
	saved, _ := c311RequestLocked(s, rec.ID)
	if mailID != "" {
		go s.attemptSysMail(mailID)
	}
	jsonResponse(w, 200, c311Projection(saved))
}
func c311StaffLocked(s *state, actor string) bool {
	return s.users[actor].Active && (s.users[actor].ActorType == "staff" || s.roles[actor]["platform_administrator"])
}
func c311StaffResource(s *state, w http.ResponseWriter, r *http.Request) {
	actor := actorFrom(r, s)
	if actor == "" {
		apiError(w, 401, "UNAUTHENTICATED", "sign in required", false)
		return
	}
	parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/staff/service-requests/"), "/")
	s.mu.Lock()
	rec, ok := c311RequestLocked(s, parts[0])
	if !c311StaffLocked(s, actor) {
		s.mu.Unlock()
		apiError(w, 403, "FORBIDDEN", "staff required", false)
		return
	}
	if !ok || !c311VisibleLocked(s, actor, rec) {
		s.mu.Unlock()
		apiError(w, 404, "NOT_FOUND", "request unavailable", false)
		return
	}
	if len(parts) == 1 {
		if !requireMethod(w, r, "GET") {
			s.mu.Unlock()
			return
		}
		p := c311Projection(rec)
		p["available_actions"] = c311ActionsLocked(s, actor, rec)
		s.mu.Unlock()
		jsonResponse(w, 200, p)
		return
	}
	if !c311WriterLocked(s, actor) {
		s.mu.Unlock()
		apiError(w, 403, "FORBIDDEN", "request operator required", false)
		return
	}
	if rec.Values["status"] == "DRAFT" {
		s.mu.Unlock()
		apiError(w, 409, "INVALID_STATUS_TRANSITION", "draft uses owner portal operations", false)
		return
	}
	if !c311Expected(w, r, rec) {
		s.mu.Unlock()
		return
	}
	s.mu.Unlock()
	if parts[1] == "assignment" && r.Method == "POST" {
		c311AssignExternal(s, w, r, rec)
		return
	}
	body := map[string]any{}
	if r.Method != "DELETE" {
		var valid bool
		body, valid = c311ReadBody(w, r)
		if !valid {
			return
		}
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	current, ok := c311RequestLocked(s, rec.ID)
	if !ok || current.Version != rec.Version {
		apiError(w, 409, "VERSION_CONFLICT", "request changed", false)
		return
	}
	before := c311Clone(current)
	rec = c311Clone(current)
	event := "service_request.updated"
	switch parts[1] {
	case "transitions":
		if !requireMethod(w, r, "POST") {
			return
		}
		target := anyString(body["status"])
		if target == "" {
			target = anyString(body["to_status"])
		}
		edges := map[string][]string{"SUBMITTED": {"TRIAGED"}, "TRIAGED": {"ASSIGNED"}, "ASSIGNED": {"IN_PROGRESS"}, "IN_PROGRESS": {"RESOLVED"}, "RESOLVED": {"CLOSED", "REOPENED"}, "CLOSED": {"REOPENED"}, "REOPENED": {"ASSIGNED", "IN_PROGRESS"}}
		if !c311Contains(edges[anyString(rec.Values["status"])], target) {
			apiError(w, 409, "INVALID_STATUS_TRANSITION", "invalid lifecycle edge", false)
			return
		}
		if target == "ASSIGNED" && anyString(rec.Values["external_work_order_id"]) == "" {
			apiError(w, 409, "EXTERNAL_ASSIGNMENT_REQUIRED", "create work order first", false)
			return
		}
		if (target == "CLOSED" || target == "REOPENED") && !c311ApproverLocked(s, actor) {
			apiError(w, 403, "FORBIDDEN", "supervisor required", false)
			return
		}
		rec.Values["status"] = target
		c311History(&rec, target)
		event = "service_request.transitioned"
	case "notes":
		if !requireMethod(w, r, "POST") {
			return
		}
		text := strings.TrimSpace(anyString(body["text"]))
		if text == "" {
			text = strings.TrimSpace(anyString(body["note"]))
		}
		if text == "" {
			sysValidationError(w, "text", "REQUIRED")
			return
		}
		notes := []map[string]string{}
		_ = json.Unmarshal([]byte(anyString(rec.Values["notes"])), &notes)
		notes = append(notes, map[string]string{"text": text, "actor": actor, "created_at": autNow().UTC().Format(time.RFC3339Nano)})
		raw, _ := json.Marshal(notes)
		rec.Values["notes"] = string(raw)
		event = "service_request.note_added"
	case "collaborators":
		if len(parts) != 3 || (r.Method != "PUT" && r.Method != "DELETE") {
			apiError(w, 405, "METHOD_NOT_ALLOWED", "unsupported collaborator operation", false)
			return
		}
		collaborator := parts[2]
		if !c311StaffLocked(s, collaborator) || !c311VisibleLocked(s, collaborator, rec) {
			sysValidationError(w, "staff_id", "INVALID_VALUE")
			return
		}
		ids := []string{}
		_ = json.Unmarshal([]byte(anyString(rec.Values["collaborators"])), &ids)
		out := []string{}
		for _, id := range ids {
			if id != collaborator {
				out = append(out, id)
			}
		}
		if r.Method == "PUT" {
			out = append(out, collaborator)
		}
		raw, _ := json.Marshal(out)
		rec.Values["collaborators"] = string(raw)
		event = "service_request.collaborators_updated"
	default:
		apiError(w, 404, "NOT_FOUND", "operation unavailable", false)
		return
	}
	if c311CommitMutationLocked(s, before, rec, actor, event) != nil {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "persistence unavailable", true)
		return
	}
	saved, _ := c311RequestLocked(s, rec.ID)
	jsonResponse(w, 200, c311Projection(saved))
}

// These capabilities describe implemented operations, rather than promises of
// unimplemented annex actions. The same role predicates guard all mutations.
func c311WriterLocked(s *state, actor string) bool {
	roles := s.roles[actor]
	return c311StaffLocked(s, actor) && (roles["platform_administrator"] || roles["service_agent"] || roles["supervisor"] || roles["department_manager"])
}
func c311ApproverLocked(s *state, actor string) bool {
	roles := s.roles[actor]
	return roles["platform_administrator"] || roles["supervisor"] || roles["department_manager"]
}
func c311ActionsLocked(s *state, actor string, rec cmpRecord) []string {
	out := []string{}
	status := anyString(rec.Values["status"])
	if !c311VisibleLocked(s, actor, rec) || !c311WriterLocked(s, actor) || status == "DRAFT" {
		return out
	}
	out = append(out, "staff.request.note", "staff.request.collaborate")
	if status == "TRIAGED" && anyString(rec.Values["external_work_order_id"]) == "" {
		out = append(out, "staff.request.reassign")
	}
	if c311Contains([]string{"SUBMITTED", "ASSIGNED", "IN_PROGRESS", "REOPENED"}, status) || c311Contains([]string{"RESOLVED", "CLOSED"}, status) && c311ApproverLocked(s, actor) {
		out = append(out, "staff.request.transition")
	}
	return out
}
