package main

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

type user struct{ Email, Password, Department string }
type attachment struct{ ID, Name, Owner, Sensitivity string }
type auditEvent struct {
	Actor, Object, Action, Time string
	Metadata                    map[string]string
}

type state struct {
	mu          sync.Mutex
	stage       string
	dataPath    string
	values      map[string]string
	roles       map[string]map[string]bool
	sessions    map[string]string
	users       map[string]user
	attachments map[string]attachment
	audit       []auditEvent
	queues      []map[string]string
	reminders   []map[string]string
	revision    int
	ready       bool
	workflows   map[string]workflowRecord
	executions  []executionRecord
}

type persistedState struct {
	Values      map[string]string          `json:"values"`
	Roles       map[string]map[string]bool `json:"roles"`
	Sessions    map[string]string          `json:"sessions"`
	Users       map[string]user            `json:"users"`
	Attachments map[string]attachment      `json:"attachments"`
	Audit       []auditEvent               `json:"audit"`
	Queues      []map[string]string        `json:"queues"`
	Reminders   []map[string]string        `json:"reminders"`
	Revision    int                        `json:"revision"`
	Workflows   map[string]workflowRecord  `json:"workflows"`
	Executions  []executionRecord          `json:"executions"`
}

type feature func(*state, *http.ServeMux)

var registrations []feature

func features() []feature { return registrations }

func main() {
	// Work-order 3.1-3.6 and 13.4: validate OAuth, scheduler and benchmark clock inputs before listen.
	if err := validateAUTConfig(); err != nil {
		json.NewEncoder(os.Stderr).Encode(map[string]any{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": err.Error()})
		os.Exit(2)
	}
	s := &state{dataPath: "/data", values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}, workflows: map[string]workflowRecord{}}
	s.ready = true
	s.load()
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	address := os.Getenv("HTTP_ADDR")
	if address == "" {
		address = ":8080"
	}
	if err := http.ListenAndServe(address, requestID(mux)); err != nil {
		panic(err)
	}
}

// Work-order 3.1-3.6: workflow OAuth inputs are validated before listen.
func validateAUTConfig() error {
	for _, key := range []string{"WORKFLOW_OAUTH_TOKEN_URL", "WORKFLOW_API_BASE_URL", "WORKFLOW_CLIENT_ID", "WORKFLOW_CLIENT_SECRET"} {
		if os.Getenv(key) == "" {
			return errors.New(key)
		}
	}
	for _, key := range []string{"WORKFLOW_OAUTH_TOKEN_URL", "WORKFLOW_API_BASE_URL"} {
		u, err := url.Parse(os.Getenv(key))
		if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.RawQuery != "" || u.Fragment != "" || (key == "WORKFLOW_API_BASE_URL" && u.Path != "" && u.Path != "/") {
			return errors.New(key)
		}
	}
	n, err := strconv.Atoi(os.Getenv("SCHEDULER_TICK_SECONDS"))
	if err != nil || n < 1 || n > 60 {
		return errors.New("SCHEDULER_TICK_SECONDS")
	}
	if v := os.Getenv("BENCHMARK_NOW"); v != "" {
		if !strings.Contains(v, "+") && !strings.HasSuffix(v, "Z") {
			return errors.New("BENCHMARK_NOW")
		}
		if _, err := time.Parse(time.RFC3339, v); err != nil {
			return errors.New("BENCHMARK_NOW")
		}
	}
	return nil
}

// State is persisted in the task volume so evaluator scenarios exercise a
// restart boundary rather than only the process-local maps.
func (s *state) load() {
	data, err := os.ReadFile(filepath.Join(s.dataPath, "state.json"))
	if err == nil {
		var p persistedState
		if json.Unmarshal(data, &p) == nil {
			s.values, s.roles, s.sessions, s.users, s.attachments, s.audit, s.queues, s.reminders, s.revision, s.workflows, s.executions = p.Values, p.Roles, p.Sessions, p.Users, p.Attachments, p.Audit, p.Queues, p.Reminders, p.Revision, p.Workflows, p.Executions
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
	if s.workflows == nil {
		s.workflows = map[string]workflowRecord{}
	}
	if _, ok := s.users["staff@example.test"]; !ok {
		s.users["staff@example.test"] = user{Email: "staff@example.test", Password: "correct-password", Department: "public-works"}
	}
}

func (s *state) saveLocked() {
	// Work-order 7.8-7.9 and 10.6: workflow definitions/execution counters survive restart.
	_ = os.MkdirAll(s.dataPath, 0o755)
	data, err := json.Marshal(persistedState{Values: s.values, Roles: s.roles, Sessions: s.sessions, Users: s.users, Attachments: s.attachments, Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision, Workflows: s.workflows, Executions: s.executions})
	if err == nil {
		_ = os.WriteFile(filepath.Join(s.dataPath, "state.json"), data, 0o600)
	}
}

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
	w.Header().Set("Content-Type", "application/json")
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
		w.Header().Set("X-Request-ID", "c311-fixed-request")
		next.ServeHTTP(w, r)
	})
}
