package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

const civicWorksResponseLimit = 1 << 20

type civicWorksClient struct {
	baseURL string
	token   string
	runID   string
	client  *http.Client
	state   *state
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
	verifier := newIntegrationBearerVerifier(os.Getenv("OIDC_ISSUER_URL"), os.Getenv("OAUTH_AUDIENCE"), nil)
	authorize := func(w http.ResponseWriter, r *http.Request, scope string) (string, bool) {
		clientID, code := verifier.verify(r, scope, s.lookupIntegrationClient)
		if code != "" {
			status := http.StatusUnauthorized
			if code == "INSUFFICIENT_SCOPE" {
				status = http.StatusForbidden
			}
			jsonResponse(w, status, map[string]any{"error": code, "retryable": false})
			return "", false
		}
		return clientID, true
	}
	// Work-order DATA-02 (11.6.1-11.6.6): service-request writes are persisted,
	// replay-safe, and expose typed validation/version errors.
	mux.HandleFunc("/api/v1/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPost {
			// Work-order DATA 12.1-12.10: validate bearer and current registry grant.
			if _, ok := authorize(w, r, "service_requests.write"); !ok {
				return
			}
			key := r.Header.Get("Idempotency-Key")
			if key == "" {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "retryable": false, "errors": []map[string]string{{"field": "Idempotency-Key", "code": "REQUIRED"}}})
				return
			}
			body, err := io.ReadAll(io.LimitReader(r.Body, civicWorksResponseLimit+1))
			if err != nil || len(body) > civicWorksResponseLimit {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "retryable": false})
				return
			}
			var in struct {
				Requester    map[string]any `json:"requester"`
				ServiceType  string         `json:"service_type"`
				Summary      string         `json:"summary"`
				CustomFields map[string]any `json:"custom_fields"`
			}
			dec := json.NewDecoder(bytes.NewReader(body))
			dec.DisallowUnknownFields()
			if dec.Decode(&in) != nil || in.Requester == nil || in.ServiceType == "" || in.Summary == "" {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "retryable": false, "errors": []map[string]string{{"field": "body", "code": "REQUIRED"}}})
				return
			}
			fingerprint := requestFingerprint(body)
			s.mu.Lock()
			if prior, ok := s.idempotency[key]; ok {
				if prior.Fingerprint != fingerprint {
					s.mu.Unlock()
					jsonResponse(w, http.StatusConflict, map[string]any{"error": "IDEMPOTENCY_CONFLICT", "retryable": false})
					return
				}
				priorRequest := s.serviceRequests[prior.RequestID]
				s.mu.Unlock()
				jsonResponse(w, http.StatusOK, priorRequest)
				return
			}
			s.nextRequest++
			id := fmt.Sprintf("SR-%06d", s.nextRequest)
			record := serviceRequest{ID: id, Requester: in.Requester, ServiceType: in.ServiceType, Summary: in.Summary, Status: "SUBMITTED", Version: 1, UpdatedAt: time.Now().UTC().Format(time.RFC3339), CustomFields: in.CustomFields}
			s.serviceRequests[id] = record
			s.idempotency[key] = idempotencyRecord{Fingerprint: fingerprint, RequestID: id}
			s.recordLocked("integration-client", id, "service-request.created", nil)
			s.mu.Unlock()
			w.Header().Set("Location", "/api/v1/service-requests/"+id)
			jsonResponse(w, http.StatusCreated, record)
			return
		}
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
	})
	mux.HandleFunc("/api/v1/service-requests/", func(w http.ResponseWriter, r *http.Request) {
		// Work-order DATA 12.1-12.10: a session or arbitrary bearer is insufficient.
		if _, ok := authorize(w, r, "service_requests.write"); !ok {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/service-requests/")
		s.mu.Lock()
		record, ok := s.serviceRequests[id]
		s.mu.Unlock()
		if !ok {
			jsonResponse(w, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "retryable": false})
			return
		}
		if r.Method == http.MethodGet {
			jsonResponse(w, http.StatusOK, record)
			return
		}
		if r.Method != http.MethodPatch {
			requireMethod(w, r, http.MethodPatch)
			return
		}
		var in struct {
			Summary *string `json:"summary"`
			Version int     `json:"version"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.Version < 1 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "retryable": false})
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		record, ok = s.serviceRequests[id]
		if !ok {
			jsonResponse(w, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "retryable": false})
			return
		}
		if in.Version != record.Version {
			jsonResponse(w, http.StatusConflict, map[string]any{"error": "VERSION_CONFLICT", "retryable": false, "current_version": record.Version})
			return
		}
		if in.Summary != nil {
			record.Summary = *in.Summary
		}
		record.Version++
		record.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
		s.serviceRequests[id] = record
		s.recordLocked("integration-client", id, "service-request.updated", nil)
		jsonResponse(w, http.StatusOK, record)
	})

	mux.HandleFunc("/api/v1/export/service-requests", func(w http.ResponseWriter, r *http.Request) {
		// Work-order DATA-02/DATA-04 (11.7.1-11.7.4): export is authenticated and
		// returns the stable response envelope even when the isolated fixture is empty.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		// Work-order DATA 13.1 and 12.10: export requires the effective crm.export grant.
		if _, ok := authorize(w, r, "crm.export"); !ok {
			return
		}
		pageSize := dataDefaultPageSize()
		if raw := r.URL.Query().Get("page_size"); raw != "" {
			var err error
			pageSize, err = strconv.Atoi(raw)
			if err != nil || pageSize < 1 || pageSize > 100 {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER", "retryable": false})
				return
			}
		}
		offset := 0
		if raw := r.URL.Query().Get("page_token"); raw != "" {
			decoded, err := base64.RawURLEncoding.DecodeString(raw)
			if err != nil || !strings.HasPrefix(string(decoded), "offset:") {
				jsonResponse(w, http.StatusBadRequest, map[string]any{"error": "INVALID_PAGE_TOKEN", "retryable": false})
				return
			}
			offset, err = strconv.Atoi(strings.TrimPrefix(string(decoded), "offset:"))
			if err != nil || offset < 0 || base64.RawURLEncoding.EncodeToString([]byte(fmt.Sprintf("offset:%d", offset))) != raw {
				jsonResponse(w, http.StatusBadRequest, map[string]any{"error": "INVALID_PAGE_TOKEN", "retryable": false})
				return
			}
		}
		s.mu.Lock()
		ids := make([]string, 0, len(s.serviceRequests))
		for id := range s.serviceRequests {
			ids = append(ids, id)
		}
		sort.Strings(ids)
		items := make([]serviceRequest, 0, pageSize)
		for i := offset; i < len(ids) && len(items) < pageSize; i++ {
			items = append(items, s.serviceRequests[ids[i]])
		}
		s.mu.Unlock()
		next := any(nil)
		if offset+len(items) < len(ids) {
			next = base64.RawURLEncoding.EncodeToString([]byte(fmt.Sprintf("offset:%d", offset+len(items))))
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": items, "next_page_token": next, "generated_at": time.Now().UTC().Format(time.RFC3339)})
	})

	cw := newCivicWorksClientFromEnv(s)
	mux.HandleFunc("/api/v1/civicworks/assign", cw.assign)
	eventHandler := func(w http.ResponseWriter, r *http.Request) {
		// Work-order DATA-03 (10.2.4): signed events are idempotent and monotonic.
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, civicWorksResponseLimit+1))
		secret := os.Getenv("CIVICWORKS_WEBHOOK_SECRET")
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write(body)
		expected := hex.EncodeToString(mac.Sum(nil))
		supplied := strings.TrimPrefix(r.Header.Get("X-CivicWorks-Signature"), "sha256=")
		if secret == "" || !hmac.Equal([]byte(expected), []byte(supplied)) {
			jsonResponse(w, http.StatusUnauthorized, map[string]any{"error": "INVALID_SIGNATURE", "retryable": false})
			return
		}
		var event struct {
			EventID        string `json:"event_id"`
			WorkOrderID    string `json:"work_order_id"`
			EventType      string `json:"event_type"`
			SourceCaseID   string `json:"source_case_id"`
			PreviousStatus string `json:"previous_status"`
			Status         string `json:"status"`
			Version        int    `json:"version"`
			OccurredAt     string `json:"occurred_at"`
		}
		if json.Unmarshal(body, &event) != nil || event.EventID == "" || event.SourceCaseID == "" || event.Version < 1 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "retryable": false})
			return
		}
		s.mu.Lock()
		prior := s.eventVersions[event.EventID]
		if prior > 0 {
			s.mu.Unlock()
			jsonResponse(w, http.StatusOK, map[string]any{"status": "duplicate"})
			return
		}
		if event.Version <= s.eventVersions[event.SourceCaseID] {
			s.mu.Unlock()
			jsonResponse(w, http.StatusOK, map[string]any{"status": "stale"})
			return
		}
		s.eventVersions[event.EventID] = event.Version
		s.eventVersions[event.SourceCaseID] = event.Version
		if item, ok := s.serviceRequests[event.SourceCaseID]; ok {
			item.Status = mapCivicWorksStatus(event.Status)
			item.Version = event.Version
			item.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
			s.serviceRequests[event.SourceCaseID] = item
			s.recordLocked("civicworks", event.SourceCaseID, "service-request.status-updated", map[string]string{"status": event.Status})
		}
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, map[string]any{"status": "accepted"})
	}
	mux.HandleFunc("/integrations/civicworks/events", eventHandler)
	// Compatibility alias retained for the earlier adapter smoke route.
	mux.HandleFunc("/api/v1/civicworks/events", eventHandler)
}

func mapCivicWorksStatus(status string) string {
	switch status {
	case "ASSIGNED":
		return "ASSIGNED"
	case "IN_PROGRESS", "PARTIALLY_COMPLETED":
		return "IN_PROGRESS"
	case "COMPLETED":
		return "RESOLVED"
	default:
		return status
	}
}

func newCivicWorksClientFromEnv(s *state) *civicWorksClient {
	runID := os.Getenv("CUSTOMER_MOCK_RUN_ID")
	if runID == "" {
		runID = os.Getenv("BENCHMARK_RUN_ID")
	}
	return &civicWorksClient{
		baseURL: strings.TrimRight(os.Getenv("CIVICWORKS_BASE_URL"), "/"),
		token:   os.Getenv("CIVICWORKS_API_TOKEN"),
		runID:   runID,
		client:  &http.Client{Timeout: 10 * time.Second},
		state:   s,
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
	if resp.StatusCode >= 200 && resp.StatusCode < 300 {
		var external struct {
			WorkOrderID       string `json:"work_order_id"`
			Status            string `json:"status"`
			ExternalStatusURL string `json:"external_status_url"`
			Version           int    `json:"version"`
		}
		if json.Unmarshal(body, &external) == nil && external.WorkOrderID != "" {
			if c.state != nil {
				c.state.mu.Lock()
				if item, ok := c.state.serviceRequests[in.SourceCaseID]; ok {
					item.Status = "ASSIGNED"
					item.ExternalWorkOrderID = external.WorkOrderID
					item.ExternalStatusURL = external.ExternalStatusURL
					item.ExternalVersion = external.Version
					item.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
					c.state.serviceRequests[in.SourceCaseID] = item
					c.state.recordLocked("integration-client", in.SourceCaseID, "service-request.assigned", map[string]string{"work_order_id": external.WorkOrderID})
				}
				c.state.mu.Unlock()
			}
		}
	}
	w.WriteHeader(resp.StatusCode)
	_, _ = w.Write(body)
}

func writeCivicWorksGatewayError(w http.ResponseWriter, _ error) {
	jsonResponse(w, http.StatusBadGateway, map[string]any{"error": "CIVICWORKS_UNAVAILABLE", "message": "CivicWorks request could not be completed", "retryable": true})
}
