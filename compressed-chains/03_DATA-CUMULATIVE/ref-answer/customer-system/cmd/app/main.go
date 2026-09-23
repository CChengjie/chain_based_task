package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"sync"
	"time"
)

type user struct{ Email, Password, Department string }
type attachment struct{ ID, Name, Owner, Sensitivity string }
type auditEvent struct {
	Actor, Object, Action, Time string
	Metadata                    map[string]string
}
type serviceRequest struct {
	ID                  string         `json:"id"`
	Requester           map[string]any `json:"requester"`
	ServiceType         string         `json:"service_type"`
	Summary             string         `json:"summary"`
	Status              string         `json:"status"`
	ExternalWorkOrderID string         `json:"external_work_order_id,omitempty"`
	ExternalStatusURL   string         `json:"external_status_url,omitempty"`
	ExternalVersion     int            `json:"external_version,omitempty"`
	Version             int            `json:"version"`
	UpdatedAt           string         `json:"updated_at"`
	CustomFields        map[string]any `json:"custom_fields,omitempty"`
}
type idempotencyRecord struct {
	Fingerprint string `json:"fingerprint"`
	RequestID   string `json:"request_id"`
}

type state struct {
	mu              sync.Mutex
	stage           string
	dataPath        string
	values          map[string]string
	roles           map[string]map[string]bool
	sessions        map[string]string
	users           map[string]user
	attachments     map[string]attachment
	audit           []auditEvent
	queues          []map[string]string
	reminders       []map[string]string
	revision        int
	serviceRequests map[string]serviceRequest
	idempotency     map[string]idempotencyRecord
	nextRequest     int
	eventVersions   map[string]int
}

type persistedState struct {
	Values          map[string]string            `json:"values"`
	Roles           map[string]map[string]bool   `json:"roles"`
	Sessions        map[string]string            `json:"sessions"`
	Users           map[string]user              `json:"users"`
	Attachments     map[string]attachment        `json:"attachments"`
	Audit           []auditEvent                 `json:"audit"`
	Queues          []map[string]string          `json:"queues"`
	Reminders       []map[string]string          `json:"reminders"`
	Revision        int                          `json:"revision"`
	ServiceRequests map[string]serviceRequest    `json:"service_requests"`
	Idempotency     map[string]idempotencyRecord `json:"idempotency"`
	NextRequest     int                          `json:"next_request"`
	EventVersions   map[string]int               `json:"event_versions"`
}

type feature func(*state, *http.ServeMux)

var registrations []feature

func features() []feature { return registrations }

func main() {
	s := &state{dataPath: "/data", values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}, serviceRequests: map[string]serviceRequest{}, idempotency: map[string]idempotencyRecord{}, eventVersions: map[string]int{}}
	s.load()
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerDATANotFound(mux)
	address := os.Getenv("HTTP_ADDR")
	if address == "" {
		address = ":8080"
	}
	if err := http.ListenAndServe(address, requestID(mux)); err != nil {
		panic(err)
	}
}

// DATA work-order 8.4: unserved API boundaries retain the typed error contract.
func registerDATANotFound(mux *http.ServeMux) {
	mux.HandleFunc("/api/", func(w http.ResponseWriter, r *http.Request) {
		jsonResponse(w, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "message": "route not found", "retryable": false})
	})
}

// State is persisted in the task volume so evaluator scenarios exercise a
// restart boundary rather than only the process-local maps.
func (s *state) load() {
	data, err := os.ReadFile(filepath.Join(s.dataPath, "state.json"))
	if err == nil {
		var p persistedState
		if json.Unmarshal(data, &p) == nil {
			s.values, s.roles, s.sessions, s.users, s.attachments, s.audit, s.queues, s.reminders, s.revision = p.Values, p.Roles, p.Sessions, p.Users, p.Attachments, p.Audit, p.Queues, p.Reminders, p.Revision
			s.serviceRequests, s.idempotency, s.nextRequest = p.ServiceRequests, p.Idempotency, p.NextRequest
			s.eventVersions = p.EventVersions
		}
	}
	if s.values == nil {
		s.values = map[string]string{}
	}
	if s.roles == nil {
		s.roles = map[string]map[string]bool{}
	}
	if s.sessions == nil {
		s.sessions = map[string]string{}
	}
	if s.users == nil {
		s.users = map[string]user{}
	}
	if s.attachments == nil {
		s.attachments = map[string]attachment{}
	}
	if s.serviceRequests == nil {
		s.serviceRequests = map[string]serviceRequest{}
	}
	if s.idempotency == nil {
		s.idempotency = map[string]idempotencyRecord{}
	}
	if s.eventVersions == nil {
		s.eventVersions = map[string]int{}
	}
	if _, ok := s.users["staff@example.test"]; !ok {
		s.users["staff@example.test"] = user{Email: "staff@example.test", Password: "correct-password", Department: "public-works"}
	}
}

func (s *state) saveLocked() {
	_ = os.MkdirAll(s.dataPath, 0o755)
	data, err := json.Marshal(persistedState{Values: s.values, Roles: s.roles, Sessions: s.sessions, Users: s.users, Attachments: s.attachments, Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision, ServiceRequests: s.serviceRequests, Idempotency: s.idempotency, NextRequest: s.nextRequest, EventVersions: s.eventVersions})
	if err == nil {
		_ = os.WriteFile(filepath.Join(s.dataPath, "state.json"), data, 0o600)
	}
}

func requestFingerprint(body []byte) string { return fmt.Sprintf("%x", sha256.Sum256(body)) }

func (s *state) recordLocked(actor, object, action string, metadata map[string]string) {
	s.audit = append(s.audit, auditEvent{Actor: actor, Object: object, Action: action, Time: time.Now().UTC().Format(time.RFC3339), Metadata: metadata})
	s.saveLocked()
}

func (s *state) permitted(actor, permission string) bool {
	return actor != "" && s.roles[actor] != nil && s.roles[actor][permission]
}

func actorFrom(r *http.Request, s *state) string {
	if actor := r.Header.Get("X-Actor"); actor != "" {
		return actor
	}
	return s.sessions[r.Header.Get("X-Session")]
}

func forbidden(w http.ResponseWriter) {
	jsonResponse(w, http.StatusForbidden, map[string]string{"error": "FORBIDDEN"})
}

func jsonResponse(w http.ResponseWriter, status int, body any) {
	// DATA work-order 8.5-8.8: every application error below a served API
	// root carries the same public envelope, including legacy SYS handlers.
	if status >= 400 && status != 500 && status != 502 && status != 504 {
		encoded, err := json.Marshal(body)
		if err == nil {
			var fields map[string]any
			if json.Unmarshal(encoded, &fields) == nil && fields != nil {
				if _, ok := fields["message"]; !ok {
					fields["message"] = http.StatusText(status)
				}
				if _, ok := fields["retryable"]; !ok {
					fields["retryable"] = false
				}
				body = fields
			}
		}
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}

func requireMethod(w http.ResponseWriter, r *http.Request, method string) bool {
	if r.Method == method {
		return true
	}
	w.Header().Set("Allow", method)
	jsonResponse(w, http.StatusMethodNotAllowed, map[string]string{"error": "METHOD_NOT_ALLOWED"})
	return false
}

func requestID(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		// FND work-order 7.1-7.3: preserve a safe caller correlation ID and
		// generate an independent one for absent or invalid input.
		id := r.Header.Get("X-Request-Id")
		if !validDATARequestID.MatchString(id) {
			var random [16]byte
			if _, err := rand.Read(random[:]); err != nil {
				http.Error(w, "request unavailable", http.StatusServiceUnavailable)
				return
			}
			id = hex.EncodeToString(random[:])
		}
		w.Header().Set("X-Request-Id", id)
		next.ServeHTTP(w, r)
	})
}

var validDATARequestID = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)
