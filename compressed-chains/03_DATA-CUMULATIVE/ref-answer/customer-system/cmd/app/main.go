package main

import (
	"context"
	"crypto/rand"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"
)

type user struct {
	ID, Email, Password, PasswordHash, Department   string
	LoginIdentifier, DisplayName, PreferredLanguage string
	ActorType, ContactCategory, CreatedAt           string
	Active, EmailOptOut                             bool
	Version                                         int
	UpdatedAt                                       string
	Roles, Departments, Districts                   []string
}
type resetToken struct {
	Email     string    `json:"email"`
	ExpiresAt time.Time `json:"expires_at"`
	Used      bool      `json:"used"`
}
type sessionLifetime struct {
	CreatedAt time.Time `json:"created_at"`
	LastUsed  time.Time `json:"last_used"`
}
type attachment struct {
	ID            string    `json:"id"`
	Name          string    `json:"name"`
	Owner         string    `json:"owner"`
	Sensitivity   string    `json:"sensitivity"`
	MediaType     string    `json:"media_type,omitempty"`
	ContentBase64 string    `json:"content_base64,omitempty"`
	TokenDigest   string    `json:"token_digest,omitempty"`
	ExpiresAt     time.Time `json:"expires_at,omitempty"`
}
type auditEvent struct {
	ID          string            `json:"event_id"`
	Actor       string            `json:"actor_id"`
	Object      string            `json:"entity_id"`
	Action      string            `json:"event_type"`
	Time        string            `json:"occurred_at"`
	EntityType  string            `json:"entity_type"`
	ActorType   string            `json:"actor_type"`
	Source      string            `json:"source_channel"`
	Correlation string            `json:"correlation_id"`
	Before      map[string]any    `json:"before"`
	After       map[string]any    `json:"after"`
	Departments []string          `json:"department_codes"`
	Districts   []string          `json:"district_codes"`
	Metadata    map[string]string `json:"-"`
}

type state struct {
	data                 dataState
	committedDATARecords map[string]dataRecord
	requestActor         string
	requestSource        string
	mu                   sync.Mutex
	metricsMu            sync.Mutex
	txMu                 sync.Mutex
	tx                   *sql.Tx
	transactionError     error
	requestActive        bool
	requestID            string
	ctx                  context.Context
	cancel               context.CancelFunc
	stage                string
	dataPath             string
	values               map[string]string
	roles                map[string]map[string]bool
	sessions             map[string]string
	sessionTimes         map[string]sessionLifetime
	users                map[string]user
	resetTokens          map[string]resetToken
	attachments          map[string]attachment
	audit                []auditEvent
	queues               []map[string]string
	reminders            []map[string]string
	revision             int
	// FND state remains active alongside the SYS product state.
	config     config
	ready      atomic.Bool
	requests   map[metricKey]uint64
	db         *sql.DB
	dbErr      error
	stop       chan struct{}
	sendMail   func(to, subject, body string) error
	mailResult *mailDelivery
	mailGuard  *sql.Tx
	mailMu     sync.Mutex
}

type persistedState struct {
	Data         dataState                  `json:"data"`
	Values       map[string]string          `json:"values"`
	Roles        map[string]map[string]bool `json:"roles"`
	Sessions     map[string]string          `json:"sessions"`
	SessionTimes map[string]sessionLifetime `json:"session_times"`
	Users        map[string]user            `json:"users"`
	ResetTokens  map[string]resetToken      `json:"reset_tokens"`
	Attachments  map[string]attachment      `json:"attachments"`
	Audit        []auditEvent               `json:"audit"`
	Queues       []map[string]string        `json:"queues"`
	Reminders    []map[string]string        `json:"reminders"`
	Revision     int                        `json:"revision"`
}

type feature func(*state, routeRegistrar)

var registrations []feature
var buildVersion = "city311-development"

func features() []feature { return registrations }

func main() {
	// FND work-order 2.4-2.5: version is independent of runtime configuration.
	if len(os.Args) == 2 && os.Args[1] == "version" {
		fmt.Println(buildVersion)
		return
	}
	if invalid := validateDATAConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	if invalid := validateSYSConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	slog.SetDefault(slog.New(slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{ReplaceAttr: func(_ []string, attr slog.Attr) slog.Attr {
		if attr.Key == slog.LevelKey {
			attr.Value = slog.StringValue(strings.ToLower(attr.Value.String()))
		}
		return attr
	}})))
	configuration, bad := loadFNDConfig()
	if len(bad) != 0 {
		slog.Error("configuration_invalid", "component", "bootstrap", "event", "config_invalid", "input", bad[0])
		os.Exit(2)
	}
	dataPath := os.Getenv("DATA_PATH")
	if dataPath == "" {
		dataPath = "/data"
	}
	s := &state{dataPath: dataPath, values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, sessionTimes: map[string]sessionLifetime{}, users: map[string]user{}, attachments: map[string]attachment{}, resetTokens: map[string]resetToken{}, config: configuration, requests: map[metricKey]uint64{}, stop: make(chan struct{})}
	s.ctx, s.cancel = context.WithCancel(context.Background())
	database, err := sql.Open("pgx", configuration.DatabaseURL)
	if err != nil {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": "DATABASE_URL"})
		os.Exit(2)
	}
	s.db = database
	if len(os.Args) > 1 {
		os.Exit(runDATACommand(s, os.Args[1:]))
	}
	go func() {
		initializeDatabase(s)
		s.mu.Lock()
		ready := s.ready.Load()
		s.mu.Unlock()
		if ready {
			startMailWorker(s)
			startDATAWorker(s)
		}
	}()
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write([]byte(`<!doctype html><html><body><main><h1>City311</h1><form><label>Language <select name="language"><option>EN</option><option>ES</option><option>VI</option></select></label><input aria-label="Request description"><button type="submit">Submit</button></form></main></body></html>`))
	})
	server := &http.Server{Addr: configuration.Addr, Handler: requestID(metrics(s, transactionalRequests(s, dataGateway(s, productRoutes(s, mux))))), ReadHeaderTimeout: 5 * time.Second}
	go func() {
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			slog.Error("server_failed", "component", "http", "event", "listener_unavailable")
			os.Exit(1)
		}
	}()
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, syscall.SIGTERM, syscall.SIGINT)
	<-sig
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer cancel()
	_ = server.Shutdown(ctx)
	_ = server.Close()
	s.cancel()
	close(s.stop)
	if s.db != nil {
		closed := make(chan struct{})
		go func() { _ = s.db.Close(); close(closed) }()
		select {
		case <-closed:
		case <-time.After(time.Second):
		}
	}
}

// Work-order FND-03 (6.1-6.4): unknown API routes keep the public JSON error contract.
func registerSYSUnknownAPI(mux routeRegistrar) {
	mux.HandleFunc("/api/", func(w http.ResponseWriter, _ *http.Request) {
		jsonResponse(w, http.StatusNotFound, map[string]any{
			"error": "NOT_FOUND", "message": "route not found", "retryable": false,
		})
	})
}

// load is retained for local tests and for the one-time import of an older
// /data/state.json deployment. Production reads the PostgreSQL state row.
func (s *state) load() {
	data, err := os.ReadFile(filepath.Join(s.dataPath, "state.json"))
	if err == nil {
		var p persistedState
		if json.Unmarshal(data, &p) == nil {
			s.restore(p)
		}
	}
	s.ensureState()
}

func (s *state) restore(p persistedState) {
	s.values, s.roles, s.sessions, s.users, s.attachments, s.audit, s.queues, s.reminders, s.revision = p.Values, p.Roles, p.Sessions, p.Users, p.Attachments, p.Audit, p.Queues, p.Reminders, p.Revision
	s.data = p.Data
	s.resetTokens = p.ResetTokens
	s.sessionTimes = p.SessionTimes
}

func (s *state) ensureState() {
	if s.values == nil {
		s.values = map[string]string{}
	}
	if s.roles == nil {
		s.roles = map[string]map[string]bool{}
	}
	if s.sessions == nil {
		s.sessions = map[string]string{}
	}
	if s.sessionTimes == nil {
		s.sessionTimes = map[string]sessionLifetime{}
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

}

func (s *state) saveLocked() {
	if s.requestActive {
		return
	}
	if err := s.persistLocked(); err != nil {
		s.dbErr = err
		s.transactionError = err
	}
}
func (s *state) recordLocked(actor, object, action string, metadata map[string]string) {
	account := s.users[actor]
	actorType := account.ActorType
	if _, exists := s.data.Clients[actor]; exists {
		actorType = "integration_client"
		account.ID = actor
	}
	if actorType == "" {
		actorType = "system"
	}
	id, _ := newSessionToken()
	event := auditEvent{ID: id, Actor: account.ID, Object: object, Action: action, Time: time.Now().UTC().Format(time.RFC3339Nano), EntityType: strings.Split(action, ".")[0], ActorType: actorType, Source: "API", Correlation: s.requestID, Before: map[string]any{}, After: map[string]any{}, Departments: append([]string{}, account.Departments...), Districts: append([]string{}, account.Districts...)}
	for key, value := range metadata {
		if safeAuditField(key) {
			event.After[key] = value
		}
	}
	if s.requestSource != "" {
		event.Source = s.requestSource
	}
	s.audit = append(s.audit, event)
	s.saveLocked()
}

func (s *state) permitted(actor, permission string) bool {
	return actor != "" && s.users[actor].Active && (s.hasRole(actor, "platform_administrator") || (s.hasRole(actor, "service_agent", "supervisor", "department_manager") && s.roles[actor] != nil && s.roles[actor][permission]))
}

// Work-order SYS-01 (4.3.1-4.3.2, 6.5.1): protected operations must first
// distinguish an absent identity (401) from an authenticated denial (403).
func authenticatedActor(r *http.Request, s *state) (string, bool) {
	actor := actorFrom(r, s)
	return actor, actor != ""
}

func actorFrom(r *http.Request, s *state) string {
	token := sessionToken(r)
	actor := s.sessions[token]
	lifetime, exists := s.sessionTimes[token]
	now := time.Now()
	// SYS work-order 9.9-9.10: both sliding idle and absolute lifetimes apply.
	if actor == "" || !exists || lifetime.CreatedAt.IsZero() || lifetime.LastUsed.IsZero() || now.Sub(lifetime.LastUsed) >= 30*time.Minute || now.Sub(lifetime.CreatedAt) >= 8*time.Hour || !s.users[actor].Active {
		if actor != "" {
			delete(s.sessions, token)
			delete(s.sessionTimes, token)
			s.saveLocked()
		}
		return ""
	}
	lifetime.LastUsed = now
	s.sessionTimes[token] = lifetime
	s.saveLocked()
	return actor
}

func sessionToken(r *http.Request) string {
	if cookie, err := r.Cookie("city311_session"); err == nil {
		return cookie.Value
	}
	if cookie, err := r.Cookie("c311_session"); err == nil {
		return cookie.Value
	}
	return r.Header.Get("X-Session")
}

func newSessionToken() (string, error) {
	secret := make([]byte, 32)
	if _, err := rand.Read(secret); err != nil {
		return "", err
	}
	return hex.EncodeToString(secret), nil
}

func forbidden(w http.ResponseWriter) {
	jsonResponse(w, http.StatusForbidden, map[string]string{"error": "FORBIDDEN"})
}

func jsonResponse(w http.ResponseWriter, status int, body any) {
	if status >= 400 {
		fields := map[string]any{}
		switch value := body.(type) {
		case map[string]string:
			for key, item := range value {
				fields[key] = item
			}
		case map[string]any:
			for key, item := range value {
				fields[key] = item
			}
		}
		if _, exists := fields["message"]; !exists {
			fields["message"] = http.StatusText(status)
		}
		if _, exists := fields["retryable"]; !exists {
			fields["retryable"] = status == http.StatusServiceUnavailable
		}
		body = fields
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}

func apiError(w http.ResponseWriter, status int, code, message string, retryable bool) {
	jsonResponse(w, status, map[string]any{"error": code, "message": message, "retryable": retryable})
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
		rw := &statusWriter{ResponseWriter: w}
		rw.Header().Set("X-Request-Id", id)
		r.Header.Set("X-Request-Id", id)
		next.ServeHTTP(rw, r)
		if rw.status == 0 {
			rw.status = http.StatusOK
		}
		// FND work-order 7.1-7.5: one correlated completion event per request.
		slog.Info("request_completed", "time", time.Now().Format(time.RFC3339), "component", "http", "event", "request_completed", "request_id", id, "method", boundedMethod(r.Method), "path", boundedPath(r.Pattern), "status", rw.status)
	})
}

var validRequestID = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)
