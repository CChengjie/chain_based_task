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
	requests := map[string]cmpRequest{}
	fields := map[string]map[string]any{}
	mux.HandleFunc("/api/v1/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet {
			out := make([]cmpRequest, 0, len(requests))
			for _, v := range requests {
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
			Attachments []cmpAttachment `json:"attachments"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		key := r.Header.Get("Idempotency-Key")
		if key == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		if old, ok := requests[key]; ok {
			jsonResponse(w, 200, old)
			return
		}
		if len(in.Attachments) > 5 {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		item := cmpRequest{ID: key, Number: "SR-" + key, Status: "NEW", Channel: "web", Origin: "public"}
		if base := strings.TrimRight(os.Getenv("OBJECT_API_BASE_URL"), "/"); base != "" {
			allowed := map[string]bool{"image/jpeg": true, "image/png": true, "application/pdf": true, "text/plain": true}
			for i, a := range in.Attachments {
				decoded, err := base64.StdEncoding.DecodeString(a.Content)
				if err != nil || a.Filename == "" || !allowed[a.MediaType] || len(decoded) > 10*1024*1024 {
					jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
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
		requests[key] = item
		jsonResponse(w, 201, item)
	})
	mux.HandleFunc("/api/v1/custom-fields", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet {
			jsonResponse(w, 200, map[string]any{"fields": fields})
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
		fields[name] = f
		jsonResponse(w, 201, f)
	})
}

func anyString(v any) string {
	if x, ok := v.(string); ok {
		return x
	}
	return ""
}
