package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"strconv"
	"strings"
	"sync"
	"time"
)

type workflowRecord struct {
	ID, Status, Handle, Name, Trigger, RunAs string
	Executions                               int
	Version                                  int
	ActiveVersion                            *int             `json:"active_version,omitempty"`
	Actions                                  []map[string]any `json:"actions,omitempty"`
	Conditions                               []map[string]any `json:"conditions,omitempty"`
}
type executionRecord struct {
	ID, WorkflowID, Result, StartedAt, EndedAt, Error string
	TokenAcquisition                                  string `json:"token_acquisition,omitempty"`
}

var autHTTPClient = &http.Client{Timeout: 5 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
var workflowTokens = struct {
	sync.Mutex
	key, token string
	expiresAt  time.Time
}{}

func autRunID() string {
	if v := os.Getenv("CUSTOMER_MOCK_RUN_ID"); v != "" {
		return v
	}
	if v := os.Getenv("BENCHMARK_RUN_ID"); v != "" {
		return v
	}
	return "city311-local"
}
func autToken() string {
	if v := os.Getenv("WORKFLOW_API_TOKEN"); v != "" {
		return v
	}
	if v := os.Getenv("CIVICWORKS_API_TOKEN"); v != "" {
		return v
	}
	return "mock-consumer-token"
}
func mailToken() string {
	if v := os.Getenv("MAIL_API_TOKEN"); v != "" {
		return v
	}
	if v := os.Getenv("CIVICWORKS_API_TOKEN"); v != "" {
		return v
	}
	return "mock-consumer-token"
}
func autRequest(ctx context.Context, method, endpoint, token string, body any, out any) (int, error) {
	var raw []byte
	var err error
	if body != nil {
		raw, err = json.Marshal(body)
		if err != nil {
			return 0, err
		}
	}
	req, err := http.NewRequestWithContext(ctx, method, endpoint, bytes.NewReader(raw))
	if err != nil {
		return 0, err
	}
	if token != "" {
		req.Header.Set("Authorization", "Bearer "+token)
	}
	req.Header.Set("X-Benchmark-Run-Id", autRunID())
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	resp, err := autHTTPClient.Do(req)
	if err != nil {
		return 0, err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return resp.StatusCode, fmt.Errorf("external service returned HTTP %d", resp.StatusCode)
	}
	if out != nil && json.NewDecoder(resp.Body).Decode(out) != nil {
		return resp.StatusCode, fmt.Errorf("external service returned invalid JSON")
	}
	return resp.StatusCode, nil
}
func workflowToken(ctx context.Context, force bool) (string, string, int, error) {
	// Work-order 12.1-12.4, 12.10, 12.13, 12.19: cache only a still-valid token.
	endpoint, id, secret := os.Getenv("WORKFLOW_OAUTH_TOKEN_URL"), os.Getenv("WORKFLOW_CLIENT_ID"), os.Getenv("WORKFLOW_CLIENT_SECRET")
	key := endpoint + "\x00" + id + "\x00" + secret
	workflowTokens.Lock()
	defer workflowTokens.Unlock()
	if !force && workflowTokens.key == key && workflowTokens.token != "" && time.Now().Before(workflowTokens.expiresAt) {
		return workflowTokens.token, "REUSED", 0, nil
	}
	workflowTokens.key, workflowTokens.token = key, ""
	form := url.Values{"grant_type": {"client_credentials"}, "scope": {"workflow.execute"}}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, endpoint, strings.NewReader(form.Encode()))
	if err != nil {
		return "", "FAILED", 0, err
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.SetBasicAuth(id, secret)
	resp, err := autHTTPClient.Do(req)
	if err != nil {
		return "", "FAILED", 0, err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return "", "FAILED", resp.StatusCode, fmt.Errorf("oauth token endpoint returned HTTP %d", resp.StatusCode)
	}
	var tokenResponse struct {
		AccessToken string          `json:"access_token"`
		ExpiresIn   json.RawMessage `json:"expires_in"`
	}
	if json.NewDecoder(resp.Body).Decode(&tokenResponse) != nil || tokenResponse.AccessToken == "" {
		return "", "FAILED", resp.StatusCode, fmt.Errorf("invalid oauth token response")
	}
	var seconds int
	if err := json.Unmarshal(tokenResponse.ExpiresIn, &seconds); err != nil {
		var value string
		if json.Unmarshal(tokenResponse.ExpiresIn, &value) == nil {
			seconds, _ = strconv.Atoi(value)
		}
	}
	workflowTokens.token = tokenResponse.AccessToken
	if seconds > 0 {
		// Leave a small margin so a token does not expire during the target request.
		workflowTokens.expiresAt = time.Now().Add(time.Duration(seconds)*time.Second - time.Second)
	}
	return tokenResponse.AccessToken, "ACQUIRED", 0, nil
}

func workflowAction(ctx context.Context, handle, executionID string) (int, error) {
	status, _, err := workflowActionDetailed(ctx, handle, executionID)
	return status, err
}

func workflowActionDetailed(ctx context.Context, handle, executionID string) (int, string, error) {
	// Work-order 12.5-12.7, 12.10, 12.15, 12.20-12.21: stable request across one token refresh.
	base := strings.TrimRight(os.Getenv("WORKFLOW_API_BASE_URL"), "/")
	if base == "" {
		return 0, "FAILED", fmt.Errorf("workflow target is not configured")
	}
	token, acquisition, status, err := workflowToken(ctx, false)
	if err != nil {
		return status, acquisition, err
	}
	key := executionID + "-0"
	body, err := json.Marshal(map[string]any{"action": handle, "request_id": key, "payload": map[string]any{}})
	if err != nil {
		return 0, acquisition, err
	}
	for attempt := 0; attempt < 2; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost, base+"/api/v1/actions/accepted", bytes.NewReader(body))
		if err != nil {
			return 0, acquisition, err
		}
		req.Header.Set("Authorization", "Bearer "+token)
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Idempotency-Key", key)
		req.Header.Set("X-Benchmark-Run-Id", autRunID())
		resp, err := autHTTPClient.Do(req)
		if err != nil {
			return 0, acquisition, err
		}
		var outcome struct {
			Error string `json:"error"`
		}
		if resp.StatusCode == http.StatusUnauthorized {
			_ = json.NewDecoder(resp.Body).Decode(&outcome)
		}
		resp.Body.Close()
		if resp.StatusCode == http.StatusUnauthorized && outcome.Error == "INVALID_TOKEN" && attempt == 0 {
			token, acquisition, status, err = workflowToken(ctx, true)
			if err != nil {
				return status, acquisition, err
			}
			continue
		}
		if resp.StatusCode == http.StatusUnauthorized && outcome.Error == "INVALID_TOKEN" {
			workflowTokens.Lock()
			if workflowTokens.token == token {
				workflowTokens.token = ""
			}
			workflowTokens.Unlock()
		}
		if resp.StatusCode < 200 || resp.StatusCode >= 300 {
			return resp.StatusCode, acquisition, fmt.Errorf("workflow target returned HTTP %d", resp.StatusCode)
		}
		return resp.StatusCode, acquisition, nil
	}
	return 0, acquisition, fmt.Errorf("workflow target rejected refreshed token")
}
func firstEnv(keys ...string) string {
	for _, key := range keys {
		if v := os.Getenv(key); v != "" {
			return v
		}
	}
	return ""
}
func sendReminderMail(ctx context.Context, id string) error {
	// Work-order 8.4, 11.8-11.14: reminder effects use the configured mail boundary.
	base := strings.TrimRight(os.Getenv("MAIL_API_BASE_URL"), "/")
	if base == "" {
		return nil
	}
	content, err := json.Marshal(map[string]string{"to": "staff@example.test", "subject": "City311 reminder " + id, "body": "Reminder " + id + " is due"})
	if err != nil {
		return err
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, base+"/v1/messages", bytes.NewReader(content))
	if err != nil {
		return err
	}
	req.Header.Set("Authorization", "Bearer "+mailToken())
	req.Header.Set("X-Benchmark-Run-Id", autRunID())
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Idempotency-Key", "reminder-"+id)
	resp, err := autHTTPClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return fmt.Errorf("mail service returned HTTP %d", resp.StatusCode)
	}
	return nil
}
func init() { registrations = append(registrations, registerAUT) }
func registerAUT(s *state, mux *http.ServeMux) {
	go runAUTScheduler(s)
	mux.HandleFunc("/api/v1/automation/workflows", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPost)
			return
		}
		var in struct {
			ID, Trigger, Handle, Name, RunAs string
			Actions                          []map[string]any `json:"actions"`
			Conditions                       []map[string]any `json:"conditions"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.ID == "" || in.Trigger == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		if _, exists := s.workflows[in.ID]; exists {
			s.mu.Unlock()
			jsonResponse(w, 409, map[string]string{"error": "DUPLICATE"})
			return
		}
		handle := in.Handle
		if handle == "" {
			handle = in.ID
		}
		name := in.Name
		if name == "" {
			name = handle
		}
		runAs := in.RunAs
		if runAs == "" {
			runAs = "staff@example.test"
		}
		s.workflows[in.ID] = workflowRecord{ID: in.ID, Handle: handle, Name: name, Trigger: in.Trigger, RunAs: runAs, Status: "INACTIVE", Version: 1, Actions: in.Actions, Conditions: in.Conditions}
		s.saveLocked()
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"id": in.ID, "status": "INACTIVE"})
	})
	mux.HandleFunc("/api/v1/automation/workflows/", func(w http.ResponseWriter, r *http.Request) {
		rest := strings.TrimPrefix(r.URL.Path, "/api/v1/automation/workflows/")
		id, action := rest, ""
		for _, a := range []string{"activate", "deactivate", "trigger", "test"} {
			if strings.HasSuffix(rest, "/"+a) {
				id = strings.TrimSuffix(rest, "/"+a)
				action = a
				break
			}
		}
		s.mu.Lock()
		rec, ok := s.workflows[id]
		if !ok {
			s.mu.Unlock()
			jsonResponse(w, 404, map[string]string{"error": "NOT_FOUND"})
			return
		}
		if r.Method == http.MethodGet {
			s.mu.Unlock()
			jsonResponse(w, 200, rec)
			return
		}
		if r.Method != http.MethodPost {
			s.mu.Unlock()
			jsonResponse(w, 405, map[string]string{"error": "METHOD_NOT_ALLOWED"})
			return
		}
		switch action {
		case "activate":
			rec.Status = "ACTIVE"
			rec.Version++
			v := rec.Version - 1
			rec.ActiveVersion = &v
		case "deactivate":
			rec.Status = "INACTIVE"
			rec.Version++
			rec.ActiveVersion = nil
		case "trigger":
			if rec.Status != "ACTIVE" {
				s.mu.Unlock()
				jsonResponse(w, 409, map[string]string{"error": "WORKFLOW_INACTIVE"})
				return
			}
		case "test":
			// A test is observational and never calls a target or creates an execution.
		default:
			s.mu.Unlock()
			jsonResponse(w, 404, map[string]string{"error": "NOT_FOUND"})
			return
		}
		s.workflows[id] = rec
		if action == "test" {
			s.mu.Unlock()
			conditions := []map[string]any{}
			for i := range rec.Conditions {
				conditions = append(conditions, map[string]any{"position": i, "holds": true})
			}
			actions := []map[string]any{}
			for i, a := range rec.Actions {
				kind, _ := a["kind"].(string)
				actions = append(actions, map[string]any{"position": i, "kind": kind})
			}
			jsonResponse(w, 200, map[string]any{"conditions": conditions, "would_run": rec.Status == "ACTIVE", "actions": actions})
			return
		}
		s.saveLocked()
		s.mu.Unlock()
		if action == "trigger" {
			started := time.Now().UTC().Format(time.RFC3339)
			executionID := fmt.Sprintf("%s-%d", id, rec.Executions+1)
			targetStatus, acquisition, err := workflowActionDetailed(r.Context(), rec.Handle, executionID)
			s.mu.Lock()
			rec = s.workflows[id]
			rec.Executions++
			s.workflows[id] = rec
			resultStatus := "SUCCEEDED"
			resultError := ""
			if err != nil {
				resultStatus = "FAILED"
				resultError = "workflow target unavailable"
			}
			s.executions = append(s.executions, executionRecord{ID: fmt.Sprintf("%s-%d", id, rec.Executions), WorkflowID: id, Result: resultStatus, StartedAt: started, EndedAt: time.Now().UTC().Format(time.RFC3339), Error: resultError, TokenAcquisition: acquisition})
			s.saveLocked()
			s.mu.Unlock()
			if err != nil {
				jsonResponse(w, 502, map[string]any{"error": "WORKFLOW_TARGET_FAILED", "target_status": targetStatus, "execution_count": rec.Executions})
				return
			}
			result := map[string]any{"status": "executed", "execution_count": rec.Executions, "trigger": "service-request.created"}
			if targetStatus != 0 {
				result["target_status"] = targetStatus
			}
			jsonResponse(w, 200, result)
		} else {
			jsonResponse(w, 200, map[string]string{"status": rec.Status})
		}
	})
	mux.HandleFunc("/api/v1/automation/reminders", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPost)
			return
		}
		var in struct {
			ID      string `json:"id"`
			DueAt   string `json:"due_at"`
			Channel string `json:"channel"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.ID == "" || in.DueAt == "" || (in.Channel != "EMAIL" && in.Channel != "IN_APP") {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		if _, err := time.Parse(time.RFC3339, in.DueAt); err != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		s.mu.Lock()
		for _, old := range s.reminders {
			if old["id"] == in.ID {
				s.mu.Unlock()
				apiErrorAUT(w, 409, "DUPLICATE", "reminder already exists", false)
				return
			}
		}
		s.reminders = append(s.reminders, map[string]string{"id": in.ID, "due_at": in.DueAt, "channel": in.Channel, "status": "SCHEDULED"})
		s.saveLocked()
		s.mu.Unlock()
		processDueReminders(r.Context(), s, autNow())
		s.mu.Lock()
		status := "SCHEDULED"
		for _, item := range s.reminders {
			if item["id"] == in.ID {
				status = item["status"]
				break
			}
		}
		s.mu.Unlock()
		result := map[string]string{"id": in.ID, "status": status, "channel": in.Channel, "due_at": in.DueAt}
		if status == "DELIVERED" {
			result["delivery_status"] = "DELIVERED"
		}
		jsonResponse(w, 201, result)
	})
	// Work-order 14.1-14.8 and 14.24: expose the automation boundary and stable list envelopes.
	mux.HandleFunc("/api/automation", func(w http.ResponseWriter, r *http.Request) {
		apiErrorAUT(w, 404, "NOT_FOUND", "route not found", false)
	})
	mux.HandleFunc("/api/automation/event-types", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if !autDesigner(s, w, r) {
			return
		}
		jsonResponse(w, 200, map[string]any{"items": []string{"record.created", "record.updated", "record.deleted", "schedule.due"}})
	})
	mux.HandleFunc("/api/automation/", func(w http.ResponseWriter, r *http.Request) {
		apiErrorAUT(w, 404, "NOT_FOUND", "route not found", false)
	})
	mux.HandleFunc("/api/v1/admin/workflows", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if !autDesigner(s, w, r) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		items := make([]workflowRecord, 0, len(s.workflows))
		for _, item := range s.workflows {
			items = append(items, item)
		}
		jsonResponse(w, 200, map[string]any{"items": items, "next_page_token": "", "total_count": len(items), "applied_filters": map[string]string{}, "sort": "id"})
	})
	mux.HandleFunc("/api/v1/admin/workflow-executions", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if !autDesigner(s, w, r) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		jsonResponse(w, 200, map[string]any{"items": s.executions, "next_page_token": "", "total_count": len(s.executions), "applied_filters": map[string]string{}, "sort": "id"})
	})
}

func autDesigner(s *state, w http.ResponseWriter, r *http.Request) bool {
	s.mu.Lock()
	actor := s.sessions[r.Header.Get("X-Session")]
	allowed := actor == "platform-admin" || s.roles[actor]["platform_administrator"] || s.roles[actor]["workflow_designer"]
	s.mu.Unlock()
	if actor == "" {
		apiErrorAUT(w, 401, "UNAUTHENTICATED", "sign in required", false)
		return false
	}
	if !allowed {
		apiErrorAUT(w, 403, "FORBIDDEN", "workflow authority required", false)
		return false
	}
	return true
}

// Work-order 11.1-11.20: durable, single-claim reminder evaluation across restarts.
func runAUTScheduler(s *state) {
	tick, _ := strconv.Atoi(os.Getenv("SCHEDULER_TICK_SECONDS"))
	if tick < 1 {
		tick = 1
	}
	s.mu.Lock()
	for _, item := range s.reminders {
		if item["status"] == "CLAIMED" {
			item["status"] = "SCHEDULED"
		}
	}
	s.saveLocked()
	s.mu.Unlock()
	processDueReminders(context.Background(), s, autNow())
	ticker := time.NewTicker(time.Duration(tick) * time.Second)
	defer ticker.Stop()
	for range ticker.C {
		processDueReminders(context.Background(), s, autNow())
	}
}

func apiErrorAUT(w http.ResponseWriter, status int, code, msg string, retry bool) {
	jsonResponse(w, status, map[string]any{"error": code, "message": msg, "retryable": retry})
}
func autNow() time.Time {
	if text := os.Getenv("BENCHMARK_NOW"); text != "" {
		now, _ := time.Parse(time.RFC3339, text)
		return now
	}
	return time.Now().UTC()
}
func processDueReminders(ctx context.Context, s *state, now time.Time) {
	for {
		s.mu.Lock()
		index := -1
		var reminder map[string]string
		for i, item := range s.reminders {
			due, err := time.Parse(time.RFC3339, item["due_at"])
			if err == nil && !due.After(now) && item["status"] == "SCHEDULED" {
				index = i
				reminder = item
				break
			}
		}
		if index < 0 {
			s.mu.Unlock()
			return
		}
		reminder["status"] = "CLAIMED"
		s.reminders[index] = reminder
		s.saveLocked()
		s.mu.Unlock()
		status := "DELIVERED"
		if reminder["channel"] == "EMAIL" && sendReminderMail(ctx, reminder["id"]) != nil {
			status = "FAILED"
		}
		s.mu.Lock()
		s.reminders[index]["status"] = status
		s.saveLocked()
		s.mu.Unlock()
	}
}
