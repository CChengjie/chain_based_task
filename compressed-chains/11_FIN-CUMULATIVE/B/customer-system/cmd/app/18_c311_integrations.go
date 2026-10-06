package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

func init() { registrations = append(registrations, registerC311Integrations) }
func registerC311Integrations(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/geocode", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		var input struct {
			Address string `json:"address"`
		}
		d := json.NewDecoder(http.MaxBytesReader(w, r.Body, 4096))
		d.DisallowUnknownFields()
		if d.Decode(&input) != nil || strings.TrimSpace(input.Address) == "" {
			apiError(w, 422, "VALIDATION_ERROR", "address is required", false)
			return
		}
		base, token := strings.TrimRight(os.Getenv("MAP_BASE_URL"), "/"), os.Getenv("MAP_API_TOKEN")
		if base == "" || token == "" {
			apiError(w, 503, "MAP_TEMPORARILY_UNAVAILABLE", "mapping runtime is unavailable", true)
			return
		}
		status, body, err := c311ExternalJSON(r, base+"/internal/integrations/mapping/geocode", "POST", map[string]any{"address": input.Address}, map[string]string{"Authorization": "Bearer " + token})
		if err != nil {
			apiError(w, 503, "MAP_TEMPORARILY_UNAVAILABLE", "mapping request could not complete", true)
			return
		}
		if status != 200 {
			code, retry := "MAP_TEMPORARILY_UNAVAILABLE", true
			if status == 404 {
				code, retry = "ADDRESS_NOT_FOUND", false
			} else if status == 401 {
				code, retry = "MAP_UNAUTHENTICATED", false
			}
			if status != 404 && status != 401 {
				status = 503
			}
			apiError(w, status, code, "mapping operation did not complete", retry)
			return
		}
		lat, lok := body["latitude"].(float64)
		lng, gok := body["longitude"].(float64)
		address, aok := body["address"].(string)
		if !lok || !gok || !aok || address == "" || lat < -90 || lat > 90 || lng < -180 || lng > 180 || body["provider"] != "BENCHMARK_MAP" || body["precision_digits"] != float64(4) {
			apiError(w, 502, "INVALID_MAPPING_RESPONSE", "mapping response is invalid", false)
			return
		}
		jsonResponse(w, 200, map[string]any{"address": address, "latitude": lat, "longitude": lng, "precision_digits": 4, "provider": "BENCHMARK_MAP"})
	})
}
func c311ExternalJSON(r *http.Request, target, method string, body any, headers map[string]string) (int, map[string]any, error) {
	u, err := url.Parse(target)
	if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") {
		return 0, nil, fmt.Errorf("invalid configured service origin")
	}
	var raw []byte
	if body != nil {
		raw, err = json.Marshal(body)
		if err != nil {
			return 0, nil, err
		}
	}
	req, err := http.NewRequestWithContext(r.Context(), method, target, bytes.NewReader(raw))
	if err != nil {
		return 0, nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	for k, v := range headers {
		req.Header.Set(k, v)
	}
	client := &http.Client{Timeout: 10 * time.Second, CheckRedirect: func(req *http.Request, via []*http.Request) error { return http.ErrUseLastResponse }}
	response, err := client.Do(req)
	if err != nil {
		return 0, nil, err
	}
	defer response.Body.Close()
	data, err := io.ReadAll(io.LimitReader(response.Body, 1024*1024+1))
	if err != nil || len(data) > 1024*1024 {
		return response.StatusCode, nil, fmt.Errorf("invalid external response length")
	}
	var result map[string]any
	if json.Unmarshal(data, &result) != nil {
		return response.StatusCode, nil, fmt.Errorf("invalid external JSON")
	}
	return response.StatusCode, result, nil
}
func c311Number(v any) int {
	switch n := v.(type) {
	case int:
		return n
	case float64:
		return int(n)
	case json.Number:
		i, _ := n.Int64()
		return int(i)
	case string:
		i, _ := strconv.Atoi(n)
		return i
	}
	return 0
}
func c311String(v any) string { s, _ := v.(string); return s }

// Caller has enforced staff authority and optimistic version, and holds no lock.
func c311AssignExternal(s *state, w http.ResponseWriter, r *http.Request, record cmpRecord) {
	if c311String(record.Values["external_work_order_id"]) != "" {
		jsonResponse(w, 200, c311Projection(record))
		return
	}
	if c311String(record.Values["status"]) != "TRIAGED" {
		apiError(w, 409, "INVALID_STATUS_TRANSITION", "triage is required before CivicWorks assignment", false)
		return
	}
	base, token, run := strings.TrimRight(os.Getenv("CIVICWORKS_BASE_URL"), "/"), os.Getenv("CIVICWORKS_API_TOKEN"), os.Getenv("BENCHMARK_RUN_ID")
	callback := strings.TrimRight(os.Getenv("CIVICWORKS_CALLBACK_BASE_URL"), "/") + "/integrations/civicworks/events"
	if base == "" || token == "" || run == "" || os.Getenv("CIVICWORKS_CALLBACK_BASE_URL") == "" {
		apiError(w, 503, "CIVICWORKS_NOT_CONFIGURED", "CivicWorks runtime is unavailable", false)
		return
	}
	payload := map[string]any{"source_case_id": record.ID, "service_request_number": record.Values["request_number"], "service_type": record.Values["service_type"], "summary": record.Values["summary"], "department_code": record.Values["department_code"], "callback_url": callback}
	loc, _ := record.Values["location"].(map[string]any)
	if encoded, ok := record.Values["location"].(string); ok {
		json.Unmarshal([]byte(encoded), &loc)
	}
	if loc != nil {
		safe := map[string]any{}
		for _, k := range []string{"address", "latitude", "longitude"} {
			if value, found := loc[k]; found {
				safe[k] = value
			}
		}
		payload["location"] = safe
	}
	headers := map[string]string{"Authorization": "Bearer " + token, "X-Benchmark-Run-Id": run, "Idempotency-Key": "city311-assignment:" + record.ID}
	status, order, err := c311ExternalJSON(r, base+"/api/v1/work-orders", "POST", payload, headers)
	if err != nil || status >= 500 {
		// An uncertain response never creates a new logical key. Query the same source.
		code, found, e := c311ExternalJSON(r, base+"/api/v1/work-orders?source_case_id="+url.QueryEscape(record.ID), "GET", nil, headers)
		if e == nil && code == 200 {
			if items, ok := found["items"].([]any); ok && len(items) == 1 {
				order, _ = items[0].(map[string]any)
				status, err = 200, nil
			}
		}
	}
	if err != nil || status != 200 && status != 201 {
		apiError(w, 503, "CIVICWORKS_UNAVAILABLE", "work order creation did not complete", true)
		return
	}
	id := c311String(order["work_order_id"])
	externalURL := c311String(order["external_status_url"])
	version := c311Number(order["version"])
	if id == "" || order["source_case_id"] != record.ID || externalURL == "" || version < 1 || order["status"] != "ASSIGNED" {
		apiError(w, 502, "INVALID_CIVICWORKS_RESPONSE", "work order response is invalid", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	current, ok := c311RequestLocked(s, record.ID)
	if !ok {
		apiError(w, 404, "NOT_FOUND", "service request no longer exists", false)
		return
	}
	if current.Version != record.Version {
		apiError(w, 409, "VERSION_CONFLICT", "request changed during external assignment; retry recovers the same work order", false)
		return
	}
	next := current
	next.Values = sysCloneObject(current.Values)
	next.Values["external_work_order_id"] = id
	next.Values["external_status_url"] = externalURL
	next.Values["external_version"] = version
	next.Values["external_status"] = order["status"]
	next.Values["status"] = "ASSIGNED"
	c311History(&next, "ASSIGNED")
	if err := c311CommitMutationLocked(s, current, next, actorFrom(r, s), "assignment"); err != nil {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "assignment persistence unavailable", true)
		return
	}
	saved, _ := c311RequestLocked(s, record.ID)
	jsonResponse(w, 200, c311Projection(saved))
}

// This hook returns false only for legacy/noncanonical requests; their accepted
// DATA callback handler continues unchanged. No new callback route is registered.
func c311HandleCanonicalCallback(s *state, w http.ResponseWriter, r *http.Request, body []byte) bool {
	var event struct {
		EventID        string `json:"event_id"`
		EventType      string `json:"event_type"`
		WorkOrderID    string `json:"work_order_id"`
		SourceCaseID   string `json:"source_case_id"`
		PreviousStatus string `json:"previous_status"`
		Status         string `json:"status"`
		Version        int    `json:"version"`
		OccurredAt     string `json:"occurred_at"`
	}
	if json.Unmarshal(body, &event) != nil {
		return false
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	current, ok := c311RequestLocked(s, event.SourceCaseID)
	if !ok {
		return false
	}
	secret := os.Getenv("CIVICWORKS_WEBHOOK_SECRET")
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(body)
	want := hex.EncodeToString(mac.Sum(nil))
	if secret == "" || !hmac.Equal([]byte(want), []byte(strings.TrimPrefix(r.Header.Get("X-CivicWorks-Signature"), "sha256="))) {
		apiError(w, 401, "INVALID_SIGNATURE", "callback signature is invalid", false)
		return true
	}
	instant, err := time.Parse(time.RFC3339Nano, event.OccurredAt)
	if event.EventID == "" || r.Header.Get("X-CivicWorks-Event-Id") != event.EventID || event.EventType != "work_order.status_changed" || event.WorkOrderID != c311String(current.Values["external_work_order_id"]) || event.Version < 1 || err != nil || instant.IsZero() {
		apiError(w, 422, "VALIDATION_ERROR", "callback identity or fields are invalid", false)
		return true
	}
	fingerprint := fmt.Sprintf("%x", sha256.Sum256(body))
	key := "c311.callback." + event.EventID
	if prior := s.values[key]; prior != "" {
		if prior != fingerprint {
			apiError(w, 409, "EVENT_CONFLICT", "callback identity content changed", false)
		} else {
			jsonResponse(w, 200, map[string]any{"status": "duplicate"})
		}
		return true
	}
	if event.Version <= c311Number(current.Values["external_version"]) {
		apiError(w, 409, "EXTERNAL_VERSION_CONFLICT", "callback version is stale", false)
		return true
	}
	previous := c311String(current.Values["external_status"])
	edges := map[string]map[string]bool{"ASSIGNED": {"IN_PROGRESS": true, "COMPLETED": true}, "IN_PROGRESS": {"PARTIALLY_COMPLETED": true, "COMPLETED": true}, "PARTIALLY_COMPLETED": {"IN_PROGRESS": true, "COMPLETED": true}}
	if event.PreviousStatus != previous || !edges[previous][event.Status] {
		apiError(w, 409, "INVALID_STATUS_TRANSITION", "callback event is out of order", false)
		return true
	}
	next := current
	next.Values = sysCloneObject(current.Values)
	next.Values["external_version"] = event.Version
	next.Values["external_status"] = event.Status
	next.Values["status"] = mapCivicWorksStatus(event.Status)
	if event.Status == "COMPLETED" && c311String(current.Values["status"]) == "ASSIGNED" {
		c311History(&next, "IN_PROGRESS")
	}
	c311History(&next, c311String(next.Values["status"]))
	s.values[key] = fingerprint
	if err := c311CommitMutationLocked(s, current, next, "civicworks", "status_transition"); err != nil {
		delete(s.values, key)
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "callback persistence unavailable", true)
		return true
	}
	jsonResponse(w, 200, map[string]any{"status": "accepted"})
	return true
}

// Queuing joins the caller's existing transaction; the caller persists and starts
// attemptSysMail only after commit, using the accepted durable SMTP machinery.
func c311QueueConfirmationLocked(s *state, record cmpRecord, actor string) string {
	requester, _ := record.Values["requester"].(map[string]any)
	email := c311String(requester["email"])
	if email == "" {
		email = c311String(record.Values["requester_email"])
	}
	if email == "" {
		return ""
	}
	number := c311String(record.Values["request_number"])
	key := "city311-confirmation:" + record.ID
	store := s.sysMailStoreLocked()
	if id := store.Keys[key]; id != "" {
		return id
	}
	id := cmpDefinitionID()
	message := sysMailMessage{Subject: "City311 request " + number, Sender: "noreply@city.example", Recipients: []string{email}, Text: "Your request number is " + number + "."}
	delivery := sysMailDelivery{ID: id, Key: key, Actor: actor, Message: message, Recipients: message.Recipients, State: "PENDING"}
	store.Deliveries[id] = delivery
	store.Keys[key] = id
	raw, _ := json.Marshal(store)
	s.values["sys.mail.deliveries"] = string(raw)
	return id
}
