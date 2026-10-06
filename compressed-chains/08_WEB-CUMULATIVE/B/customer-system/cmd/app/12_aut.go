package main

import (
	"encoding/json"
	"fmt"
	"math"
	"net/http"
	"net/url"
	"os"
	"reflect"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

// AUT work-order 3.1-3.3, 13.4: reject malformed active inputs before listen.
func validateAUTConfig() string {
	for _, key := range []string{"WORKFLOW_OAUTH_TOKEN_URL", "WORKFLOW_API_BASE_URL", "WORKFLOW_CLIENT_ID", "WORKFLOW_CLIENT_SECRET"} {
		if os.Getenv(key) == "" {
			return key
		}
	}
	for _, key := range []string{"WORKFLOW_OAUTH_TOKEN_URL", "WORKFLOW_API_BASE_URL"} {
		u, err := url.Parse(os.Getenv(key))
		if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.RawQuery != "" || u.Fragment != "" || (key == "WORKFLOW_API_BASE_URL" && u.Path != "" && u.Path != "/") {
			return key
		}
	}
	tick, err := strconv.Atoi(os.Getenv("SCHEDULER_TICK_SECONDS"))
	if err != nil || tick < 1 || tick > 60 {
		return "SCHEDULER_TICK_SECONDS"
	}
	if raw, set := os.LookupEnv("BENCHMARK_NOW"); set {
		if raw == "" {
			return ""
		}
		if _, err := time.Parse(time.RFC3339, raw); err != nil || (!strings.HasSuffix(raw, "Z") && !strings.Contains(raw[10:], "+") && !strings.Contains(raw[10:], "-")) {
			return "BENCHMARK_NOW"
		}
	}
	return ""
}

type autTrigger struct {
	ID        string         `json:"trigger_id"`
	EventType string         `json:"event_type"`
	Namespace string         `json:"namespace,omitempty"`
	Module    string         `json:"module,omitempty"`
	Enabled   bool           `json:"enabled"`
	Schedule  map[string]any `json:"schedule,omitempty"`
}

type autWorkflow struct {
	ID            string           `json:"workflow_id"`
	TriggerID     string           `json:"trigger_id,omitempty"`
	Handle        string           `json:"handle"`
	Name          string           `json:"name"`
	Trigger       autTrigger       `json:"trigger"`
	Active        bool             `json:"active"`
	ActiveVersion *int             `json:"active_version"`
	Conditions    []map[string]any `json:"conditions"`
	Actions       []map[string]any `json:"actions"`
	RunAs         string           `json:"run_as"`
	Version       int              `json:"version"`
	TriggerStatus string           `json:"trigger_status"`
	CreatedBy     string           `json:"created_by"`
	UpdatedBy     string           `json:"updated_by"`
	CreatedAt     string           `json:"created_at"`
	UpdatedAt     string           `json:"updated_at"`
}

type autExecution struct {
	ID              string             `json:"execution_id"`
	WorkflowID      string             `json:"workflow_id"`
	WorkflowVersion int                `json:"workflow_version"`
	TriggerID       string             `json:"trigger_id"`
	EventType       string             `json:"event_type"`
	ResourceType    *string            `json:"resource_type"`
	ResourceID      *string            `json:"resource_id"`
	Conditions      []map[string]any   `json:"conditions"`
	Actions         []autActionOutcome `json:"actions"`
	Result          *string            `json:"result"`
	StartedAt       string             `json:"started_at"`
	EndedAt         *string            `json:"ended_at"`
	Error           *string            `json:"error"`
}

func init() { registrations = append(registrations, registerAUT) }

func autError(w http.ResponseWriter, field, code string) {
	jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "errors": []map[string]string{{"field": field, "code": code}}})
}

func autActor(s *state, w http.ResponseWriter, r *http.Request) (string, bool) {
	s.mu.Lock()
	actor := actorFrom(r, s)
	allowed := actor != "" && (s.roles[actor]["workflow_designer"] || s.roles[actor]["platform_administrator"])
	s.mu.Unlock()
	if actor == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	if !allowed {
		apiError(w, 403, "FORBIDDEN", "workflow authority required", false)
		return "", false
	}
	return actor, true
}

func autListParams(w http.ResponseWriter, r *http.Request) bool {
	q := r.URL.Query()
	if raw := q.Get("page_size"); raw != "" {
		n, err := strconv.Atoi(raw)
		if err != nil || n < 1 || n > 100 {
			autError(w, "/page_size", "OUT_OF_RANGE")
			return false
		}
	}
	if q.Has("page_token") && q.Get("page_token") != "" {
		apiError(w, 422, "INVALID_PAGE_TOKEN", "invalid page token", false)
		return false
	}
	if sortBy := q.Get("sort"); sortBy != "" && sortBy != "workflow_id" && sortBy != "created_at" && sortBy != "-created_at" {
		apiError(w, 422, "INVALID_FILTER", "invalid sort", false)
		return false
	}
	return true
}

func autEnvelope(items any, count int) map[string]any {
	return map[string]any{"items": items, "next_page_token": nil, "total_count": count, "applied_filters": map[string]any{}, "sort": "workflow_id"}
}

func registerAUT(s *state, mux *http.ServeMux) {
	if s.stop != nil {
		go autWorker(s)
	}
	// AUT work-order 14.1, 14.12, 14.24: bounded automation boundary.
	mux.HandleFunc("/api/automation", func(w http.ResponseWriter, r *http.Request) {
		if _, ok := autActor(s, w, r); !ok {
			return
		}
		if r.Method != http.MethodGet {
			requireMethod(w, r, http.MethodGet)
			return
		}
		jsonResponse(w, 200, map[string]any{"root": "automation"})
	})
	mux.HandleFunc("/api/automation/event-types", func(w http.ResponseWriter, r *http.Request) {
		if _, ok := autActor(s, w, r); !ok {
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		jsonResponse(w, 200, map[string]any{"items": []string{"record.created", "record.updated", "record.deleted", "schedule.due"}})
	})
	mux.HandleFunc("/api/automation/", func(w http.ResponseWriter, r *http.Request) { apiError(w, 404, "NOT_FOUND", "route not found", false) })
	mux.HandleFunc("/api/v1/admin/workflows", func(w http.ResponseWriter, r *http.Request) {
		actor, ok := autActor(s, w, r)
		if !ok {
			return
		}
		switch r.Method {
		case http.MethodGet:
			s.mu.Lock()
			items := []autWorkflow{}
			for _, item := range s.workflows {
				if autWorkflowVisibleLocked(s, actor, item) {
					items = append(items, autTriggerProjectionLocked(s, item))
				}
			}
			scope := autListScopeLocked(s, actor, items)
			s.mu.Unlock()
			autListResponse(w, r, dataListRows(items), dataListSpec{Fields: map[string]string{"handle": "string", "active": "boolean", "event_type": "string", "updated_at": "instant"}, Sortable: map[string]bool{"handle": true, "name": true, "updated_at": true}, DefaultSort: "handle", ID: "workflow_id", Scope: scope}, false)

		case http.MethodPost:
			var body map[string]json.RawMessage
			if json.NewDecoder(r.Body).Decode(&body) != nil || body == nil {
				autError(w, "", "INVALID_FORMAT")
				return
			}
			for _, key := range []string{"handle", "name", "trigger", "actions", "run_as"} {
				if len(body[key]) == 0 || string(body[key]) == "null" {
					autError(w, "/"+key, "REQUIRED")
					return
				}
			}
			for key := range body {
				switch key {
				case "handle", "name", "trigger", "actions", "run_as", "conditions", "workflow_id", "active", "active_version", "version", "trigger_status", "created_by", "updated_by", "created_at", "updated_at":
				default:
					autError(w, "/"+key, "INVALID_VALUE")
					return
				}
			}
			var in autWorkflow
			encoded, _ := json.Marshal(body)
			if json.Unmarshal(encoded, &in) != nil {
				autError(w, "", "INVALID_FORMAT")
				return
			}
			field, code := "", "INVALID_VALUE"
			switch {
			case !regexp.MustCompile(`^[a-z0-9_-]{1,64}$`).MatchString(in.Handle):
				field = "/handle"
			case in.Name == "":
				field, code = "/name", "INVALID_VALUE"
			case utf8.RuneCountInString(in.Name) > 120:
				field, code = "/name", "TOO_LONG"
			case in.RunAs == "":
				field, code = "/run_as", "REQUIRED"
			case len(in.Actions) == 0:
				field, code = "/actions", "REQUIRED"
			case len(in.Actions) > 20:
				field, code = "/actions", "TOO_MANY_ITEMS"
			case len(in.Conditions) > 20:
				field, code = "/conditions", "TOO_MANY_ITEMS"
			case in.Trigger.EventType == "":
				field, code = "/trigger/event_type", "REQUIRED"
			}
			if field != "" {
				autError(w, field, code)
				return
			}
			if in.Trigger.EventType != "schedule.due" && in.Trigger.EventType != "record.created" && in.Trigger.EventType != "record.updated" && in.Trigger.EventType != "record.deleted" {
				autError(w, "/trigger/event_type", "INVALID_VALUE")
				return
			}
			if in.Trigger.EventType == "schedule.due" && len(in.Trigger.Schedule) == 0 {
				autError(w, "/trigger/schedule", "REQUIRED")
				return
			}
			if field, code := autConditionValidationError(in.Conditions); field != "" {
				autError(w, field, code)
				return
			}
			s.mu.Lock()
			if field, code := autWriteValidationLocked(s, in, actor, false); field != "" {
				s.mu.Unlock()
				autError(w, field, code)
				return
			}
			for _, existing := range s.workflows {
				if existing.Handle == in.Handle {
					s.mu.Unlock()
					autError(w, "/handle", "DUPLICATE")
					return
				}
			}
			id, err := newSessionToken()
			if err != nil {
				s.mu.Unlock()
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identifier unavailable", true)
				return
			}
			triggerID, err := newSessionToken()
			if err != nil {
				s.mu.Unlock()
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identifier unavailable", true)
				return
			}
			now := autNow().Format(time.RFC3339)
			in.ID, in.Trigger.ID, in.TriggerID, in.Version = id, triggerID, triggerID, 1
			var triggerFields map[string]json.RawMessage
			json.Unmarshal(body["trigger"], &triggerFields)
			if _, supplied := triggerFields["enabled"]; !supplied {
				in.Trigger.Enabled = true
			}
			in.Active, in.ActiveVersion, in.TriggerStatus = false, nil, "RESOLVED"
			in.CreatedAt, in.UpdatedAt, in.CreatedBy, in.UpdatedBy = now, now, actor, actor
			if in.Conditions == nil {
				in.Conditions = []map[string]any{}
			}
			if field := autInvocationCycleLocked(s, in, false); field != "" {
				s.mu.Unlock()
				autError(w, field, "CONFLICT")
				return
			}
			s.workflows[id] = in
			s.recordLocked(actor, id, "workflow.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "workflow", "handle": in.Handle, "before_values": "{}", "after_values": autAuditDefinition(in)}))
			s.mu.Unlock()
			jsonResponse(w, 201, in)
		default:
			w.Header().Set("Allow", "GET, POST")
			apiError(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		}
	})
	mux.HandleFunc("/api/v1/admin/workflows/", func(w http.ResponseWriter, r *http.Request) {
		actor, ok := autActor(s, w, r)
		if !ok {
			return
		}
		rest := strings.TrimPrefix(r.URL.Path, "/api/v1/admin/workflows/")
		id, action := rest, ""
		if n := strings.IndexByte(rest, '/'); n >= 0 {
			id, action = rest[:n], rest[n+1:]
		}
		if id == "" || strings.Contains(action, "/") {
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			return
		}
		s.mu.Lock()
		item, exists := s.workflows[id]
		item = autTriggerProjectionLocked(s, item)
		beforeAudit := autAuditDefinition(item)
		if !exists {
			s.mu.Unlock()
			apiError(w, 404, "NOT_FOUND", "workflow not found", false)
			return
		}
		if !autWorkflowVisibleLocked(s, actor, item) {
			s.mu.Unlock()
			apiError(w, 403, "FORBIDDEN", "workflow authority required", false)
			return
		}
		if action == "" && r.Method == http.MethodGet {
			s.mu.Unlock()
			jsonResponse(w, 200, item)
			return
		}
		if action == "test" && r.Method == http.MethodPost {
			s.mu.Unlock()
			autTestWorkflow(s, w, r, item, actor)
			return
		}
		if (action == "" && r.Method == http.MethodPatch) || ((action == "activate" || action == "deactivate") && r.Method == http.MethodPost) {
			if !cmpIfMatch(w, r, item.Version) {
				s.mu.Unlock()
				return
			}
		}
		if action == "" && r.Method == http.MethodPatch {
			// Decode into a detached definition: JSON may reuse slice/map elements.
			detached, _ := json.Marshal(item)
			item = autWorkflow{}
			_ = json.Unmarshal(detached, &item)
			var patch map[string]json.RawMessage
			if json.NewDecoder(r.Body).Decode(&patch) != nil || patch == nil {
				s.mu.Unlock()
				autError(w, "", "INVALID_FORMAT")
				return
			}
			for key, raw := range patch {
				var target any
				switch key {
				case "name":
					target = &item.Name
				case "handle":
					target = &item.Handle
				case "trigger":
					item.Trigger = autTrigger{Enabled: true}
					target = &item.Trigger
				case "actions":
					item.Actions = nil
					target = &item.Actions
				case "conditions":
					item.Conditions = nil
					target = &item.Conditions
				case "run_as":
					target = &item.RunAs
				case "workflow_id", "active", "active_version", "version", "trigger_status", "created_by", "updated_by", "created_at", "updated_at":
					continue
				default:
					s.mu.Unlock()
					autError(w, "/"+key, "INVALID_VALUE")
					return
				}
				if string(raw) == "null" || json.Unmarshal(raw, target) != nil {
					s.mu.Unlock()
					autError(w, "/"+key, "INVALID_FORMAT")
					return
				}
			}
			if field, code := autConditionValidationError(item.Conditions); field != "" {
				s.mu.Unlock()
				autError(w, field, code)
				return
			}
			field, code := "", "INVALID_VALUE"
			switch {
			case !regexp.MustCompile(`^[a-z0-9_-]{1,64}$`).MatchString(item.Handle):
				field = "/handle"
			case item.Name == "":
				field, code = "/name", "INVALID_VALUE"
			case utf8.RuneCountInString(item.Name) > 120:
				field, code = "/name", "TOO_LONG"
			case len(item.Actions) < 1:
				field, code = "/actions", "REQUIRED"
			case len(item.Actions) > 20:
				field, code = "/actions", "TOO_MANY_ITEMS"
			case len(item.Conditions) > 20:
				field, code = "/conditions", "TOO_MANY_ITEMS"
			case item.RunAs == "":
				field, code = "/run_as", "REQUIRED"
			case item.Trigger.EventType != "schedule.due" && item.Trigger.EventType != "record.created" && item.Trigger.EventType != "record.updated" && item.Trigger.EventType != "record.deleted":
				field = "/trigger/event_type"
			case item.Trigger.EventType == "schedule.due" && len(item.Trigger.Schedule) == 0:
				field = "/trigger/schedule"
			}
			if field != "" {
				s.mu.Unlock()
				autError(w, field, code)
				return
			}
			previous := autTriggerProjectionLocked(s, s.workflows[id])
			comparable, disabled := item, previous
			comparable.Trigger.ID = previous.Trigger.ID
			disabled.Trigger.Enabled = false
			allowUnresolvedDisable := previous.TriggerStatus == "UNRESOLVABLE" && reflect.DeepEqual(comparable, disabled)
			if previous.Active && !previous.Trigger.Enabled && item.Trigger.Enabled {
				candidate := previous
				candidate.Trigger.Enabled = true
				if selected, ok := autSelectedLocked(s, candidate); ok {
					if field := autInvocationCycleLocked(s, selected, true); field != "" { s.mu.Unlock(); autError(w, field, "CONFLICT"); return }
				}
			}
			if field, code := autWriteValidationLocked(s, item, actor, allowUnresolvedDisable); field != "" {
				s.mu.Unlock()
				autError(w, field, code)
				return
			}
			for otherID, other := range s.workflows {
				if otherID != id && other.Handle == item.Handle {
					s.mu.Unlock()
					autError(w, "/handle", "DUPLICATE")
					return
				}
			}
			// A trigger replacement retains its server-owned identity.
			item.Trigger.ID = s.workflows[id].Trigger.ID
			item.Version++
		} else if action == "activate" && r.Method == http.MethodPost {
			runAs, active := autRunAsLocked(s, item.RunAs)
			if !active || (runAs != actor && !s.roles[actor]["platform_administrator"]) {
				s.mu.Unlock()
				autError(w, "/run_as", "INVALID_VALUE")
				return
			}
			if field := autScheduleError(item.Trigger); field != "" {
				s.mu.Unlock()
				autError(w, field, autScheduleValidationCode(item.Trigger, field))
				return
			}
			if field := autInvocationCycleLocked(s, item, true); field != "" {
				s.mu.Unlock()
				autError(w, field, "CONFLICT")
				return
			}
			autSelectLocked(s, item)
			item.Active = true
			selected := item.Version
			item.ActiveVersion = &selected
			item.Version++
		} else if action == "deactivate" && r.Method == http.MethodPost {
			item.Active = false
			item.ActiveVersion = nil
			item.Version++
		} else {
			s.mu.Unlock()
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			return
		}
		if action == "" {
			if field := autInvocationCycleLocked(s, item, false); field != "" {
				s.mu.Unlock()
				autError(w, field, "CONFLICT")
				return
			}
		}
		item.UpdatedBy, item.UpdatedAt = actor, autNow().Format(time.RFC3339)
		s.workflows[id] = item
		s.recordLocked(actor, id, "workflow.updated", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "workflow", "version": strconv.Itoa(item.Version), "before_values": beforeAudit, "after_values": autAuditDefinition(item)}))
		s.mu.Unlock()
		jsonResponse(w, 200, item)
	})
	mux.HandleFunc("/api/v1/admin/workflow-executions", func(w http.ResponseWriter, r *http.Request) {
		actor, ok := autActor(s, w, r)
		if !ok {
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		items := []autExecution{}
		for _, item := range s.executions {
			if autExecutionVisibleLocked(s, actor, item) {
				items = append(items, item)
			}
		}
		scope := autListScopeLocked(s, actor, items)
		s.mu.Unlock()
		autListResponse(w, r, dataListRows(items), dataListSpec{Fields: map[string]string{"workflow_id": "string", "result": "string", "started_at": "instant"}, Sortable: map[string]bool{"started_at": true}, DefaultSort: "-started_at", ID: "execution_id", Scope: scope}, true)
	})
	mux.HandleFunc("/api/v1/admin/workflow-executions/", func(w http.ResponseWriter, r *http.Request) {
		actor, ok := autActor(s, w, r)
		if !ok {
			return
		}
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/admin/workflow-executions/")
		s.mu.Lock()
		defer s.mu.Unlock()
		for _, item := range s.executions {
			if item.ID == id {
				if !autExecutionVisibleLocked(s, actor, item) {
					apiError(w, 403, "FORBIDDEN", "execution authority required", false)
					return
				}
				jsonResponse(w, 200, item)
				return
			}
		}
		apiError(w, 404, "NOT_FOUND", "execution not found", false)
	})
}

var autProcessStarted = time.Now()

func autNow() time.Time {
	if raw := os.Getenv("BENCHMARK_NOW"); raw != "" {
		if now, err := time.Parse(time.RFC3339, raw); err == nil {
			return now.Add(time.Since(autProcessStarted)).UTC()
		}
	}
	return time.Now().UTC()
}

// AUT 14.3-14.13: dry runs evaluate a caller-bound synthetic event, never actions.
func autTestWorkflow(s *state, w http.ResponseWriter, r *http.Request, item autWorkflow, actor string) {
	var body map[string]any
	if json.NewDecoder(r.Body).Decode(&body) != nil || body == nil {
		autError(w, "", "INVALID_FORMAT")
		return
	}
	now := autNow()
	ctx := map[string]any{"now": now, "event.occurred_at": now}
	if item.Trigger.EventType == "schedule.due" {
		if len(body) != 0 {
			autError(w, "/event", "INVALID_VALUE")
			return
		}
	} else {
		for key := range body {
			if key != "event" { autError(w, "/"+autPointer(key), "INVALID_VALUE"); return }
		}
		event, ok := body["event"].(map[string]any)
		if len(body) != 1 || !ok {
			autError(w, "/event", "REQUIRED")
			return
		}
		record, ok := event["record"].(map[string]any)
		resource, resourceOK := event["resource_id"].(string)
		expected := map[string]string{"record.created": "CREATED", "record.updated": "UPDATED", "record.deleted": "DELETED"}[item.Trigger.EventType]
		if event["change_kind"] != expected { autError(w, "/event/change_kind", "INVALID_VALUE"); return }
		if len(event) != 3 || !resourceOK || resource == "" || !ok {
			autError(w, "/event", "INVALID_VALUE")
			return
		}
		// Only the server assigns event actor, module and occurrence time.
		ctx["event.actor"], ctx["event.resource_type"], ctx["event.resource_id"], ctx["event.change_kind"] = actor, item.Trigger.Module, resource, expected
		s.mu.Lock()
		var module *cmpModule
		for _, m := range s.modules {
			if m.Handle == item.Trigger.Module && (s.namespaces[m.NamespaceID].Slug == item.Trigger.Namespace || m.NamespaceID == item.Trigger.Namespace) {
				copy := m
				module = &copy
				break
			}
		}
		s.mu.Unlock()
		if module != nil {
			known := map[string]map[string]any{}
			for _, field := range module.Fields {
				handle, _ := field["handle"].(string)
				known[handle] = field
			}
			for handle, value := range record {
				f, exists := known[handle]
				active, hasActive := f["active"].(bool)
				multiple, _ := f["multi"].(bool)
				multiple = multiple || f["multi_value"] == true || f["multi_valued"] == true
				kind, _ := f["type"].(string)
				if exists && hasActive && !active {
					autError(w, "/event/record/"+autPointer(handle), "INACTIVE_VALUE")
					return
				}
				if !exists || multiple || kind == "FILE" {
					autError(w, "/event/record/"+handle, "INVALID_VALUE")
					return
				}
				if value != nil {
					valid := true
					switch kind {
					case "INTEGER":
						n, ok := value.(float64)
						valid = ok && math.Trunc(n) == n
					case "DECIMAL":
						_, valid = value.(float64)
					case "BOOLEAN":
						_, valid = value.(bool)
					default:
						_, valid = value.(string)
					}
					if !valid {
						autError(w, "/event/record/"+handle, "INVALID_FORMAT")
						return
					}
					if kind == "DATETIME" || kind == "DATE" {
						raw, _ := value.(string)
						parsed, err := time.Parse(time.RFC3339, raw)
						if kind == "DATE" {
							parsed, err = time.Parse("2006-01-02", raw)
						}
						if err != nil {
							autError(w, "/event/record/"+handle, "INVALID_FORMAT")
							return
						}
						value = parsed
					}
				}
				ctx["record."+handle] = value
			}
		} else {
			for handle, value := range record {
				ctx["record."+handle] = value
			}
		}
	}
	conditions := []map[string]any{}
	wouldRun := true
	for i, c := range item.Conditions {
		holds, reason := autCondition(c, ctx)
		entry := map[string]any{"position": i, "holds": holds, "reason": nil}
		if reason != "" {
			entry["reason"] = reason
		}
		conditions = append(conditions, entry)
		wouldRun = wouldRun && holds
	}
	actions := []map[string]any{}
	if wouldRun {
		for i, a := range item.Actions {
			actions = append(actions, map[string]any{"position": i, "kind": a["kind"]})
		}
	}
	jsonResponse(w, 200, map[string]any{"conditions": conditions, "would_run": wouldRun, "actions": actions})
}

func autCondition(c map[string]any, ctx map[string]any) (bool, string) {
	left, reason := autExpression(c["left"], ctx)
	if reason != "" {
		return false, reason
	}
	op, _ := c["operator"].(string)
	if op == "IS_SET" {
		return left != nil, ""
	}
	if op == "IS_NOT_SET" {
		return left == nil, ""
	}
	if left == nil {
		return false, "NULL_VALUE"
	}
	if op == "IN" {
		list, ok := c["right"].([]any)
		if !ok || len(list) < 1 || len(list) > 20 {
			return false, "TYPE_MISMATCH"
		}
		found := false
		for _, expr := range list {
			right, reason := autExpression(expr, ctx)
			if reason != "" {
				return false, reason
			}
			if right == nil {
				return false, "NULL_VALUE"
			}
			if reflect.TypeOf(left) != reflect.TypeOf(right) {
				return false, "TYPE_MISMATCH"
			}
			found = found || autEqual(left, right)
		}
		return found, ""
	}
	right, reason := autExpression(c["right"], ctx)
	if reason != "" {
		return false, reason
	}
	if right == nil {
		return false, "NULL_VALUE"
	}
	if reflect.TypeOf(left) != reflect.TypeOf(right) {
		return false, "TYPE_MISMATCH"
	}
	switch op {
	case "EQ":
		return autEqual(left, right), ""
	case "NEQ":
		return !autEqual(left, right), ""
	case "CONTAINS":
		a, ok := left.(string)
		b, ok2 := right.(string)
		if !ok || !ok2 {
			return false, "TYPE_MISMATCH"
		}
		return strings.Contains(a, b), ""
	case "LT", "LTE", "GT", "GTE":
		cmp := 0
		switch a := left.(type) {
		case float64:
			b := right.(float64)
			if a < b {
				cmp = -1
			} else if a > b {
				cmp = 1
			}
		case time.Time:
			b := right.(time.Time)
			if a.Before(b) {
				cmp = -1
			} else if a.After(b) {
				cmp = 1
			}
		default:
			return false, "TYPE_MISMATCH"
		}
		switch op {
		case "LT":
			return cmp < 0, ""
		case "LTE":
			return cmp <= 0, ""
		case "GT":
			return cmp > 0, ""
		default:
			return cmp >= 0, ""
		}
	}
	return false, "TYPE_MISMATCH"
}

type autExprParser struct {
	text   string
	at     int
	ctx    map[string]any
	depth  int
	syntax bool
 dynamic bool
}

func autExpression(raw any, ctx map[string]any) (any, string) {
	expr, ok := raw.(string)
	if !ok {
		return nil, "TYPE_MISMATCH"
	}
	if utf8.RuneCountInString(expr) > 2000 {
		return nil, "SIZE_LIMIT"
	}
	p := autExprParser{text: expr, ctx: ctx}
	value, reason := p.expression()
	p.space()
	if reason != "" {
		return nil, reason
	}
	if p.at != len(expr) {
		return nil, "TYPE_MISMATCH"
	}
	return value, ""
}
func (p *autExprParser) space() {
	for p.at < len(p.text) && strings.ContainsRune(" \t\r\n", rune(p.text[p.at])) {
		p.at++
	}
}
func (p *autExprParser) expression() (any, string) {
	p.depth++
	defer func() { p.depth-- }()
	if p.depth > 200 {
		return nil, "TIME_LIMIT"
	}
	left, reason := p.operand()
	if reason != "" {
		return nil, reason
	}
	for {
		p.space()
		if p.at >= len(p.text) || (p.text[p.at] != '+' && p.text[p.at] != '-') {
			return left, ""
		}
		op := p.text[p.at]
		p.at++
		right, reason := p.operand()
		if reason != "" {
			return nil, reason
		}
		if p.syntax {
			left = nil
			continue
		}
		if left == nil || right == nil {
			return nil, "NULL_VALUE"
		}
		switch a := left.(type) {
		case float64:
			b, ok := right.(float64)
			if !ok {
				return nil, "TYPE_MISMATCH"
			}
			if op == '+' {
				left = a + b
			} else {
				left = a - b
			}
			if math.IsInf(left.(float64), 0) || math.IsNaN(left.(float64)) {
				return nil, "TYPE_MISMATCH"
			}
		case string:
			b, ok := right.(string)
			if !ok || op != '+' {
				return nil, "TYPE_MISMATCH"
			}
			left = a + b
			if utf8.RuneCountInString(left.(string)) > 65536 {
				return nil, "SIZE_LIMIT"
			}
		default:
			return nil, "TYPE_MISMATCH"
		}
	}
}
func (p *autExprParser) operand() (any, string) {
	p.space()
	if p.at == len(p.text) {
		return nil, "TYPE_MISMATCH"
	}
	start := p.at
	if p.text[p.at] == '(' {
		p.at++
		v, r := p.expression()
		p.space()
		if r != "" {
			return nil, r
		}
		if p.at == len(p.text) || p.text[p.at] != ')' {
			return nil, "TYPE_MISMATCH"
		}
		p.at++
		return v, ""
	}
	if p.text[p.at] == '"' {
		p.at++
		var b strings.Builder
		for p.at < len(p.text) {
			c := p.text[p.at]
			p.at++
			if c == '"' {
				return b.String(), ""
			}
			if c == '\\' {
				if p.at == len(p.text) || (p.text[p.at] != '\\' && p.text[p.at] != '"') {
					return nil, "TYPE_MISMATCH"
				}
				c = p.text[p.at]
				p.at++
			}
			b.WriteByte(c)
		}
		return nil, "TYPE_MISMATCH"
	}
	if (p.text[p.at] >= '0' && p.text[p.at] <= '9') || p.text[p.at] == '-' {
		if p.text[p.at] == '-' {
			p.at++
			if p.at == len(p.text) || p.text[p.at] < '0' || p.text[p.at] > '9' {
				return nil, "TYPE_MISMATCH"
			}
		}
		for p.at < len(p.text) && p.text[p.at] >= '0' && p.text[p.at] <= '9' {
			p.at++
		}
		if p.at < len(p.text) && p.text[p.at] == '.' {
			p.at++
			fraction := p.at
			for p.at < len(p.text) && p.text[p.at] >= '0' && p.text[p.at] <= '9' {
				p.at++
			}
			if fraction == p.at {
				return nil, "TYPE_MISMATCH"
			}
		}
		n, err := strconv.ParseFloat(p.text[start:p.at], 64)
		if err != nil || math.IsInf(n, 0) || math.IsNaN(n) {
			return nil, "TYPE_MISMATCH"
		}
		return n, ""
	}
	for p.at < len(p.text) {
		c := p.text[p.at]
		if !((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '_' || c == '.') {
			break
		}
		p.at++
	}
	if start == p.at {
		return nil, "TYPE_MISMATCH"
	}
	name := p.text[start:p.at]
	p.space()
	if p.at < len(p.text) && p.text[p.at] == '(' {
		p.at++
		args := []any{}
		p.space()
		if p.at < len(p.text) && p.text[p.at] != ')' {
			for {
				v, r := p.expression()
				if r != "" {
					return nil, r
				}
				args = append(args, v)
				p.space()
				if p.at == len(p.text) {
					return nil, "TYPE_MISMATCH"
				}
				if p.text[p.at] == ')' {
					break
				}
				if p.text[p.at] != ',' {
					return nil, "TYPE_MISMATCH"
				}
				p.at++
			}
		}
		if p.at == len(p.text) || p.text[p.at] != ')' {
			return nil, "TYPE_MISMATCH"
		}
		p.at++
		if p.syntax {
			switch name {
			case "lower", "upper", "instant":
				if len(args) != 1 {
					return nil, "TYPE_MISMATCH"
				}
			case "add_seconds", "coalesce":
				if len(args) != 2 {
					return nil, "TYPE_MISMATCH"
				}
			case "concat":
				if len(args) < 1 {
					return nil, "TYPE_MISMATCH"
				}
			default:
				return nil, "TYPE_MISMATCH"
			}
			return nil, ""
		}
		return autExprFunction(name, args)
	}
	switch name {
	case "true":
		return true, ""
	case "false":
		return false, ""
	case "null":
		return nil, ""
	case "now", "event.resource_type", "event.resource_id", "event.change_kind", "event.actor", "event.occurred_at":
		p.dynamic = true
		return p.ctx[name], ""
	}
	if strings.HasPrefix(name, "record.") && len(name) > 7 && !strings.Contains(name[7:], ".") {
		p.dynamic = true
		return p.ctx[name], ""
	}
	return nil, "TYPE_MISMATCH"
}
func autExprFunction(name string, args []any) (any, string) {
	if name == "concat" {
		if len(args) == 0 {
			return nil, "TYPE_MISMATCH"
		}
		var b strings.Builder
		for _, v := range args {
			switch x := v.(type) {
			case nil:
			case time.Time:
				b.WriteString(x.UTC().Format(time.RFC3339Nano))
			case float64:
				if x == 0 {
					b.WriteString("0")
				} else {
					b.WriteString(strconv.FormatFloat(x, 'f', -1, 64))
				}
			default:
				b.WriteString(fmt.Sprint(x))
			}
		}
		if utf8.RuneCountInString(b.String()) > 65536 {
			return nil, "SIZE_LIMIT"
		}
		return b.String(), ""
	}
	if name == "coalesce" {
		if len(args) != 2 {
			return nil, "TYPE_MISMATCH"
		}
		if args[0] == nil {
			return args[1], ""
		}
		if args[1] != nil && reflect.TypeOf(args[0]) != reflect.TypeOf(args[1]) {
			return nil, "TYPE_MISMATCH"
		}
		return args[0], ""
	}
	for _, v := range args {
		if v == nil {
			return nil, "NULL_VALUE"
		}
	}
	switch name {
	case "lower", "upper":
		if len(args) != 1 {
			return nil, "TYPE_MISMATCH"
		}
		v, ok := args[0].(string)
		if !ok {
			return nil, "TYPE_MISMATCH"
		}
		v = strings.Map(func(r rune) rune {
			if name == "lower" && r >= 'A' && r <= 'Z' {
				return r + 32
			}
			if name == "upper" && r >= 'a' && r <= 'z' {
				return r - 32
			}
			return r
		}, v)
		return v, ""
	case "instant":
		if len(args) != 1 {
			return nil, "TYPE_MISMATCH"
		}
		v, ok := args[0].(string)
		if !ok {
			return nil, "TYPE_MISMATCH"
		}
		instant, err := time.Parse(time.RFC3339Nano, v)
		if err != nil {
			return nil, "INVALID_INSTANT"
		}
		return instant, ""
	case "add_seconds":
		if len(args) != 2 {
			return nil, "TYPE_MISMATCH"
		}
		instant, ok := args[0].(time.Time)
		seconds, ok2 := args[1].(float64)
		if !ok || !ok2 || math.Trunc(seconds) != seconds || math.Abs(seconds) > 3155760000 {
			return nil, "TYPE_MISMATCH"
		}
		return instant.Add(time.Duration(seconds) * time.Second), ""
	}
	return nil, "TYPE_MISMATCH"
}

func autEqual(left, right any) bool {
	if a, ok := left.(time.Time); ok {
		b, ok := right.(time.Time)
		return ok && a.Equal(b)
	}
	return reflect.DeepEqual(left, right)
}

func autConditionDefinitions(conditions []map[string]any) string {
	for i, c := range conditions {
		base := fmt.Sprintf("/conditions/%d", i)
		if !autExpressionSyntax(c["left"]) {
			return base + "/left"
		}
		op, _ := c["operator"].(string)
		switch op {
		case "IS_SET", "IS_NOT_SET":
			if _, exists := c["right"]; exists {
				return base + "/right"
			}
		case "IN":
			list, ok := c["right"].([]any)
			if !ok || len(list) < 1 || len(list) > 20 {
				return base + "/right"
			}
			for j, e := range list {
				if !autExpressionSyntax(e) {
					return fmt.Sprintf("%s/right/%d", base, j)
				}
			}
		case "EQ", "NEQ", "LT", "LTE", "GT", "GTE", "CONTAINS":
			if !autExpressionSyntax(c["right"]) {
				return base + "/right"
			}
		default:
			return base + "/operator"
		}
	}
	return ""
}
func autExpressionSyntax(raw any) bool {
	text, ok := raw.(string)
	if !ok || utf8.RuneCountInString(text) > 2000 {
		return false
	}
	p := autExprParser{text: text, ctx: map[string]any{}, syntax: true}
	_, reason := p.expression()
	p.space()
	return reason == "" && p.at == len(text)
}

func autAuditDefinition(item autWorkflow) string {
 return sysAuditSnapshot(map[string]any{"workflow_id": item.ID, "handle": item.Handle, "name": item.Name, "version": item.Version, "active": item.Active, "active_version": item.ActiveVersion, "trigger_id": item.TriggerID, "trigger_status": item.TriggerStatus})
}
