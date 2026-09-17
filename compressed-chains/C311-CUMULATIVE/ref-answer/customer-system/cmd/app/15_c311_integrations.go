package main

// Public City311 integration surfaces. These handlers deliberately proxy the
// configured fixture so that success and outage states are externally visible.
import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

func c311IntegrationHeaders(req *http.Request) {
	token := os.Getenv("MAP_API_TOKEN")
	if strings.Contains(req.URL.Path, "/calendar/") {
		token = os.Getenv("CALENDAR_API_TOKEN")
	}
	if strings.Contains(req.URL.Path, "/attachments/") {
		token = os.Getenv("OBJECT_API_TOKEN")
		if token == "" {
			token = os.Getenv("CIVICWORKS_API_TOKEN")
		}
	}
	if token == "" {
		token = os.Getenv("CIVICWORKS_API_TOKEN")
	}
	if token == "" {
		token = "mock-consumer-token"
	}
	run := os.Getenv("CUSTOMER_MOCK_RUN_ID")
	if run == "" {
		run = os.Getenv("BENCHMARK_RUN_ID")
	}
	if run == "" {
		run = "city311-local"
	}
	req.Header.Set("Authorization", "Bearer "+token)
	req.Header.Set("X-Benchmark-Run-Id", run)
}

func c311Proxy(ctx *http.Request, method, endpoint string, body []byte) (*http.Response, error) {
	req, err := http.NewRequestWithContext(ctx.Context(), method, endpoint, bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	c311IntegrationHeaders(req)
	if len(body) > 0 {
		req.Header.Set("Content-Type", "application/json")
	}
	return (&http.Client{Timeout: 8 * time.Second}).Do(req)
}

func registerC311Integrations(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/geocode", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, 401, map[string]string{"error": "MAP_UNAUTHENTICATED"})
			return
		}
		base := strings.TrimRight(os.Getenv("MAP_API_BASE_URL"), "/")
		if base == "" {
			jsonResponse(w, 503, map[string]any{"error": "MAP_UNAVAILABLE", "retryable": true})
			return
		}
		var in struct {
			Address string `json:"address"`
			Query   string `json:"query"`
		}
		if json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&in) != nil {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		q := in.Address
		if q == "" {
			q = in.Query
		}
		if strings.TrimSpace(q) == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		resp, err := c311Proxy(r, http.MethodGet, base+"/map/v1/geocode?q="+url.QueryEscape(q), nil)
		if err != nil {
			jsonResponse(w, 503, map[string]any{"error": "MAP_UNAVAILABLE", "retryable": true})
			return
		}
		defer resp.Body.Close()
		data, _ := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
		if resp.StatusCode == 404 {
			jsonResponse(w, 404, map[string]any{"error": "ADDRESS_NOT_FOUND", "retryable": false})
			return
		}
		if resp.StatusCode < 200 || resp.StatusCode >= 300 {
			jsonResponse(w, 503, map[string]any{"error": "MAP_UNAVAILABLE", "retryable": true})
			return
		}
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(resp.StatusCode)
		_, _ = w.Write(data)
	})

	// Calendar endpoint preserves the fixture's ICS bytes and supports both
	// export (GET) and import/update/cancel (POST with an ICS body).
	mux.HandleFunc("/api/v1/calendar/events", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet && r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodGet)
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, 401, map[string]string{"error": "CALENDAR_UNAUTHENTICATED"})
			return
		}
		base := strings.TrimRight(os.Getenv("CALENDAR_API_BASE_URL"), "/")
		if base == "" {
			jsonResponse(w, 503, map[string]any{"error": "CALENDAR_UNAVAILABLE", "retryable": true})
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, 2<<20))
		resp, err := c311Proxy(r, r.Method, base+"/calendar/v1/events", body)
		if err != nil {
			jsonResponse(w, 503, map[string]any{"error": "CALENDAR_UNAVAILABLE", "retryable": true})
			return
		}
		defer resp.Body.Close()
		data, _ := io.ReadAll(io.LimitReader(resp.Body, 2<<20))
		if resp.StatusCode < 200 || resp.StatusCode >= 300 {
			jsonResponse(w, 503, map[string]any{"error": "CALENDAR_UNAVAILABLE", "retryable": true})
			return
		}
		w.Header().Set("Content-Type", "text/calendar; charset=utf-8")
		w.WriteHeader(resp.StatusCode)
		_, _ = w.Write(data)
	})

	mux.HandleFunc("/api/v1/civicworks/work-orders/", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet && r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodGet)
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		id := strings.TrimSuffix(strings.TrimPrefix(r.URL.Path, "/api/v1/civicworks/work-orders/"), "/attachments")
		if id == "" {
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		base := strings.TrimRight(os.Getenv("CIVICWORKS_BASE_URL"), "/")
		if base == "" {
			jsonResponse(w, 503, map[string]any{"error": "CIVICWORKS_NOT_CONFIGURED", "retryable": false})
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, 12<<20))
		resp, err := c311Proxy(r, r.Method, base+"/attachments/v1/work-orders/"+id+"/attachments", body)
		if err != nil {
			jsonResponse(w, 502, map[string]any{"error": "ATTACHMENT_SERVICE_UNAVAILABLE", "retryable": true})
			return
		}
		defer resp.Body.Close()
		data, _ := io.ReadAll(io.LimitReader(resp.Body, 2<<20))
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(resp.StatusCode)
		_, _ = w.Write(data)
	})
}

func init() { registrations = append(registrations, registerC311Integrations) }
