package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"
)

const civicWorksResponseLimit = 1 << 20

type civicWorksClient struct {
	baseURL string
	token   string
	runID   string
	client  *http.Client
}

type civicWorksAssignment struct {
	RequestID            string          `json:"request_id,omitempty"`
	SourceCaseID         string          `json:"source_case_id,omitempty"`
	ServiceRequestNumber string          `json:"service_request_number,omitempty"`
	ServiceType          string          `json:"service_type,omitempty"`
	Summary              string          `json:"summary,omitempty"`
	DepartmentCode       string          `json:"department_code,omitempty"`
	Location             json.RawMessage `json:"location,omitempty"`
	CallbackURL          string          `json:"callback_url,omitempty"`
}

type civicWorksCreate struct {
	SourceCaseID         string          `json:"source_case_id"`
	ServiceRequestNumber string          `json:"service_request_number"`
	ServiceType          string          `json:"service_type"`
	Summary              string          `json:"summary"`
	DepartmentCode       string          `json:"department_code"`
	Location             json.RawMessage `json:"location,omitempty"`
	CallbackURL          string          `json:"callback_url,omitempty"`
}

func init() { registrations = append(registrations, registerDATA) }

func registerDATA(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/export/service-requests", func(w http.ResponseWriter, r *http.Request) {
		// Work-order DATA-02/DATA-04 (11.7.1-11.7.4): export is authenticated and
		// returns the stable response envelope even when the isolated fixture is empty.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		pageSize := 50
		if raw := r.URL.Query().Get("page_size"); raw != "" {
			if _, err := fmt.Sscanf(raw, "%d", &pageSize); err != nil || pageSize < 1 || pageSize > 100 {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER", "retryable": false})
				return
			}
		}
		if token := r.URL.Query().Get("page_token"); token != "" && token != "start" {
			jsonResponse(w, http.StatusBadRequest, map[string]any{"error": "INVALID_PAGE_TOKEN", "retryable": false})
			return
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": []any{}, "next_page_token": nil, "generated_at": time.Now().UTC().Format(time.RFC3339)})
	})

	cw := newCivicWorksClientFromEnv()
	mux.HandleFunc("/api/v1/civicworks/assign", cw.assign)
}

func newCivicWorksClientFromEnv() *civicWorksClient {
	runID := os.Getenv("CUSTOMER_MOCK_RUN_ID")
	if runID == "" {
		runID = os.Getenv("BENCHMARK_RUN_ID")
	}
	return &civicWorksClient{
		baseURL: strings.TrimRight(os.Getenv("CIVICWORKS_BASE_URL"), "/"),
		token:   os.Getenv("CIVICWORKS_API_TOKEN"),
		runID:   runID,
		client:  &http.Client{Timeout: 10 * time.Second},
	}
}

func (c *civicWorksClient) assign(w http.ResponseWriter, r *http.Request) {
	// Work-order DATA-03 (10.2.2-10.2.5, 11.1.2): external assignment uses
	// runtime-only credentials and an idempotency key derived from the source case.
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	if c.baseURL == "" || c.token == "" || c.runID == "" {
		jsonResponse(w, http.StatusServiceUnavailable, map[string]any{"error": "CIVICWORKS_NOT_CONFIGURED", "message": "CivicWorks runtime configuration is incomplete", "retryable": false})
		return
	}

	var in civicWorksAssignment
	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, civicWorksResponseLimit))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&in); err != nil {
		jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid JSON", "retryable": false})
		return
	}
	var extra any
	if err := dec.Decode(&extra); err != io.EOF {
		jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "message": "request body must contain one JSON object", "retryable": false})
		return
	}
	if in.SourceCaseID == "" {
		in.SourceCaseID = in.RequestID
	}
	if in.SourceCaseID == "" {
		jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "message": "request_id or source_case_id is required", "retryable": false})
		return
	}

	// request_id is the legacy product-facing name. Defaults retain that API while
	// producing the complete create schema required by the external consumer API.
	if in.ServiceRequestNumber == "" {
		in.ServiceRequestNumber = in.SourceCaseID
	}
	if in.ServiceType == "" {
		in.ServiceType = "GENERAL_SERVICE_REQUEST"
	}
	if in.Summary == "" {
		in.Summary = "Service request " + in.SourceCaseID
	}
	if in.DepartmentCode == "" {
		in.DepartmentCode = "PUBLIC_WORKS"
	}
	payload, err := json.Marshal(civicWorksCreate{
		SourceCaseID: in.SourceCaseID, ServiceRequestNumber: in.ServiceRequestNumber,
		ServiceType: in.ServiceType, Summary: in.Summary, DepartmentCode: in.DepartmentCode,
		Location: in.Location, CallbackURL: in.CallbackURL,
	})
	if err != nil {
		jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "message": "invalid assignment payload", "retryable": false})
		return
	}

	req, err := http.NewRequestWithContext(r.Context(), http.MethodPost, c.baseURL+"/api/v1/work-orders", bytes.NewReader(payload))
	if err != nil {
		writeCivicWorksGatewayError(w, err)
		return
	}
	req.Header.Set("Authorization", "Bearer "+c.token)
	req.Header.Set("X-Benchmark-Run-Id", c.runID)
	req.Header.Set("Content-Type", "application/json")
	idempotencyKey := r.Header.Get("Idempotency-Key")
	if idempotencyKey == "" {
		idempotencyKey = "civicworks-assignment:" + in.SourceCaseID
	}
	req.Header.Set("Idempotency-Key", idempotencyKey)

	resp, err := c.client.Do(req)
	if err != nil {
		writeCivicWorksGatewayError(w, err)
		return
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(io.LimitReader(resp.Body, civicWorksResponseLimit+1))
	if err != nil || len(body) > civicWorksResponseLimit || !json.Valid(body) {
		writeCivicWorksGatewayError(w, errors.New("invalid CivicWorks response"))
		return
	}
	w.Header().Set("Content-Type", "application/json")
	if requestID := resp.Header.Get("X-Request-ID"); requestID != "" {
		w.Header().Set("X-CivicWorks-Request-ID", requestID)
	}
	w.WriteHeader(resp.StatusCode)
	_, _ = w.Write(body)
}

func writeCivicWorksGatewayError(w http.ResponseWriter, _ error) {
	jsonResponse(w, http.StatusBadGateway, map[string]any{"error": "CIVICWORKS_UNAVAILABLE", "message": "CivicWorks request could not be completed", "retryable": true})
}
