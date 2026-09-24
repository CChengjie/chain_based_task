package main

import (
	"encoding/json"
	"net/http"
	"net/url"
	"os"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"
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
			return "BENCHMARK_NOW"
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
	ID         string `json:"execution_id"`
	WorkflowID string `json:"workflow_id"`
	Result     string `json:"result"`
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
			if !autListParams(w, r) {
				return
			}
			s.mu.Lock()
			items := make([]autWorkflow, 0, len(s.workflows))
			for _, item := range s.workflows {
				items = append(items, item)
			}
			s.mu.Unlock()
			sort.Slice(items, func(i, j int) bool { return items[i].ID < items[j].ID })
			jsonResponse(w, 200, autEnvelope(items, len(items)))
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
			if !regexp.MustCompile(`^[a-z0-9_-]{1,64}$`).MatchString(in.Handle) || in.Name == "" || in.RunAs == "" || len(in.Actions) == 0 || len(in.Actions) > 20 || in.Trigger.EventType == "" {
				autError(w, "/handle", "INVALID_VALUE")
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
			s.mu.Lock()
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
			in.ID, in.Trigger.ID, in.TriggerID, in.Trigger.Enabled, in.Version = id, triggerID, triggerID, true, 1
			in.Active, in.ActiveVersion, in.TriggerStatus = false, nil, "RESOLVED"
			in.CreatedAt, in.UpdatedAt, in.CreatedBy, in.UpdatedBy = now, now, actor, actor
			if in.Conditions == nil {
				in.Conditions = []map[string]any{}
			}
			s.workflows[id] = in
			s.recordLocked(actor, id, "workflow.created", map[string]string{"handle": in.Handle})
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
		if !exists {
			s.mu.Unlock()
			apiError(w, 404, "NOT_FOUND", "workflow not found", false)
			return
		}
		if action == "" && r.Method == http.MethodGet {
			s.mu.Unlock()
			jsonResponse(w, 200, item)
			return
		}
		if action == "test" && r.Method == http.MethodPost {
			s.mu.Unlock()
			conditions := make([]map[string]any, 0, len(item.Conditions))
			for i := range item.Conditions {
				conditions = append(conditions, map[string]any{"position": i, "holds": true})
			}
			actions := make([]map[string]any, 0, len(item.Actions))
			for i, a := range item.Actions {
				actions = append(actions, map[string]any{"position": i, "kind": a["kind"]})
			}
			jsonResponse(w, 200, map[string]any{"conditions": conditions, "would_run": len(conditions) == 0, "actions": actions})
			return
		}
		if action == "" && r.Method == http.MethodPatch {
			var patch map[string]json.RawMessage
			if json.NewDecoder(r.Body).Decode(&patch) != nil || patch == nil {
				s.mu.Unlock()
				autError(w, "", "INVALID_FORMAT")
				return
			}
			for key := range patch {
				if key != "name" && key != "handle" && key != "trigger" && key != "actions" && key != "conditions" && key != "run_as" {
					s.mu.Unlock()
					autError(w, "/"+key, "INVALID_VALUE")
					return
				}
			}
			if raw := patch["name"]; raw != nil {
				if json.Unmarshal(raw, &item.Name) != nil || item.Name == "" {
					s.mu.Unlock()
					autError(w, "/name", "INVALID_VALUE")
					return
				}
			}
			item.Version++
		} else if action == "activate" && r.Method == http.MethodPost {
			item.Active = true
			item.Version++
			selected := item.Version
			item.ActiveVersion = &selected
		} else if action == "deactivate" && r.Method == http.MethodPost {
			item.Active = false
			item.ActiveVersion = nil
			item.Version++
		} else {
			s.mu.Unlock()
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			return
		}
		item.UpdatedBy, item.UpdatedAt = actor, autNow().Format(time.RFC3339)
		s.workflows[id] = item
		s.recordLocked(actor, id, "workflow.updated", map[string]string{"version": strconv.Itoa(item.Version)})
		s.mu.Unlock()
		jsonResponse(w, 200, item)
	})
	mux.HandleFunc("/api/v1/admin/workflow-executions", func(w http.ResponseWriter, r *http.Request) {
		if _, ok := autActor(s, w, r); !ok {
			return
		}
		if !requireMethod(w, r, http.MethodGet) || !autListParams(w, r) {
			return
		}
		s.mu.Lock()
		items := append([]autExecution{}, s.executions...)
		s.mu.Unlock()
		jsonResponse(w, 200, autEnvelope(items, len(items)))
	})
	mux.HandleFunc("/api/v1/admin/workflow-executions/", func(w http.ResponseWriter, r *http.Request) {
		if _, ok := autActor(s, w, r); !ok {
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
				jsonResponse(w, 200, item)
				return
			}
		}
		apiError(w, 404, "NOT_FOUND", "execution not found", false)
	})
}

func autNow() time.Time {
	if raw := os.Getenv("BENCHMARK_NOW"); raw != "" {
		if now, err := time.Parse(time.RFC3339, raw); err == nil {
			return now
		}
	}
	return time.Now().UTC()
}
