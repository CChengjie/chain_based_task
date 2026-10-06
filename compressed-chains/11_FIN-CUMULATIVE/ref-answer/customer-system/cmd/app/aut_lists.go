package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"sort"
	"strings"
)

func autWorkflowVisibleLocked(s *state, actor string, item autWorkflow) bool {
	return s.roles[actor]["platform_administrator"] || s.users[actor].ActorType == "platform_administrator" || item.CreatedBy == actor || item.CreatedBy == s.users[actor].ID
}
func autExecutionVisibleLocked(s *state, actor string, item autExecution) bool {
	if s.roles[actor]["platform_administrator"] || s.users[actor].ActorType == "platform_administrator" {
		return true
	}
	workflow, exists := s.workflows[item.WorkflowID]
	if !exists || !autWorkflowVisibleLocked(s, actor, workflow) {
		return false
	}
	if item.ResourceID == nil {
		return true
	}
	// The additional scope check uses today's source record, never an authority
	// implied by the ability to administer a workflow.
	for moduleID, records := range s.records {
		record, exists := records[*item.ResourceID]
		if !exists {
			continue
		}
		module := s.modules[moduleID]
		if item.ResourceType != nil && module.Handle != *item.ResourceType {
			continue
		}
		return autReadScopeLocked(s, actor, autDomainEvent{Namespace: s.namespaces[module.NamespaceID].Slug, Module: module.Handle, ResourceID: record.ID, Values: record.Values, CreatedBy: record.CreatedBy})
	}
	return false
}
func autListScopeLocked(s *state, actor string, items any) string {
	// Bind opaque paging to the actual caller, current memberships and visible
	// identifiers, so a cached page cannot revive a newly hidden resource.
	rows := dataListRows(items)
	ids := []string{}
	for _, row := range rows {
		if id, ok := row["execution_id"].(string); ok {
			ids = append(ids, id)
		} else if id, ok := row["workflow_id"].(string); ok {
			ids = append(ids, id)
		}
	}
	sort.Strings(ids)
	raw, _ := json.Marshal(map[string]any{"actor": actor, "roles": s.roles[actor], "department_codes": s.users[actor].DepartmentCodes, "district_codes": s.users[actor].DistrictCodes, "visible_ids": ids})
	return string(raw)
}

type autListWriter struct {
	header http.Header
	body   bytes.Buffer
	status int
}

func (w *autListWriter) Header() http.Header    { return w.header }
func (w *autListWriter) WriteHeader(status int) { w.status = status }
func (w *autListWriter) Write(body []byte) (int, error) {
	if w.status == 0 {
		w.status = 200
	}
	return w.body.Write(body)
}

// AUT 14.14-14.23 uses the inherited exact filter parser and opaque pagination,
// while preserving AUT's sort-array and parameter-error representation.
func autListResponse(w http.ResponseWriter, r *http.Request, rows []map[string]any, spec dataListSpec, executions bool) {
	copy := r.Clone(r.Context())
	uri := *r.URL
	copy.URL = &uri
	query := uri.Query()
	// The existing public diagnostic selector is a supported equality shorthand;
	// its effect is identical to filter=workflow_id:eq:<id>.
	if executions && query.Has("workflow_id") {
		query.Add("filter", "workflow_id:eq:"+strings.ReplaceAll(strings.ReplaceAll(query.Get("workflow_id"), "\\", "\\\\"), ",", "\\,"))
	}
	copy.URL.RawQuery = query.Encode()
	if !executions {
		for _, row := range rows {
			if trigger, ok := row["trigger"].(map[string]any); ok {
				row["event_type"] = trigger["event_type"]
			}
		}
	}
	buffered := &autListWriter{header: http.Header{}}
	dataListResponse(buffered, copy, rows, spec)
	var body map[string]any
	if json.Unmarshal(buffered.body.Bytes(), &body) != nil {
		apiError(w, 500, "INTERNAL_ERROR", "list response unavailable", false)
		return
	}
	if order, ok := body["sort"].(string); ok {
		body["sort"] = strings.Split(order, ",")
	}
	if body["error"] == "INVALID_PAGE_TOKEN" {
		buffered.status = 422
	}
	if buffered.status == 422 {
		if errors, ok := body["errors"].([]any); ok && len(errors) > 0 {
			if entry, ok := errors[0].(map[string]any); ok {
				if parameter, ok := entry["field"].(string); ok && strings.HasPrefix(parameter, "?") {
					body["parameter"] = parameter
					if parameter == "?page_size" {
						entry["field"] = ""
					}
				}
			}
		}
	}
	// event_type is a filter projection, not an extra workflow representation field.
	if !executions {
		if items, ok := body["items"].([]any); ok {
			for _, item := range items {
				if row, ok := item.(map[string]any); ok {
					delete(row, "event_type")
				}
			}
		}
	}
	jsonResponse(w, buffered.status, body)
}
