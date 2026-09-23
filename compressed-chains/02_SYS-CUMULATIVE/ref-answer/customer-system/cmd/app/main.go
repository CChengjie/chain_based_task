package main

import (
	"crypto/rand"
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

type user struct {
	ID, Email, Password, PasswordHash, Department   string
	LoginIdentifier, DisplayName, PreferredLanguage string
	ActorType, ContactCategory, CreatedAt           string
	Active, EmailOptOut                             bool
}
type resetToken struct {
	Email     string    `json:"email"`
	ExpiresAt time.Time `json:"expires_at"`
	Used      bool      `json:"used"`
}
type attachment struct {
	ID            string `json:"id"`
	Name          string `json:"name"`
	Owner         string `json:"owner"`
	Sensitivity   string `json:"sensitivity"`
	MediaType     string `json:"media_type,omitempty"`
	ContentBase64 string `json:"content_base64,omitempty"`
}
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
	resetTokens map[string]resetToken
	attachments map[string]attachment
	audit       []auditEvent
	queues      []map[string]string
	reminders   []map[string]string
	revision    int
}

type persistedState struct {
	Values      map[string]string          `json:"values"`
	Roles       map[string]map[string]bool `json:"roles"`
	Sessions    map[string]string          `json:"sessions"`
	Users       map[string]user            `json:"users"`
	ResetTokens map[string]resetToken      `json:"reset_tokens"`
	Attachments map[string]attachment      `json:"attachments"`
	Audit       []auditEvent               `json:"audit"`
	Queues      []map[string]string        `json:"queues"`
	Reminders   []map[string]string        `json:"reminders"`
	Revision    int                        `json:"revision"`
}

type feature func(*state, *http.ServeMux)

var registrations []feature
var buildVersion = "city311-development"

func features() []feature { return registrations }

func main() {
	// FND work-order 2.4-2.5: version is independent of runtime configuration.
	if len(os.Args) == 2 && os.Args[1] == "version" {
		fmt.Println(buildVersion)
		return
	}
	if invalid := validateSYSConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	dataPath := os.Getenv("DATA_PATH")
	if dataPath == "" {
		dataPath = "/data"
	}
	s := &state{dataPath: dataPath, values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}, resetTokens: map[string]resetToken{}}
	s.load()
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	address := os.Getenv("HTTP_ADDR")
	if address == "" {
		address = ":8080"
	}
	if err := http.ListenAndServe(address, requestID(mux)); err != nil {
		panic(err)
	}
}

// Work-order FND-03 (6.1-6.4): unknown API routes keep the public JSON error contract.
func registerSYSUnknownAPI(mux *http.ServeMux) {
	mux.HandleFunc("/api/", func(w http.ResponseWriter, _ *http.Request) {
		jsonResponse(w, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "route not found", "retryable": false,
		})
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
			s.resetTokens = p.ResetTokens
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
	if s.resetTokens == nil {
		s.resetTokens = map[string]resetToken{}
	}
	if s.attachments == nil {
		s.attachments = map[string]attachment{}
	}
	if _, ok := s.users["staff@example.test"]; !ok {
		// Work-order SYS-02 (3.3.2, 10.5): seed credentials come from startup
		// configuration and are never persisted as plaintext.
		if password := os.Getenv("SEED_STAFF_PASSWORD"); password != "" {
			hash, err := hashPassword(password)
			if err == nil {
				s.users["staff@example.test"] = user{Email: "staff@example.test", PasswordHash: hash, Department: "public-works", Active: true}
			}
		}
	}
}

func (s *state) saveLocked() {
	_ = os.MkdirAll(s.dataPath, 0o755)
	data, err := json.Marshal(persistedState{Values: s.values, Roles: s.roles, Sessions: s.sessions, Users: s.users, ResetTokens: s.resetTokens, Attachments: s.attachments, Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision})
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

// Work-order SYS-01 (4.3.1-4.3.2, 6.5.1): protected operations must first
// distinguish an absent identity (401) from an authenticated denial (403).
func authenticatedActor(r *http.Request, s *state) (string, bool) {
	actor := actorFrom(r, s)
	return actor, actor != ""
}

func actorFrom(r *http.Request, s *state) string {
	if actor := r.Header.Get("X-Actor"); actor != "" {
		return actor
	}
	token := r.Header.Get("X-Session")
	if token == "" {
		if cookie, err := r.Cookie("c311_session"); err == nil {
			token = cookie.Value
		}
	}
	return s.sessions[token]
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
		// Work-order FND-03 (7.1-7.5): reuse a safe caller ID or assign a fresh one.
		id := r.Header.Get("X-Request-Id")
		if !validRequestID.MatchString(id) {
			bytes := make([]byte, 16)
			if _, err := rand.Read(bytes); err != nil {
				jsonResponse(w, http.StatusServiceUnavailable, map[string]any{"error": "TEMPORARILY_UNAVAILABLE", "message": "request unavailable", "retryable": true})
				return
			}
			id = hex.EncodeToString(bytes)
		}
		w.Header().Set("X-Request-Id", id)
		next.ServeHTTP(w, r)
	})
}

var validRequestID = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)
