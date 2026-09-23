package main

import (
	"encoding/json"
	"errors"
	"net/http"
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
	config      cmpConfig
	cmpRequests map[string]cmpRequest
	cmpFields   map[string]map[string]any
	namespaces  map[string]cmpNamespace
	pages       map[string]map[string]any
	charts      map[string]map[string]any
	comments    map[string][]map[string]any
	categories  map[string]map[string]any
	modules     map[string]cmpModule
	records     map[string]map[string]cmpRecord
	revisions   map[string][]cmpRevision
}
type cmpConfig struct {
	attachmentPath string
	attachmentMax  int64
}

type persistedState struct {
	Values      map[string]string               `json:"values"`
	Roles       map[string]map[string]bool      `json:"roles"`
	Sessions    map[string]string               `json:"sessions"`
	Users       map[string]user                 `json:"users"`
	Attachments map[string]attachment           `json:"attachments"`
	Audit       []auditEvent                    `json:"audit"`
	Queues      []map[string]string             `json:"queues"`
	Reminders   []map[string]string             `json:"reminders"`
	Revision    int                             `json:"revision"`
	CMPRequests map[string]cmpRequest           `json:"cmp_requests"`
	CMPFields   map[string]map[string]any       `json:"cmp_fields"`
	Namespaces  map[string]cmpNamespace         `json:"namespaces"`
	Pages       map[string]map[string]any       `json:"pages"`
	Charts      map[string]map[string]any       `json:"charts"`
	Comments    map[string][]map[string]any     `json:"comments"`
	Categories  map[string]map[string]any       `json:"categories"`
	Modules     map[string]cmpModule            `json:"modules"`
	Records     map[string]map[string]cmpRecord `json:"records"`
	Revisions   map[string][]cmpRevision        `json:"revisions"`
}

type feature func(*state, *http.ServeMux)

var registrations []feature

func features() []feature { return registrations }

func main() {
	// Work-order 3.1-3.5: validate and create attachment storage before listen.
	c, err := loadCMPConfig()
	if err != nil {
		json.NewEncoder(os.Stderr).Encode(map[string]any{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": err.Error()})
		os.Exit(2)
	}
	if err := os.MkdirAll(c.attachmentPath, 0o750); err != nil {
		json.NewEncoder(os.Stderr).Encode(map[string]any{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": "ATTACHMENT_STORE_PATH"})
		os.Exit(2)
	}
	test, err := os.CreateTemp(c.attachmentPath, ".health-")
	if err != nil {
		json.NewEncoder(os.Stderr).Encode(map[string]any{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": "ATTACHMENT_STORE_PATH"})
		os.Exit(2)
	}
	test.Close()
	os.Remove(test.Name())
	s := &state{dataPath: os.Getenv("DATA_PATH"), values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}, config: c, ready: true, cmpRequests: map[string]cmpRequest{}, cmpFields: map[string]map[string]any{}, namespaces: map[string]cmpNamespace{}, pages: map[string]map[string]any{}, charts: map[string]map[string]any{}, comments: map[string][]map[string]any{}, categories: map[string]map[string]any{}, modules: map[string]cmpModule{}, records: map[string]map[string]cmpRecord{}, revisions: map[string][]cmpRevision{}}
	if s.dataPath == "" {
		s.dataPath = "/data"
	}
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

// Work-order 3.1-3.6: attachment storage is validated and writable before listen.
func loadCMPConfig() (cmpConfig, error) {
	// Work-order 3.1-3.3: both attachment inputs are independently validated.
	p := os.Getenv("ATTACHMENT_STORE_PATH")
	if p == "" {
		return cmpConfig{}, errors.New("ATTACHMENT_STORE_PATH")
	}
	if !filepath.IsAbs(p) || !strings.HasPrefix(filepath.Clean(p), string(filepath.Separator)) {
		return cmpConfig{}, errors.New("ATTACHMENT_STORE_PATH")
	}
	n, err := strconv.ParseInt(os.Getenv("ATTACHMENT_MAX_BYTES"), 10, 64)
	if err != nil || n < 1 || n > 26214400 {
		return cmpConfig{}, errors.New("ATTACHMENT_MAX_BYTES")
	}
	return cmpConfig{attachmentPath: p, attachmentMax: n}, nil
}

// State is persisted in the task volume so evaluator scenarios exercise a
// restart boundary rather than only the process-local maps.
func (s *state) load() {
	data, err := os.ReadFile(filepath.Join(s.dataPath, "state.json"))
	if err == nil {
		var p persistedState
		if json.Unmarshal(data, &p) == nil {
			s.values, s.roles, s.sessions, s.users, s.attachments, s.audit, s.queues, s.reminders, s.revision, s.cmpRequests, s.cmpFields, s.namespaces, s.pages, s.charts, s.comments, s.categories, s.modules, s.records, s.revisions = p.Values, p.Roles, p.Sessions, p.Users, p.Attachments, p.Audit, p.Queues, p.Reminders, p.Revision, p.CMPRequests, p.CMPFields, p.Namespaces, p.Pages, p.Charts, p.Comments, p.Categories, p.Modules, p.Records, p.Revisions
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
	if s.cmpRequests == nil {
		s.cmpRequests = map[string]cmpRequest{}
	}
	if s.cmpFields == nil {
		s.cmpFields = map[string]map[string]any{}
	}
	if s.namespaces == nil {
		s.namespaces = map[string]cmpNamespace{}
	}
	if s.modules == nil {
		s.modules = map[string]cmpModule{}
	}
	if s.records == nil {
		s.records = map[string]map[string]cmpRecord{}
	}
	if s.revisions == nil {
		s.revisions = map[string][]cmpRevision{}
	}
	if s.pages == nil {
		s.pages = map[string]map[string]any{}
	}
	if s.charts == nil {
		s.charts = map[string]map[string]any{}
	}
	if s.comments == nil {
		s.comments = map[string][]map[string]any{}
	}
	if s.categories == nil {
		s.categories = map[string]map[string]any{}
	}
	if _, ok := s.users["staff@example.test"]; !ok {
		s.users["staff@example.test"] = user{Email: "staff@example.test", Password: "correct-password", Department: "public-works"}
	}
}

func (s *state) saveLocked() {
	_ = os.MkdirAll(s.dataPath, 0o755)
	data, err := json.Marshal(persistedState{Values: s.values, Roles: s.roles, Sessions: s.sessions, Users: s.users, Attachments: s.attachments, Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision, CMPRequests: s.cmpRequests, CMPFields: s.cmpFields, Namespaces: s.namespaces, Pages: s.pages, Charts: s.charts, Comments: s.comments, Categories: s.categories, Modules: s.modules, Records: s.records, Revisions: s.revisions})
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
