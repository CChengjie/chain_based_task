package main

import (
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

type cmpRequest struct {
	ID          string   `json:"id"`
	Number      string   `json:"request_number"`
	Status      string   `json:"status"`
	Channel     string   `json:"channel"`
	Origin      string   `json:"origin"`
	Attachments []string `json:"attachments,omitempty"`
}
type cmpAttachment struct {
	Filename  string `json:"filename"`
	MediaType string `json:"media_type"`
	Content   string `json:"content_base64"`
}

var cmpHTTPClient = &http.Client{Timeout: 5 * time.Second}

func integrationHeaders(r *http.Request) {
	token := os.Getenv("OBJECT_API_TOKEN")
	if token == "" {
		token = os.Getenv("CIVICWORKS_API_TOKEN")
	}
	if token == "" {
		token = "mock-consumer-token"
	}
	r.Header.Set("Authorization", "Bearer "+token)
	runID := os.Getenv("CUSTOMER_MOCK_RUN_ID")
	if runID == "" {
		runID = os.Getenv("BENCHMARK_RUN_ID")
	}
	if runID == "" {
		runID = "city311-local"
	}
	r.Header.Set("X-Benchmark-Run-Id", runID)
}

func cmpExternal(ctx context.Context, method, endpoint string, body any, out any) error {
	var payload *bytes.Reader
	if body == nil {
		payload = bytes.NewReader(nil)
	} else {
		raw, err := json.Marshal(body)
		if err != nil {
			return err
		}
		payload = bytes.NewReader(raw)
	}
	req, err := http.NewRequestWithContext(ctx, method, endpoint, payload)
	if err != nil {
		return err
	}
	integrationHeaders(req)
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	resp, err := cmpHTTPClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return fmt.Errorf("external service returned HTTP %d", resp.StatusCode)
	}
	if out != nil && json.NewDecoder(resp.Body).Decode(out) != nil {
		return fmt.Errorf("external service returned invalid JSON")
	}
	return nil
}

func init() { registrations = append(registrations, registerCMP) }

func registerCMP(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/custom-fields", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet {
			s.mu.Lock()
			defer s.mu.Unlock()
			jsonResponse(w, 200, map[string]any{"fields": s.cmpFields})
			return
		}
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var f map[string]any
		if json.NewDecoder(r.Body).Decode(&f) != nil || strings.TrimSpace(anyString(f["name"])) == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		name := anyString(f["name"])
		s.mu.Lock()
		s.cmpFields[name] = f
		s.recordLocked("platform-admin", name, "custom_field.created", nil)
		s.mu.Unlock()
		jsonResponse(w, 201, f)
	})
}

// CMP work-order 7.6, 9.4 and 10.7: request creation is idempotent and persisted.
// DATA owns the shared route and dispatches Compose-shaped requests here.
func handleCMPServiceRequests(s *state, w http.ResponseWriter, r *http.Request) {
	if r.Method == http.MethodGet {
		s.mu.Lock()
		defer s.mu.Unlock()
		out := make([]cmpRequest, 0, len(s.cmpRequests))
		for _, v := range s.cmpRequests {
			out = append(out, v)
		}
		jsonResponse(w, 200, map[string]any{"requests": out})
		return
	}
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	var in struct {
		ServiceType string          `json:"service_type"`
		Summary     string          `json:"summary"`
		Description string          `json:"description"`
		Attachments []cmpAttachment `json:"attachments"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid request", "retryable": false})
		return
	}
	if strings.TrimSpace(in.ServiceType) == "" || len([]rune(strings.TrimSpace(in.Summary))) < 5 || len([]rune(in.Summary)) > 160 || len([]rune(strings.TrimSpace(in.Description))) < 10 {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "service_type and summary are required", "retryable": false, "errors": []map[string]string{{"field": "/summary", "code": "INVALID_FORMAT"}}})
		return
	}
	key := r.Header.Get("Idempotency-Key")
	if key == "" {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "idempotency key is required", "retryable": false})
		return
	}
	s.mu.Lock()
	old, ok := s.cmpRequests[key]
	s.mu.Unlock()
	if ok {
		jsonResponse(w, 200, old)
		return
	}
	if len(in.Attachments) > 5 {
		jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "too many attachments", "retryable": false})
		return
	}
	item := cmpRequest{ID: key, Number: "SR-" + key, Status: "NEW", Channel: "web", Origin: "public"}
	if base := strings.TrimRight(os.Getenv("OBJECT_API_BASE_URL"), "/"); base != "" {
		// Work-order 13.2-13.11: validate bytes before committing the request.
		allowed := map[string]bool{"image/jpeg": true, "image/png": true, "application/pdf": true, "text/plain": true}
		for i, a := range in.Attachments {
			decoded, err := base64.StdEncoding.DecodeString(a.Content)
			if err != nil || len([]rune(a.Filename)) < 1 || len([]rune(a.Filename)) > 120 || !allowed[a.MediaType] || int64(len(decoded)) > s.cmpConfig.attachmentMax {
				jsonResponse(w, 422, map[string]any{"error": "VALIDATION_ERROR", "message": "attachment is invalid", "retryable": false})
				return
			}
			objectKey := fmt.Sprintf("%s/%d-%s", url.PathEscape(key), i+1, url.PathEscape(a.Filename))
			if err := cmpExternal(r.Context(), http.MethodPut, base+"/v1/objects/"+objectKey, map[string]string{"filename": a.Filename, "media_type": a.MediaType, "content_base64": a.Content}, nil); err != nil {
				jsonResponse(w, 502, map[string]string{"error": "OBJECT_STORE_UNAVAILABLE"})
				return
			}
			item.Attachments = append(item.Attachments, objectKey)
		}
	}
	s.mu.Lock()
	s.cmpRequests[key] = item
	s.recordLocked("public", item.ID, "service_request.created", map[string]string{"request_number": item.Number})
	s.mu.Unlock()
	jsonResponse(w, 201, item)
}

func anyString(v any) string {
	if x, ok := v.(string); ok {
		return x
	}
	return ""
}
