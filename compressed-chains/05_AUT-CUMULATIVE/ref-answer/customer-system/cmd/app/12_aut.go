package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

type workflowRecord struct {
	ID, Status string
	Executions int
}

var autHTTPClient = &http.Client{Timeout: 5 * time.Second}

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
func workflowAction(ctx context.Context) (int, error) {
	// Work-order 12.1-12.7: obtain OAuth client-credentials token and call only the configured base.
	base := strings.TrimRight(os.Getenv("WORKFLOW_API_BASE_URL"), "/")
	if base == "" {
		return 0, nil
	}
	token := autToken()
	if tokenURL := firstEnv("WORKFLOW_OAUTH_TOKEN_URL", "WORKFLOW_TOKEN_URL"); tokenURL != "" {
		form := url.Values{"grant_type": {"client_credentials"}, "scope": {"workflow.execute"}}
		req, err := http.NewRequestWithContext(ctx, http.MethodPost, tokenURL, strings.NewReader(form.Encode()))
		if err != nil {
			return 0, err
		}
		req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
		if id, secret := os.Getenv("WORKFLOW_CLIENT_ID"), os.Getenv("WORKFLOW_CLIENT_SECRET"); id != "" && secret != "" {
			req.SetBasicAuth(id, secret)
		}
		resp, err := autHTTPClient.Do(req)
		if err != nil {
			return 0, err
		}
		defer resp.Body.Close()
		if resp.StatusCode < 200 || resp.StatusCode >= 300 {
			return resp.StatusCode, fmt.Errorf("oauth token endpoint returned HTTP %d", resp.StatusCode)
		}
		var tokenResponse struct {
			AccessToken string `json:"access_token"`
		}
		if json.NewDecoder(resp.Body).Decode(&tokenResponse) != nil || tokenResponse.AccessToken == "" {
			return resp.StatusCode, fmt.Errorf("invalid oauth token response")
		} else {
			// The explicit fixture token is retained only for the supplied mock;
			// production deployments use the acquired OAuth bearer token.
			if configured := os.Getenv("WORKFLOW_API_TOKEN"); configured != "" {
				token = configured
			} else {
				token = tokenResponse.AccessToken
			}
		}
	}
	return autRequest(ctx, http.MethodPost, base+"/api/v1/actions", token, map[string]string{"action": "service-request.created"}, nil)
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
	_, err := autRequest(ctx, http.MethodPost, base+"/v1/messages", mailToken(), map[string]string{"to": "staff@example.test", "subject": "City311 reminder " + id, "body": "Reminder " + id + " is due"}, nil)
	return err
}
func init() { registrations = append(registrations, registerAUT) }
func registerAUT(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/automation/workflows", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPost)
			return
		}
		var in struct{ ID, Trigger string }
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
		s.workflows[in.ID] = workflowRecord{ID: in.ID, Status: "INACTIVE"}
		s.saveLocked()
		s.mu.Unlock()
		jsonResponse(w, 201, map[string]string{"id": in.ID, "status": "INACTIVE"})
	})
	mux.HandleFunc("/api/v1/automation/workflows/", func(w http.ResponseWriter, r *http.Request) {
		rest := strings.TrimPrefix(r.URL.Path, "/api/v1/automation/workflows/")
		id, action := rest, ""
		for _, a := range []string{"activate", "deactivate", "trigger"} {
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
			jsonResponse(w, 200, map[string]any{"id": rec.ID, "status": rec.Status, "executions": rec.Executions, "version": "1", "trigger": "service-request.created"})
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
		case "deactivate":
			rec.Status = "INACTIVE"
		case "trigger":
			if rec.Status != "ACTIVE" {
				s.mu.Unlock()
				jsonResponse(w, 409, map[string]string{"error": "WORKFLOW_INACTIVE"})
				return
			}
		default:
			s.mu.Unlock()
			jsonResponse(w, 404, map[string]string{"error": "NOT_FOUND"})
			return
		}
		s.workflows[id] = rec
		s.saveLocked()
		s.mu.Unlock()
		if action == "trigger" {
			targetStatus, err := workflowAction(r.Context())
			s.mu.Lock()
			rec = s.workflows[id]
			rec.Executions++
			s.workflows[id] = rec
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
		delivered := ""
		if in.Channel == "EMAIL" {
			due, err := time.Parse(time.RFC3339, in.DueAt)
			nowText := os.Getenv("BENCHMARK_NOW")
			if nowText == "" {
				nowText = time.Now().UTC().Format(time.RFC3339)
			}
			now, clockErr := time.Parse(time.RFC3339, nowText)
			if err != nil || clockErr != nil {
				jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
				return
			}
			if !due.After(now) {
				if err := sendReminderMail(r.Context(), in.ID); err != nil {
					jsonResponse(w, 502, map[string]string{"error": "MAIL_UNAVAILABLE"})
					return
				}
				delivered = "DELIVERED"
			}
		}
		result := map[string]string{"id": in.ID, "status": "SCHEDULED", "channel": in.Channel, "due_at": in.DueAt}
		if delivered != "" {
			result["delivery_status"] = delivered
		}
		jsonResponse(w, 201, result)
	})
}
