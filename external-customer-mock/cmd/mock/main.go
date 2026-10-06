package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/csv"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"mime"
	"mime/multipart"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

type workOrder struct {
	ID                   string    `json:"work_order_id"`
	SourceCaseID         string    `json:"source_case_id"`
	ServiceRequestNumber string    `json:"service_request_number"`
	ServiceType          string    `json:"service_type"`
	Summary              string    `json:"summary"`
	DepartmentCode       string    `json:"department_code"`
	FulfilmentSource     string    `json:"fulfilment_source"`
	Status               string    `json:"status"`
	Location             *location `json:"location,omitempty"`
	ExternalStatusURL    string    `json:"external_status_url"`
	Version              int       `json:"version"`
	CreatedAt            string    `json:"created_at"`
	UpdatedAt            string    `json:"updated_at"`
	CallbackURL          string    `json:"-"`
}
type location struct {
	Address   string  `json:"address"`
	Latitude  float64 `json:"latitude"`
	Longitude float64 `json:"longitude"`
}
type idemRecord struct {
	ID          string `json:"id"`
	Fingerprint string `json:"fingerprint"`
}
type statusEvent struct {
	EventID        string `json:"event_id"`
	EventType      string `json:"event_type"`
	WorkOrderID    string `json:"work_order_id"`
	SourceCaseID   string `json:"source_case_id"`
	PreviousStatus string `json:"previous_status"`
	Status         string `json:"status"`
	Version        int    `json:"version"`
	OccurredAt     string `json:"occurred_at"`
}
type delivery struct {
	EventID      string `json:"event_id"`
	Attempt      int    `json:"attempt"`
	Acknowledged bool   `json:"acknowledged"`
	Status       int    `json:"status,omitempty"`
	AttemptedAt  string `json:"attempted_at"`
}
type deliverySummary struct {
	PersistenceError bool `json:"persistence_error,omitempty"`
	Acknowledged     bool `json:"acknowledged"`
	Attempts         int  `json:"attempts"`
	Status           int  `json:"status,omitempty"`
}
type billingRecord struct {
	Balance  float64 `json:"balance"`
	Currency string  `json:"currency"`
}
type attachment struct {
	ID          string `json:"attachment_id"`
	WorkOrderID string `json:"work_order_id"`
	Filename    string `json:"filename"`
	ContentType string `json:"content_type"`
	Size        int64  `json:"size"`
	Content     string `json:"content,omitempty"`
	CreatedAt   string `json:"created_at"`
}
type message struct {
	ID             string `json:"id"`
	To             string `json:"to"`
	Subject        string `json:"subject"`
	Body           string `json:"body"`
	Status         string `json:"status"`
	CreatedAt      string `json:"created_at"`
	IdempotencyKey string `json:"idempotency_key,omitempty"`
}
type channelMessage struct {
	ID        string `json:"id"`
	Channel   string `json:"channel"`
	To        string `json:"to"`
	From      string `json:"from,omitempty"`
	Body      string `json:"body"`
	Template  string `json:"template,omitempty"`
	Status    string `json:"status"`
	CreatedAt string `json:"created_at"`
}
type callSession struct {
	ID        string `json:"call_id"`
	Phone     string `json:"phone"`
	Status    string `json:"status"`
	Digits    string `json:"digits,omitempty"`
	CreatedAt string `json:"created_at"`
}
type chatSession struct {
	ID        string           `json:"session_id"`
	Channel   string           `json:"channel"`
	Customer  string           `json:"customer"`
	Status    string           `json:"status"`
	Messages  []channelMessage `json:"messages"`
	CreatedAt string           `json:"created_at"`
}
type notificationTemplate struct {
	ID      string `json:"template_id"`
	Locale  string `json:"locale"`
	Subject string `json:"subject"`
	Body    string `json:"body"`
}
type state struct {
	sync.Mutex
	generation uint64
	committed  []byte
	stateData
}

type stateData struct {
	MappingObservations []mappingObservation   `json:"mapping_observations,omitempty"`
	Orders              map[string]workOrder   `json:"orders"`
	Idempotency         map[string]idemRecord  `json:"idempotency"`
	Messages            []message              `json:"messages"`
	Faults              map[string]bool        `json:"faults"`
	Next                int                    `json:"next"`
	NextEvent           int                    `json:"next_event"`
	Events              map[string]statusEvent `json:"events"`
	Deliveries          []delivery             `json:"deliveries"`
	SourceFingerprints  map[string]string      `json:"source_fingerprints"`
	// CallbackURLs persists callback destinations without exposing them in API work-order objects.
	CallbackURLs    map[string]string               `json:"callback_urls"`
	Billing         map[string]billingRecord        `json:"billing"`
	Attachments     map[string][]attachment         `json:"attachments"`
	ChannelMessages []channelMessage                `json:"channel_messages"`
	Calls           map[string]callSession          `json:"calls"`
	Chats           map[string]chatSession          `json:"chats"`
	Templates       map[string]notificationTemplate `json:"templates"`
	Open311         map[string]map[string]any       `json:"open311"`
}

var consumerToken = env("CIVICWORKS_API_TOKEN", "mock-consumer-token")
var controlToken = env("CIVICWORKS_CONTROL_TOKEN", env("MOCK_CONTROL_TOKEN", "mock-control-token"))
var runID = env("BENCHMARK_RUN_ID", "city311-local")
var webhookSecret = env("CIVICWORKS_WEBHOOK_SECRET", "mock-webhook-secret")
var clock = env("MOCK_CLOCK", "2026-08-20T10:00:00Z")

func env(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

func main() {
	s := &state{}
	if err := s.load(); err != nil {
		log.Fatal(err)
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, _ *http.Request) { jsonOut(w, 200, map[string]string{"status": "ok"}) })
	mux.HandleFunc("/api/v1/work-orders", s.workOrders)
	mux.HandleFunc("/api/v1/work-orders/", s.workOrder)
	mux.HandleFunc("/ui/work-orders/", s.externalUI)
	mux.HandleFunc("/civicworks/api/v1/work-orders", s.workOrders)
	mux.HandleFunc("/civicworks/api/v1/work-orders/", s.workOrder)
	mux.HandleFunc("/__fixture/v1/work-orders/", s.advance)
	mux.HandleFunc("/__fixture/v1/events/", s.eventsControl)
	mux.HandleFunc("/__fixture/v1/deliveries", s.deliveries)
	mux.HandleFunc("/map/v1/geocode", s.geocode)
	registerC311Mapping(s, mux)
	registerC311MailObserver(s, mux)
	registerC311Workflow(s, mux)
	if err := registerC311SMTPFault(mux); err != nil {
		log.Fatal(err)
	}
	mux.HandleFunc("/mail/v1/messages", s.mail)
	mux.HandleFunc("/sms/v1/messages", s.sms)
	mux.HandleFunc("/cti/v1/calls", s.cti)
	mux.HandleFunc("/cti/v1/calls/", s.cti)
	mux.HandleFunc("/ivr/v1/sessions", s.ivr)
	mux.HandleFunc("/chat/v1/sessions", s.chat)
	mux.HandleFunc("/chat/v1/sessions/", s.chat)
	mux.HandleFunc("/chatbot/v1/sessions", s.chat)
	mux.HandleFunc("/chatbot/v1/sessions/", s.chat)
	mux.HandleFunc("/social/v1/requests", s.social)
	mux.HandleFunc("/notifications/v1/templates", s.templates)
	mux.HandleFunc("/notifications/v1/deliveries", s.notify)
	mux.HandleFunc("/identity/.well-known/openid-configuration", func(w http.ResponseWriter, r *http.Request) {
		jsonOut(w, 200, map[string]string{"issuer": base(r) + "/identity", "token_endpoint": base(r) + "/identity/oauth/token"})
	})
	mux.HandleFunc("/identity/saml/metadata", s.samlMetadata)
	mux.HandleFunc("/identity/saml/sso", s.samlSSO)
	mux.HandleFunc("/__fixture/v1/appendix-seed", s.appendixSeed)
	mux.HandleFunc("/identity/oauth/token", s.token)
	mux.HandleFunc("/workflow/oauth/token", s.token)
	mux.HandleFunc("/workflow/api/v1/actions", s.workflow)
	mux.HandleFunc("/workflow/api/v1/actions/", s.workflow)
	mux.HandleFunc("/api/v1/actions/", s.workflow)
	mux.HandleFunc("/calendar/v1/events", s.calendar)
	mux.HandleFunc("/object/v1/objects/", s.object)
	mux.HandleFunc("/ips/v1/code-compliance", s.ips)
	mux.HandleFunc("/treekeeper/v1/open-cases", s.treekeeperOpen)
	mux.HandleFunc("/treekeeper/v1/completions", s.treekeeperComplete)
	mux.HandleFunc("/user-fee/v1/billing/", s.userFee)
	mux.HandleFunc("/munis/v1/health", s.munis)
	mux.HandleFunc("/arcgis/rest/services/311/FeatureServer/0/query", s.arcgisQuery)
	mux.HandleFunc("/open311/v2/requests", s.open311Requests)
	mux.HandleFunc("/soap/311", s.soap311)
	mux.HandleFunc("/attachments/v1/work-orders/", s.attachments)
	mux.HandleFunc("/export/v1/work-orders", s.exportWorkOrders)
	mux.HandleFunc("/backup/v1/snapshot", s.backup)
	mux.HandleFunc("/__fixture/v1/reset", s.reset)
	mux.HandleFunc("/__fixture/v1/faults", s.faults)
	mux.HandleFunc("/__fixture/v1/outage", s.outage)
	mux.HandleFunc("/__fixture/v1/snapshot", s.snapshot)
	addr := os.Getenv("MOCK_ADDR")
	if addr == "" {
		addr = ":8080"
	}
	log.Fatal(http.ListenAndServe(addr, requestID(mux)))
}

func base(r *http.Request) string {
	scheme := "http"
	if r.TLS != nil {
		scheme = "https"
	}
	return scheme + "://" + r.Host
}
func requestID(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Request-ID", "external-mock-request")
		next.ServeHTTP(w, r)
	})
}
func jsonOut(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}
func errorOut(w http.ResponseWriter, code int, err, msg string, retry bool) {
	jsonOut(w, code, map[string]any{"error": err, "message": msg, "retryable": retry})
}
func authError(r *http.Request) string {
	if r.Header.Get("Authorization") != "Bearer "+consumerToken {
		return "UNAUTHORIZED"
	}
	if r.Header.Get("X-Benchmark-Run-Id") != runID {
		return "RUN_SCOPE_MISMATCH"
	}
	return ""
}
func authorized(r *http.Request) bool { return authError(r) == "" }
func controlError(r *http.Request) string {
	if r.Header.Get("Authorization") != "Bearer "+controlToken {
		return "UNAUTHORIZED"
	}
	if r.Header.Get("X-Benchmark-Run-Id") != runID {
		return "RUN_SCOPE_MISMATCH"
	}
	return ""
}
func controlled(r *http.Request) bool { return controlError(r) == "" }
func requireControl(w http.ResponseWriter, r *http.Request) bool {
	if e := controlError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "control authorization failed", false)
		return false
	}
	// Read-only control observations have no request body. Requiring a JSON
	// Content-Type on GET made the documented snapshot endpoints fail for a
	// conventional authenticated GET request.
	if r.Method != http.MethodGet && r.Method != http.MethodHead && !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return false
	}
	return true
}
func requireJSON(r *http.Request) bool {
	media, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	return err == nil && media == "application/json"
}

func decodeSingleJSON(r *http.Request, v any) error {
	d := json.NewDecoder(r.Body)
	d.DisallowUnknownFields()
	if err := d.Decode(v); err != nil {
		return err
	}
	var extra any
	if err := d.Decode(&extra); err != io.EOF {
		return fmt.Errorf("expected one JSON value")
	}
	return nil
}

func requireMethod(w http.ResponseWriter, r *http.Request, method string) bool {
	if r.Method == method {
		return true
	}
	w.Header().Set("Allow", method)
	errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
	return false
}
func (s *state) unavailable(w http.ResponseWriter, service string) bool {
	s.Lock()
	bad := s.Faults[service]
	s.Unlock()
	if bad {
		errorOut(w, 503, "TEMPORARILY_UNAVAILABLE", "service "+service+" is temporarily unavailable", true)
		return true
	}
	return false
}

func (s *state) workOrders(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		c := 401
		if e == "RUN_SCOPE_MISMATCH" {
			c = 403
		}
		errorOut(w, c, e, "authentication failed", false)
		return
	}
	if !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return
	}
	if s.unavailable(w, "civicworks") {
		return
	}
	if r.Method == "GET" {
		source := r.URL.Query().Get("source_case_id")
		s.Lock()
		defer s.Unlock()
		items := []workOrder{}
		for _, o := range s.Orders {
			if source == "" || o.SourceCaseID == source {
				items = append(items, o)
			}
		}
		sort.Slice(items, func(i, j int) bool { return items[i].ID < items[j].ID })
		jsonOut(w, 200, map[string]any{"items": items})
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	key := strings.TrimSpace(r.Header.Get("Idempotency-Key"))
	if key == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "Idempotency-Key is required", false)
		return
	}
	var in struct {
		SourceCaseID         string    `json:"source_case_id"`
		ServiceRequestNumber string    `json:"service_request_number"`
		ServiceType          string    `json:"service_type"`
		Summary              string    `json:"summary"`
		DepartmentCode       string    `json:"department_code"`
		Location             *location `json:"location"`
		CallbackURL          string    `json:"callback_url"`
	}
	body, _ := io.ReadAll(r.Body)
	decoder := json.NewDecoder(bytes.NewReader(body))
	decoder.DisallowUnknownFields()
	if decoder.Decode(&in) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	var trailing any
	if decoder.Decode(&trailing) != io.EOF {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	for _, field := range []struct{ name, value string }{{"source_case_id", in.SourceCaseID}, {"service_request_number", in.ServiceRequestNumber}, {"service_type", in.ServiceType}, {"summary", in.Summary}, {"department_code", in.DepartmentCode}} {
		if strings.TrimSpace(field.value) == "" {
			errorOut(w, 422, "VALIDATION_ERROR", field.name+" is required", false)
			return
		}
	}
	if in.CallbackURL != "" {
		u, err := url.Parse(in.CallbackURL)
		if err != nil || (u.Scheme != "http" && u.Scheme != "https") || u.Host == "" {
			errorOut(w, 422, "VALIDATION_ERROR", "callback_url must be an absolute HTTP or HTTPS URL", false)
			return
		}
	}
	// Hash the decoded public contract rather than raw JSON. This treats member
	// ordering and insignificant whitespace as equivalent and excludes no
	// undeclared input because unknown fields are rejected above.
	cb, _ := json.Marshal(in)
	fp := fingerprint(cb)
	s.Lock()
	if rec, ok := s.Idempotency[key]; ok {
		if rec.Fingerprint != fp {
			s.Unlock()
			errorOut(w, 409, "IDEMPOTENCY_CONFLICT", "The idempotency key has already been used with different content.", false)
			return
		}
		o := s.Orders[rec.ID]
		s.Unlock()
		jsonOut(w, 200, o)
		return
	}
	for _, existing := range s.Orders {
		if existing.SourceCaseID == in.SourceCaseID {
			if s.SourceFingerprints[existing.SourceCaseID] == fp {
				s.Idempotency[key] = idemRecord{ID: existing.ID, Fingerprint: fp}
				if !s.persistLocked(w) {
					s.Unlock()
					return
				}
				s.Unlock()
				jsonOut(w, 200, existing)
				return
			}
			s.Unlock()
			errorOut(w, 409, "SOURCE_CASE_CONFLICT", "a work order already exists for this source case", false)
			return
		}
	}
	id := fmt.Sprintf("WO-%06d", s.Next)
	s.Next++
	createdAt := clock
	if t, err := time.Parse(time.RFC3339, clock); err == nil {
		createdAt = t.Add(time.Duration(s.Next-2) * time.Second).UTC().Format(time.RFC3339)
	}
	o := workOrder{ID: id, SourceCaseID: in.SourceCaseID, ServiceRequestNumber: in.ServiceRequestNumber, ServiceType: in.ServiceType, Summary: in.Summary, DepartmentCode: in.DepartmentCode, FulfilmentSource: "CIVICWORKS", Status: "ASSIGNED", Location: in.Location, ExternalStatusURL: base(r) + "/ui/work-orders/" + id, Version: 1, CreatedAt: createdAt, UpdatedAt: createdAt, CallbackURL: in.CallbackURL}
	s.Orders[id] = o
	s.SourceFingerprints[in.SourceCaseID] = fp
	s.CallbackURLs[id] = in.CallbackURL
	s.Idempotency[key] = idemRecord{ID: id, Fingerprint: fp}
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, o)
}
func (s *state) workOrder(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		c := 401
		if e == "RUN_SCOPE_MISMATCH" {
			c = 403
		}
		errorOut(w, c, e, "authentication failed", false)
		return
	}
	if !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return
	}
	if s.unavailable(w, "civicworks") {
		return
	}
	if r.Method == http.MethodPost && strings.HasSuffix(r.URL.Path, "/status") {
		id := strings.TrimPrefix(strings.TrimPrefix(r.URL.Path, "/civicworks/api/v1/work-orders/"), "/api/v1/work-orders/")
		s.advanceOrder(w, r, strings.TrimSuffix(id, "/status"))
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	id := r.URL.Path
	id = strings.TrimPrefix(id, "/civicworks/api/v1/work-orders/")
	id = strings.TrimPrefix(id, "/api/v1/work-orders/")
	s.Lock()
	o, ok := s.Orders[id]
	s.Unlock()
	if !ok {
		errorOut(w, 404, "WORK_ORDER_NOT_FOUND", "work order not found", false)
		return
	}
	jsonOut(w, 200, o)
}

func (s *state) externalUI(w http.ResponseWriter, r *http.Request) {
	id := strings.TrimPrefix(r.URL.Path, "/ui/work-orders/")
	s.Lock()
	o, ok := s.Orders[id]
	s.Unlock()
	if !ok {
		errorOut(w, 404, "WORK_ORDER_NOT_FOUND", "work order not found", false)
		return
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	fmt.Fprintf(w, "<!doctype html><html><head><title>Work order %s</title></head><body><h1>Work order %s</h1><p>Status: %s</p><p>Version: %d</p></body></html>", o.ID, o.ID, o.Status, o.Version)
}
func fingerprint(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }

var transitions = map[string]map[string]bool{"ASSIGNED": {"IN_PROGRESS": true, "COMPLETED": true}, "IN_PROGRESS": {"PARTIALLY_COMPLETED": true, "COMPLETED": true}, "PARTIALLY_COMPLETED": {"IN_PROGRESS": true, "COMPLETED": true}}

func (s *state) advance(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	id := strings.TrimPrefix(r.URL.Path, "/__fixture/v1/work-orders/")
	id = strings.TrimSuffix(id, "/advance")
	id = strings.TrimSuffix(id, "/status")
	s.advanceOrder(w, r, id)
}

// Consumer status mutations use the same durable lifecycle as private fixture
// advancement; consumer credentials never acquire fixture-administration rights.
func (s *state) advanceOrder(w http.ResponseWriter, r *http.Request, id string) {
	var in struct {
		Status string `json:"status"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.Status == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "status is required", false)
		return
	}
	s.Lock()
	o, ok := s.Orders[id]
	if !ok {
		s.Unlock()
		errorOut(w, 404, "WORK_ORDER_NOT_FOUND", "work order not found", false)
		return
	}
	if !transitions[o.Status][in.Status] {
		s.Unlock()
		errorOut(w, 409, "INVALID_STATUS_TRANSITION", "invalid status transition", false)
		return
	}
	previous := o.Status
	o.Status = in.Status
	o.Version++
	if t, e := time.Parse(time.RFC3339, o.UpdatedAt); e == nil {
		o.UpdatedAt = t.Add(5 * time.Minute).UTC().Format(time.RFC3339)
	} else {
		o.UpdatedAt = clock
	}
	s.Orders[id] = o
	// Allocate and persist the event before delivery so redelivery can reuse exact bytes.
	eid := fmt.Sprintf("EVT-%06d", s.NextEvent)
	s.NextEvent++
	ev := statusEvent{EventID: eid, EventType: "work_order.status_changed", WorkOrderID: o.ID, SourceCaseID: o.SourceCaseID, PreviousStatus: previous, Status: in.Status, Version: o.Version, OccurredAt: o.UpdatedAt}
	s.Events[eid] = ev
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	generation := s.generation
	s.Unlock()
	sum := deliverySummary{}
	if o.CallbackURL != "" {
		sum = s.deliver(ev, o.CallbackURL, generation)
	}
	jsonOut(w, 200, map[string]any{"work_order": o, "event": ev, "delivery": sum})
}
func (s *state) deliver(ev statusEvent, callbackURL string, expectedGeneration ...uint64) deliverySummary {
	s.Lock()
	generation := s.generation
	if len(expectedGeneration) > 0 {
		generation = expectedGeneration[0]
	}
	s.Unlock()
	// A redirect is a non-2xx failure at the configured destination, not an ACK.
	client := &http.Client{Timeout: 5 * time.Second, CheckRedirect: func(_ *http.Request, _ []*http.Request) error { return http.ErrUseLastResponse }}
	b, _ := json.Marshal(ev)
	mac := hmac.New(sha256.New, []byte(webhookSecret))
	mac.Write(b)
	sig := "sha256=" + hex.EncodeToString(mac.Sum(nil))
	sum := deliverySummary{}
	for i, d := range []time.Duration{0, time.Second, 5 * time.Second} {
		if d > 0 {
			time.Sleep(d)
		}
		s.Lock()
		stale := generation != s.generation
		s.Unlock()
		if stale {
			return sum
		}
		sum.Attempts = i + 1
		req, err := http.NewRequest("POST", callbackURL, bytes.NewReader(b))
		if err != nil {
			return sum
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("X-CivicWorks-Event-Id", ev.EventID)
		req.Header.Set("X-CivicWorks-Signature", sig)
		resp, e := client.Do(req)
		status := 0
		if resp != nil {
			status = resp.StatusCode
		}
		ack := e == nil && status >= 200 && status < 300
		s.Lock()
		if generation != s.generation {
			s.Unlock()
			if resp != nil {
				resp.Body.Close()
			}
			return sum
		}
		s.Deliveries = append(s.Deliveries, delivery{EventID: ev.EventID, Attempt: i + 1, Acknowledged: ack, Status: status, AttemptedAt: ev.OccurredAt})
		if err := s.saveLocked(); err != nil {
			s.Unlock()
			if resp != nil {
				resp.Body.Close()
			}
			sum.PersistenceError = true
			return sum
		}
		s.Unlock()
		sum.Status = status
		if ack {
			resp.Body.Close()
			sum.Acknowledged = true
			return sum
		}
		if resp != nil {
			resp.Body.Close()
		}
	}
	return sum
}
func (s *state) geocode(w http.ResponseWriter, r *http.Request) {
	if !authorized(r) {
		jsonOut(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
		return
	}
	if s.unavailable(w, "map") {
		return
	}
	if r.Method != http.MethodGet {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	q := r.URL.Query().Get("q")
	if q == "" {
		jsonOut(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
		return
	}
	h := sha256.Sum256([]byte(q))
	jsonOut(w, 200, map[string]any{"query": q, "address": "1 Main St, Example City", "latitude": 40.7128, "longitude": -74.0060, "normalized_hash": hex.EncodeToString(h[:8])})
}
func (s *state) mail(w http.ResponseWriter, r *http.Request) {
	if !authorized(r) {
		jsonOut(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
		return
	}
	if s.unavailable(w, "mail") {
		return
	}
	if r.Method == "GET" {
		s.Lock()
		m := append([]message(nil), s.Messages...)
		s.Unlock()
		jsonOut(w, 200, map[string]any{"items": m})
		return
	}
	if r.Method != http.MethodPost {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	if !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return
	}
	var in struct{ To, Subject, Body string }
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.To == "" {
		jsonOut(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
		return
	}
	s.Lock()
	key := r.Header.Get("Idempotency-Key")
	if key != "" {
		for _, old := range s.Messages {
			if old.IdempotencyKey == key {
				s.Unlock()
				jsonOut(w, 200, old)
				return
			}
		}
	}
	m := message{ID: fmt.Sprintf("MSG-%03d", len(s.Messages)+1), To: in.To, Subject: in.Subject, Body: in.Body, Status: "DELIVERED", CreatedAt: clock, IdempotencyKey: key}
	s.Messages = append(s.Messages, m)
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, m)
}
func (s *state) token(w http.ResponseWriter, r *http.Request) {
	if r.Method != "POST" {
		jsonOut(w, 405, map[string]string{"error": "METHOD_NOT_ALLOWED"})
		return
	}
	jsonOut(w, 200, map[string]string{"access_token": "mock-access-token", "token_type": "Bearer", "expires_in": "3600"})
}

func (s *state) samlMetadata(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	w.Header().Set("Content-Type", "application/samlmetadata+xml")
	_, _ = fmt.Fprintf(w, `<EntityDescriptor entityID="%s/identity/saml"><IDPSSODescriptor><SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST" Location="%s/identity/saml/sso"/></IDPSSODescriptor></EntityDescriptor>`, base(r), base(r))
}

func (s *state) samlSSO(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet && r.Method != http.MethodPost {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	email := r.URL.Query().Get("email")
	if email == "" {
		email = "staff@example.test"
	}
	assertion := fmt.Sprintf(`<Assertion><Subject><NameID>%s</NameID></Subject><AttributeStatement><Attribute Name="email"><AttributeValue>%s</AttributeValue></Attribute><Attribute Name="role"><AttributeValue>staff</AttributeValue></Attribute></AttributeStatement></Assertion>`, email, email)
	encoded := base64.StdEncoding.EncodeToString([]byte(assertion))
	jsonOut(w, 200, map[string]any{"saml_response": encoded, "relay_state": r.URL.Query().Get("RelayState"), "email": email, "provider": "city311-saml-fixture"})
}

func (s *state) appendixSeed(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	jsonOut(w, 200, map[string]any{"seed": "appendix-15.2", "version": "2026-08-20", "roles": []string{"platform-admin", "department-manager", "service-agent", "constituent"}, "users": []map[string]string{{"email": "staff@example.test", "role": "service-agent", "department": "PUBLIC_WORKS", "district": "D1"}, {"email": "manager@example.test", "role": "department-manager", "department": "PUBLIC_WORKS", "district": "D1"}}, "requests": []map[string]any{{"id": "REQ-000001", "request_number": "C311-000001", "status": "SUBMITTED", "department": "PUBLIC_WORKS", "district": "D1", "owner": "staff@example.test"}}, "locales": []string{"en", "es", "vi"}, "published_content": map[string]string{"portal.title": "City 311"}})
}

func (s *state) channelAuth(w http.ResponseWriter, r *http.Request, service string) bool {
	if e := authError(r); e != "" {
		c := 401
		if e == "RUN_SCOPE_MISMATCH" {
			c = 403
		}
		errorOut(w, c, e, "authentication failed", false)
		return false
	}
	if r.Method != http.MethodGet && r.Method != http.MethodHead && !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return false
	}
	return !s.unavailable(w, service)
}
func (s *state) sms(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "sms") {
		return
	}
	if r.Method == "GET" {
		s.Lock()
		out := append([]channelMessage(nil), s.ChannelMessages...)
		s.Unlock()
		jsonOut(w, 200, map[string]any{"items": out})
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var raw map[string]any
	if json.NewDecoder(r.Body).Decode(&raw) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	to, _ := raw["to"].(string)
	body, _ := raw["body"].(string)
	tpl, _ := raw["template"].(string)
	if to == "" || body == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "to and body are required", false)
		return
	}
	s.Lock()
	id := fmt.Sprintf("SMS-%06d", len(s.ChannelMessages)+1)
	m := channelMessage{ID: id, Channel: "sms", To: to, Body: body, Template: tpl, Status: "SENT", CreatedAt: clock}
	s.ChannelMessages = append(s.ChannelMessages, m)
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, m)
}
func (s *state) cti(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "cti") {
		return
	}
	path := strings.TrimPrefix(r.URL.Path, "/cti/v1/calls/")
	if path != "" && path != "/cti/v1/calls" {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		id := strings.TrimSuffix(path, "/")
		s.Lock()
		c, ok := s.Calls[id]
		s.Unlock()
		if !ok {
			errorOut(w, 404, "CALL_NOT_FOUND", "call not found", false)
			return
		}
		jsonOut(w, 200, c)
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var in struct {
		Phone string `json:"phone"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.Phone == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "phone is required", false)
		return
	}
	s.Lock()
	id := fmt.Sprintf("CALL-%06d", len(s.Calls)+1)
	c := callSession{ID: id, Phone: in.Phone, Status: "RINGING", CreatedAt: clock}
	s.Calls[id] = c
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, c)
}
func (s *state) ivr(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "ivr") {
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var in struct {
		Phone  string `json:"phone"`
		Digits string `json:"digits"`
	}
	var raw map[string]any
	if json.NewDecoder(r.Body).Decode(&raw) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	in.Phone, _ = raw["phone"].(string)
	in.Digits, _ = raw["digits"].(string)
	if in.Phone == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "phone is required", false)
		return
	}
	s.Lock()
	id := fmt.Sprintf("IVR-%06d", len(s.Calls)+1)
	c := callSession{ID: id, Phone: in.Phone, Digits: in.Digits, Status: "COMPLETED", CreatedAt: clock}
	s.Calls[id] = c
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, map[string]any{"session": c, "menu": "main", "selection": in.Digits})
}
func (s *state) chat(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "chat") {
		return
	}
	path := strings.TrimPrefix(r.URL.Path, "/chat/v1/sessions/")
	if path == r.URL.Path {
		path = strings.TrimPrefix(r.URL.Path, "/chatbot/v1/sessions/")
	}
	if r.URL.Path == "/chat/v1/sessions" || r.URL.Path == "/chatbot/v1/sessions" {
		path = ""
	}
	if path != "" && path != "/chat/v1/sessions" {
		id := strings.TrimSuffix(path, "/")
		if r.Method != "POST" {
			errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
			return
		}
		var in struct {
			Body string `json:"body"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.Body == "" {
			errorOut(w, 422, "VALIDATION_ERROR", "body is required", false)
			return
		}
		s.Lock()
		c, ok := s.Chats[id]
		if !ok {
			s.Unlock()
			errorOut(w, 404, "CHAT_NOT_FOUND", "chat session not found", false)
			return
		}
		m := channelMessage{ID: fmt.Sprintf("CHATMSG-%06d", len(c.Messages)+1), Channel: "chat", Body: in.Body, Status: "RECEIVED", CreatedAt: clock}
		c.Messages = append(c.Messages, m)
		s.Chats[id] = c
		if !s.persistLocked(w) {
			s.Unlock()
			return
		}
		s.Unlock()
		jsonOut(w, 201, m)
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var in struct {
		Customer string `json:"customer"`
		Channel  string `json:"channel"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.Customer == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "customer is required", false)
		return
	}
	if in.Channel == "" {
		in.Channel = "web-chat"
		if strings.HasPrefix(r.URL.Path, "/chatbot/") {
			in.Channel = "chatbot"
		}
	}
	s.Lock()
	id := fmt.Sprintf("CHAT-%06d", len(s.Chats)+1)
	c := chatSession{ID: id, Customer: in.Customer, Channel: in.Channel, Status: "OPEN", Messages: []channelMessage{}, CreatedAt: clock}
	s.Chats[id] = c
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, c)
}
func (s *state) social(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "social") {
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var in struct {
		Platform   string `json:"platform"`
		ExternalID string `json:"external_id"`
		Text       string `json:"text"`
	}
	var raw map[string]any
	if json.NewDecoder(r.Body).Decode(&raw) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	in.Platform, _ = raw["platform"].(string)
	in.ExternalID, _ = raw["external_id"].(string)
	in.Text, _ = raw["text"].(string)
	if in.Platform == "" || in.ExternalID == "" || in.Text == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "platform, external_id and text are required", false)
		return
	}
	jsonOut(w, 201, map[string]any{"request_id": "SOC-000001", "platform": in.Platform, "external_id": in.ExternalID, "status": "RECEIVED", "text": in.Text})
}
func (s *state) templates(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "notifications") {
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.Lock()
	items := make([]notificationTemplate, 0, len(s.Templates))
	for _, t := range s.Templates {
		items = append(items, t)
	}
	s.Unlock()
	sort.Slice(items, func(i, j int) bool { return items[i].ID < items[j].ID })
	jsonOut(w, 200, map[string]any{"items": items})
}
func (s *state) notify(w http.ResponseWriter, r *http.Request) {
	if !s.channelAuth(w, r, "notifications") {
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var raw map[string]any
	var in struct{ Channel, To, Template, CaseID, Status string }
	if json.NewDecoder(r.Body).Decode(&raw) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	in.Channel, _ = raw["channel"].(string)
	in.To, _ = raw["to"].(string)
	in.Template, _ = raw["template"].(string)
	in.CaseID, _ = raw["case_id"].(string)
	in.Status, _ = raw["status"].(string)
	if in.Channel == "" || in.To == "" || in.Template == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "channel, to and template are required", false)
		return
	}
	s.Lock()
	t, ok := s.Templates[in.Template]
	s.Unlock()
	if !ok {
		errorOut(w, 404, "TEMPLATE_NOT_FOUND", "notification template not found", false)
		return
	}
	body := strings.ReplaceAll(strings.ReplaceAll(t.Body, "{{case_id}}", in.CaseID), "{{status}}", in.Status)
	jsonOut(w, 202, map[string]any{"delivery_id": "NTF-000001", "channel": in.Channel, "to": in.To, "template_id": t.ID, "locale": t.Locale, "subject": t.Subject, "body": body, "status": "QUEUED"})
}
func (s *state) workflow(w http.ResponseWriter, r *http.Request) {
	if r.Header.Get("Authorization") != "Bearer mock-access-token" || r.Header.Get("X-Benchmark-Run-Id") != runID {
		jsonOut(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
		return
	}
	if r.Method != http.MethodPost || r.Header.Get("Idempotency-Key") == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "idempotency key is required", false)
		return
	}
	var in struct {
		Action    string         `json:"action"`
		RequestID string         `json:"request_id"`
		Payload   map[string]any `json:"payload"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.Action == "" || in.RequestID != r.Header.Get("Idempotency-Key") || in.Payload == nil {
		errorOut(w, 422, "VALIDATION_ERROR", "workflow action body is invalid", false)
		return
	}
	jsonOut(w, 200, map[string]string{"status": "accepted", "action": "http-workflow"})
}
func (s *state) calendar(w http.ResponseWriter, r *http.Request) {
	if !authorized(r) {
		jsonOut(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
		return
	}
	w.Header().Set("Content-Type", "text/calendar; charset=utf-8")
	_, _ = w.Write([]byte("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nEND:VCALENDAR\r\n"))
}
func (s *state) object(w http.ResponseWriter, r *http.Request) {
	if !authorized(r) {
		jsonOut(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
		return
	}
	if r.Method == "PUT" {
		jsonOut(w, 201, map[string]string{"status": "stored"})
		return
	}
	jsonOut(w, 200, map[string]string{"status": "available"})
}

// The following endpoints model the named Buffalo legacy boundaries from the RFP.
// They are deterministic protocol fixtures, not implementations of those products.
func (s *state) ips(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	caseID := r.URL.Query().Get("case_id")
	if caseID == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "case_id is required", false)
		return
	}
	jsonOut(w, 200, map[string]any{"case_id": caseID, "compliance_status": "NO_OPEN_VIOLATION", "inspections": []any{}})
}
func (s *state) treekeeperOpen(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.Lock()
	items := make([]map[string]any, 0)
	for _, o := range s.Orders {
		if o.Status != "COMPLETED" {
			items = append(items, map[string]any{"case_id": o.SourceCaseID, "status": "OPEN", "service_type": o.ServiceType, "work_order_id": o.ID})
		}
	}
	s.Unlock()
	sort.Slice(items, func(i, j int) bool {
		return fmt.Sprint(items[i]["work_order_id"]) < fmt.Sprint(items[j]["work_order_id"])
	})
	// Keep one deterministic legacy fixture available before CRM has any orders.
	if len(items) == 0 {
		items = append(items, map[string]any{"case_id": "legacy-tree-001", "status": "OPEN", "species": "MATURE_TREE"})
	}
	jsonOut(w, 200, map[string]any{"items": items})
}
func (s *state) treekeeperComplete(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var in struct {
		CaseID string `json:"case_id"`
	}
	if json.NewDecoder(r.Body).Decode(&in) != nil || in.CaseID == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "case_id is required", false)
		return
	}
	// Treekeeper completion is the inbound half of the bi-directional integration:
	// close the matching CRM work order when one exists.
	var closed *workOrder
	var callback string
	var previousStatus string
	alreadyCompleted := false
	s.Lock()
	for id, o := range s.Orders {
		if o.ID == in.CaseID || o.SourceCaseID == in.CaseID {
			previousStatus = o.Status
			if o.Status == "COMPLETED" {
				alreadyCompleted = true
			} else {
				o.Status = "COMPLETED"
				o.Version++
				if t, e := time.Parse(time.RFC3339, o.UpdatedAt); e == nil {
					o.UpdatedAt = t.Add(5 * time.Minute).UTC().Format(time.RFC3339)
				}
			}
			s.Orders[id] = o
			c := o.CallbackURL
			callback = c
			copy := o
			closed = &copy
			break
		}
	}
	if closed != nil {
		var ev statusEvent
		if !alreadyCompleted {
			eid := fmt.Sprintf("EVT-%06d", s.NextEvent)
			s.NextEvent++
			ev = statusEvent{EventID: eid, EventType: "work_order.status_changed", WorkOrderID: closed.ID, SourceCaseID: closed.SourceCaseID, PreviousStatus: previousStatus, Status: "COMPLETED", Version: closed.Version, OccurredAt: closed.UpdatedAt}
			s.Events[eid] = ev
		}
		if !s.persistLocked(w) {
			s.Unlock()
			return
		}
		generation := s.generation
		s.Unlock()
		if callback != "" && !alreadyCompleted {
			_ = s.deliver(ev, callback, generation)
		}
	} else {
		s.Unlock()
	}
	jsonOut(w, 200, map[string]any{"case_id": in.CaseID, "status": "COMPLETED", "crm_update_required": closed == nil, "crm_work_order": closed})
}
func (s *state) userFee(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	caseID := strings.TrimPrefix(r.URL.Path, "/user-fee/v1/billing/")
	if caseID == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "case_id is required", false)
		return
	}
	if r.Method == "GET" {
		s.Lock()
		rec, ok := s.Billing[caseID]
		s.Unlock()
		if !ok {
			rec = billingRecord{Balance: 0, Currency: "USD"}
		}
		jsonOut(w, 200, map[string]any{"case_id": caseID, "balance": rec.Balance, "currency": rec.Currency, "status": "CURRENT"})
		return
	}
	if r.Method == "PUT" {
		if !requireJSON(r) {
			errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/json", false)
			return
		}
		var in struct {
			Balance *float64 `json:"balance"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.Balance == nil {
			errorOut(w, 422, "VALIDATION_ERROR", "balance is required", false)
			return
		}
		s.Lock()
		s.Billing[caseID] = billingRecord{Balance: *in.Balance, Currency: "USD"}
		if !s.persistLocked(w) {
			s.Unlock()
			return
		}
		s.Unlock()
		jsonOut(w, 200, map[string]any{"case_id": caseID, "balance": *in.Balance, "currency": "USD", "status": "UPDATED"})
		return
	}
	errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
}
func (s *state) munis(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	jsonOut(w, 200, map[string]string{"status": "ok", "system": "MUNIS"})
}

// arcgisQuery is a deterministic ArcGIS REST feature query fixture. It exposes
// only observable feature data and never attempts to emulate ArcGIS storage.
func (s *state) arcgisQuery(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	if s.unavailable(w, "arcgis") {
		return
	}
	where := r.URL.Query().Get("where")
	if where == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "where is required", false)
		return
	}
	s.Lock()
	features := make([]map[string]any, 0, len(s.Orders))
	for _, o := range s.Orders {
		features = append(features, map[string]any{"attributes": map[string]any{"work_order_id": o.ID, "source_case_id": o.SourceCaseID, "status": o.Status, "service_type": o.ServiceType}, "geometry": map[string]any{"x": o.LocationLongitude(), "y": o.LocationLatitude()}})
	}
	s.Unlock()
	sort.Slice(features, func(i, j int) bool {
		return fmt.Sprint(features[i]["attributes"].(map[string]any)["work_order_id"]) < fmt.Sprint(features[j]["attributes"].(map[string]any)["work_order_id"])
	})
	jsonOut(w, 200, map[string]any{"objectIdFieldName": "work_order_id", "geometryType": "esriGeometryPoint", "spatialReference": map[string]any{"wkid": 4326}, "features": features})
}

func (o workOrder) LocationLatitude() float64 {
	if o.Location == nil {
		return 0
	}
	return o.Location.Latitude
}
func (o workOrder) LocationLongitude() float64 {
	if o.Location == nil {
		return 0
	}
	return o.Location.Longitude
}

func (s *state) open311Requests(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if s.unavailable(w, "open311") {
		return
	}
	if r.Method == "GET" {
		id := r.URL.Query().Get("request_id")
		s.Lock()
		items := make([]map[string]any, 0)
		for _, v := range s.Open311 {
			if id == "" || fmt.Sprint(v["service_request_id"]) == id {
				items = append(items, v)
			}
		}
		s.Unlock()
		sort.Slice(items, func(i, j int) bool {
			return fmt.Sprint(items[i]["service_request_id"]) < fmt.Sprint(items[j]["service_request_id"])
		})
		jsonOut(w, 200, items)
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	if !strings.HasPrefix(strings.ToLower(r.Header.Get("Content-Type")), "application/x-www-form-urlencoded") && !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "Content-Type must be application/x-www-form-urlencoded or application/json", false)
		return
	}
	var in map[string]any
	if requireJSON(r) {
		if json.NewDecoder(r.Body).Decode(&in) != nil {
			errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
			return
		}
	} else {
		_ = r.ParseForm()
		in = map[string]any{}
		for _, k := range []string{"service_code", "description", "lat", "long", "address_string"} {
			in[k] = r.Form.Get(k)
		}
	}
	for _, k := range []string{"service_code", "description"} {
		value, ok := in[k].(string)
		if !ok || strings.TrimSpace(value) == "" {
			errorOut(w, 422, "VALIDATION_ERROR", k+" is required", false)
			return
		}
	}
	s.Lock()
	id := fmt.Sprintf("311-%06d", len(s.Open311)+1)
	in["service_request_id"] = id
	in["status"] = "open"
	in["service_notice"] = "Request accepted"
	s.Open311[id] = in
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, []map[string]any{in})
}

func (s *state) soap311(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "POST" || !strings.Contains(strings.ToLower(r.Header.Get("Content-Type")), "xml") {
		errorOut(w, 422, "VALIDATION_ERROR", "SOAP POST requires an XML content type", false)
		return
	}
	b, _ := io.ReadAll(r.Body)
	text := string(b)
	if !strings.Contains(text, "GetWorkOrder") && !strings.Contains(text, "SubmitRequest") {
		w.Header().Set("Content-Type", "text/xml; charset=utf-8")
		w.WriteHeader(500)
		_, _ = w.Write([]byte("<Fault><Code>UNSUPPORTED_OPERATION</Code></Fault>"))
		return
	}
	w.Header().Set("Content-Type", "text/xml; charset=utf-8")
	_, _ = w.Write([]byte("<?xml version=\"1.0\"?><soap:Envelope xmlns:soap=\"http://schemas.xmlsoap.org/soap/envelope/\"><soap:Body><SubmitRequestResponse><status>ACCEPTED</status><request_id>SOAP-000001</request_id></SubmitRequestResponse></soap:Body></soap:Envelope>"))
}

func (s *state) attachments(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	id := strings.TrimPrefix(r.URL.Path, "/attachments/v1/work-orders/")
	id = strings.TrimSuffix(id, "/attachments")
	if id == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "work_order_id is required", false)
		return
	}
	s.Lock()
	_, exists := s.Orders[id]
	s.Unlock()
	if !exists {
		errorOut(w, 404, "WORK_ORDER_NOT_FOUND", "work order not found", false)
		return
	}
	if r.Method == "GET" {
		s.Lock()
		items := append([]attachment(nil), s.Attachments[id]...)
		s.Unlock()
		jsonOut(w, 200, map[string]any{"items": items})
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	var filename, ctype, content string
	var size int64
	if strings.HasPrefix(strings.ToLower(r.Header.Get("Content-Type")), "multipart/") {
		if err := r.ParseMultipartForm(5 << 20); err != nil {
			errorOut(w, 422, "VALIDATION_ERROR", "invalid multipart body", false)
			return
		}
		defer r.MultipartForm.RemoveAll()
		var f *multipart.FileHeader
		for _, fs := range r.MultipartForm.File {
			if len(fs) > 0 {
				f = fs[0]
				break
			}
		}
		if f == nil {
			errorOut(w, 422, "VALIDATION_ERROR", "file is required", false)
			return
		}
		filename = f.Filename
		ctype = f.Header.Get("Content-Type")
		size = f.Size
		content = "uploaded"
	} else {
		var in struct {
			Filename    string `json:"filename"`
			ContentType string `json:"content_type"`
			Content     string `json:"content"`
			Size        int64  `json:"size"`
		}
		if json.NewDecoder(r.Body).Decode(&in) != nil || in.Filename == "" {
			errorOut(w, 422, "VALIDATION_ERROR", "filename is required", false)
			return
		}
		filename = in.Filename
		ctype = in.ContentType
		content = in.Content
		size = in.Size
	}
	s.Lock()
	a := attachment{ID: fmt.Sprintf("ATT-%06d", len(s.Attachments[id])+1), WorkOrderID: id, Filename: filename, ContentType: ctype, Size: size, Content: content, CreatedAt: clock}
	s.Attachments[id] = append(s.Attachments[id], a)
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 201, a)
}

func (s *state) exportWorkOrders(w http.ResponseWriter, r *http.Request) {
	if e := authError(r); e != "" {
		code := 401
		if e == "RUN_SCOPE_MISMATCH" {
			code = 403
		}
		errorOut(w, code, e, "authentication failed", false)
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	if s.unavailable(w, "export") {
		return
	}
	s.Lock()
	items := make([]workOrder, 0, len(s.Orders))
	for _, o := range s.Orders {
		items = append(items, o)
	}
	s.Unlock()
	sort.Slice(items, func(i, j int) bool { return items[i].ID < items[j].ID })
	if strings.EqualFold(r.URL.Query().Get("format"), "csv") {
		w.Header().Set("Content-Type", "text/csv")
		writer := csv.NewWriter(w)
		_ = writer.Write([]string{"work_order_id", "source_case_id", "status"})
		for _, o := range items {
			_ = writer.Write([]string{o.ID, o.SourceCaseID, o.Status})
		}
		writer.Flush()
		return
	}
	jsonOut(w, 200, map[string]any{"items": items})
}

func (s *state) backup(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.Lock()
	defer s.Unlock()
	jsonOut(w, 200, map[string]any{"format": "civicworks-fixture-v1", "generated_at": clock, "state": s})
}
func (s *state) reset(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	s.Lock()
	s.Orders = map[string]workOrder{}
	s.Idempotency = map[string]idemRecord{}
	s.Messages = nil
	s.MappingObservations = nil
	s.Faults = map[string]bool{}
	s.Events = map[string]statusEvent{}
	s.Deliveries = nil
	s.SourceFingerprints = map[string]string{}
	s.CallbackURLs = map[string]string{}
	s.Billing = map[string]billingRecord{}
	s.ChannelMessages = nil
	s.Calls = map[string]callSession{}
	s.Chats = map[string]chatSession{}
	s.Templates = map[string]notificationTemplate{"status-update": {ID: "status-update", Locale: "en-US", Subject: "311 status update", Body: "Your request {{case_id}} is now {{status}}."}}
	s.Attachments = map[string][]attachment{}
	s.Open311 = map[string]map[string]any{}
	s.Next = 1
	s.NextEvent = 31
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.generation++
	s.Unlock()
	jsonOut(w, 200, map[string]string{"status": "reset", "next_work_order_id": "WO-000001", "next_event_id": "EVT-000031"})
}

func (s *state) eventsControl(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if r.Method != "POST" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	prefix := "/__fixture/v1/events/"
	path := strings.TrimPrefix(r.URL.Path, prefix)
	if !strings.HasSuffix(path, "/redeliver") {
		errorOut(w, 404, "EVENT_NOT_FOUND", "event not found", false)
		return
	}
	id := strings.TrimSuffix(path, "/redeliver")
	s.Lock()
	ev, ok := s.Events[id]
	if !ok {
		s.Unlock()
		errorOut(w, 404, "EVENT_NOT_FOUND", "event not found", false)
		return
	}
	var callback string
	if o, exists := s.Orders[ev.WorkOrderID]; exists {
		callback = o.CallbackURL
	}
	generation := s.generation
	s.Unlock()
	sum := deliverySummary{}
	if callback != "" {
		sum = s.deliver(ev, callback, generation)
	}
	jsonOut(w, 200, sum)
}

func (s *state) deliveries(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if r.Method != "GET" {
		errorOut(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	s.Lock()
	items := append([]delivery(nil), s.Deliveries...)
	s.Unlock()
	jsonOut(w, 200, map[string]any{"items": items})
}
func (s *state) faults(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	var in map[string]bool
	if json.NewDecoder(r.Body).Decode(&in) != nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	if in == nil {
		in = map[string]bool{}
	}
	s.Lock()
	s.Faults = in
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 200, in)
}
func (s *state) outage(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodPut) {
		return
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if decodeSingleJSON(r, &in) != nil || in.Enabled == nil {
		errorOut(w, 422, "VALIDATION_ERROR", "invalid JSON", false)
		return
	}
	s.Lock()
	s.Faults["civicworks"] = *in.Enabled
	if !s.persistLocked(w) {
		s.Unlock()
		return
	}
	s.Unlock()
	jsonOut(w, 200, map[string]any{"enabled": *in.Enabled})
}
func (s *state) snapshot(w http.ResponseWriter, r *http.Request) {
	if !requireControl(w, r) {
		return
	}
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	s.Lock()
	defer s.Unlock()
	jsonOut(w, 200, s)
}
func (s *state) load() error {
	p := os.Getenv("MOCK_DATA_PATH")
	if p == "" {
		p = "/data"
	}
	b, e := os.ReadFile(filepath.Join(p, "state.json"))
	if e != nil && !os.IsNotExist(e) {
		return fmt.Errorf("read state: %w", e)
	}
	if e == nil {
		var candidate *state
		if err := json.Unmarshal(b, &candidate); err != nil {
			return fmt.Errorf("decode state: %w", err)
		}
		if candidate == nil {
			return fmt.Errorf("state must be an object")
		}
		// Validate the complete snapshot before touching live state.
		s.stateData = candidate.stateData
	}
	if s.Orders == nil {
		s.Orders = map[string]workOrder{}
	}
	if s.Idempotency == nil {
		s.Idempotency = map[string]idemRecord{}
	}
	if s.Faults == nil {
		s.Faults = map[string]bool{}
	}
	if s.Events == nil {
		s.Events = map[string]statusEvent{}
	}
	if s.Deliveries == nil {
		s.Deliveries = []delivery{}
	}
	if s.SourceFingerprints == nil {
		s.SourceFingerprints = map[string]string{}
	}
	if s.CallbackURLs == nil {
		s.CallbackURLs = map[string]string{}
	}
	if s.Billing == nil {
		s.Billing = map[string]billingRecord{}
	}
	if s.Calls == nil {
		s.Calls = map[string]callSession{}
	}
	if s.Chats == nil {
		s.Chats = map[string]chatSession{}
	}
	if s.ChannelMessages == nil {
		s.ChannelMessages = []channelMessage{}
	}
	if s.Templates == nil {
		s.Templates = map[string]notificationTemplate{"status-update": {ID: "status-update", Locale: "en-US", Subject: "311 status update", Body: "Your request {{case_id}} is now {{status}}."}}
	}
	if s.Attachments == nil {
		s.Attachments = map[string][]attachment{}
	}
	if s.Open311 == nil {
		s.Open311 = map[string]map[string]any{}
	}
	for id, callback := range s.CallbackURLs {
		if o, ok := s.Orders[id]; ok {
			o.CallbackURL = callback
			s.Orders[id] = o
		}
	}
	if s.Next == 0 {
		s.Next = 1
	}
	if s.NextEvent == 0 {
		s.NextEvent = 31
	}
	// Older snapshots may omit counters; never reuse an existing identity.
	for id := range s.Orders {
		if n, err := strconv.Atoi(strings.TrimPrefix(id, "WO-")); err == nil && n >= s.Next {
			s.Next = n + 1
		}
	}
	for id := range s.Events {
		if n, err := strconv.Atoi(strings.TrimPrefix(id, "EVT-")); err == nil && n >= s.NextEvent {
			s.NextEvent = n + 1
		}
	}
	s.committed, _ = json.Marshal(s.stateData)
	return nil
}

// saveLocked commits the entire mutation or restores the last successful state.
// The caller holds s.Mutex. The disk format remains unchanged.
func (s *state) saveLocked() (err error) {
	defer func() {
		if err == nil {
			return
		}
		var previous stateData
		if decodeErr := json.Unmarshal(s.committed, &previous); decodeErr != nil {
			panic("invalid in-memory committed state: " + decodeErr.Error())
		}
		s.stateData = previous
		for id, callback := range s.CallbackURLs {
			if order, ok := s.Orders[id]; ok {
				order.CallbackURL = callback
				s.Orders[id] = order
			}
		}
	}()
	p := env("MOCK_DATA_PATH", "/data")
	if err = os.MkdirAll(p, 0755); err != nil {
		return err
	}
	b, err := json.Marshal(s.stateData)
	if err != nil {
		return err
	}
	tmp := filepath.Join(p, "state.json.tmp")
	if err = os.WriteFile(tmp, b, 0600); err != nil {
		return err
	}
	if err = os.Rename(tmp, filepath.Join(p, "state.json")); err != nil {
		return err
	}
	s.committed = b
	return nil
}

func (s *state) persistLocked(w http.ResponseWriter) bool {
	if err := s.saveLocked(); err != nil {
		log.Printf("persist fixture state: %v", err)
		errorOut(w, 503, "TEMPORARILY_UNAVAILABLE", "fixture persistence unavailable", true)
		return false
	}
	return true
}
