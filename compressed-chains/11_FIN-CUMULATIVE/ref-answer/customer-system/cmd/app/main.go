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
	"strconv"
	"strings"
	"sync"
	"syscall"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"
)

type user struct {
	DepartmentCodes, DistrictCodes                   []string
	ID, Email, Password, PasswordHash, Department    string
	LoginIdentifier, DisplayName, PreferredLanguage  string
	ActorType, ContactCategory, CreatedAt, UpdatedAt string
	Active, EmailOptOut                              bool
}
type resetToken struct {
	Email     string    `json:"email"`
	ExpiresAt time.Time `json:"expires_at"`
	Used      bool      `json:"used"`
}
type sessionLifetime struct {
	ProviderIssuer    string    `json:"provider_issuer,omitempty"`
	ProviderSubject   string    `json:"provider_subject,omitempty"`
	ProviderSessionID string    `json:"provider_session_id,omitempty"`
	ProviderIssuedAt  time.Time `json:"provider_issued_at,omitempty"`
	CreatedAt         time.Time `json:"created_at"`
	LastUsed          time.Time `json:"last_used"`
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
	federationClock    *sysFederationSessionClock
	domainEvents       []dataDomainEvent
	domainFingerprints map[string]string
	domainCursorKey    string
	domainCommitted    []byte
	domainActorHint    string
	mu                 sync.Mutex
	stage              string
	dataPath           string
	values             map[string]string
	roles              map[string]map[string]bool
	sessions           map[string]string
	fedIssued          map[string]time.Time
	fedActivity        map[string]time.Time
	sessionTimes       map[string]sessionLifetime
	users              map[string]user
	resetTokens        map[string]resetToken
	attachments        map[string]attachment
	audit              []auditEvent
	queues             []map[string]string
	reminders          []map[string]string
	revision           int
	serviceRequests    map[string]serviceRequest
	idempotency        map[string]idempotencyRecord
	nextRequest        int
	eventVersions      map[string]int
	integrationClients map[string]integrationClient
	imports            map[string]dataImportOperation
	importedEmails     map[string]bool
	sinkReceipts       []sinkReceipt
	cmpConfig          cmpConfig
	cmpRequests        map[string]cmpRequest
	cmpFields          map[string]map[string]any
	namespaces         map[string]cmpNamespace
	pages              map[string]map[string]any
	charts             map[string]map[string]any
	comments           map[string][]map[string]any
	categories         map[string]map[string]any
	modules            map[string]cmpModule
	records            map[string]map[string]cmpRecord
	revisions          map[string][]cmpRevision
	workflows          map[string]autWorkflow
	executions         []autExecution
	// FND state remains active alongside the SYS product state.
	config    config
	ready     bool
	metricsMu sync.Mutex
	requests  map[metricKey]uint64
	db        *sql.DB
	dbErr     error
	stop      chan struct{}
	sendMail  func(to, subject, body string) error
}

type persistedState struct {
	DomainEvents       []dataDomainEvent               `json:"domain_events"`
	DomainFingerprints map[string]string               `json:"domain_fingerprints"`
	DomainCursorKey    string                          `json:"domain_cursor_key"`
	Values             map[string]string               `json:"values"`
	Roles              map[string]map[string]bool      `json:"roles"`
	Sessions           map[string]string               `json:"sessions"`
	FedIssued          map[string]time.Time            `json:"fed_issued,omitempty"`
	FedActivity        map[string]time.Time            `json:"fed_activity,omitempty"`
	SessionTimes       map[string]sessionLifetime      `json:"session_times"`
	Users              map[string]user                 `json:"users"`
	ResetTokens        map[string]resetToken           `json:"reset_tokens"`
	Attachments        map[string]attachment           `json:"attachments"`
	Audit              []auditEvent                    `json:"audit"`
	Queues             []map[string]string             `json:"queues"`
	Reminders          []map[string]string             `json:"reminders"`
	Revision           int                             `json:"revision"`
	ServiceRequests    map[string]serviceRequest       `json:"service_requests"`
	Idempotency        map[string]idempotencyRecord    `json:"idempotency"`
	NextRequest        int                             `json:"next_request"`
	EventVersions      map[string]int                  `json:"event_versions"`
	IntegrationClients map[string]integrationClient    `json:"integration_clients"`
	Imports            map[string]dataImportOperation  `json:"imports"`
	ImportedEmails     map[string]bool                 `json:"imported_emails"`
	SinkReceipts       []sinkReceipt                   `json:"sink_receipts"`
	CMPRequests        map[string]cmpRequest           `json:"cmp_requests"`
	CMPFields          map[string]map[string]any       `json:"cmp_fields"`
	Namespaces         map[string]cmpNamespace         `json:"namespaces"`
	Pages              map[string]map[string]any       `json:"pages"`
	Charts             map[string]map[string]any       `json:"charts"`
	Comments           map[string][]map[string]any     `json:"comments"`
	Categories         map[string]map[string]any       `json:"categories"`
	Modules            map[string]cmpModule            `json:"modules"`
	Records            map[string]map[string]cmpRecord `json:"records"`
	Revisions          map[string][]cmpRevision        `json:"revisions"`
	Workflows          map[string]autWorkflow          `json:"workflows"`
	Executions         []autExecution                  `json:"executions"`
}

type cmpConfig struct {
	attachmentPath string
	attachmentMax  int64
}

type feature func(*state, *http.ServeMux)

var registrations []feature
var buildVersion = "city311-development"

func features() []feature { return registrations }

func main() {
	if len(os.Args) == 2 && os.Args[1] == "generate-catalogues" {
		os.Exit(finCatalogueDefinitions())
	}
	if len(os.Args) > 1 && (os.Args[1] == "export" || os.Args[1] == "import") {
		os.Exit(runDATACLI(os.Args[1:], os.Stdout, os.Stderr))
	}
	// FND work-order 2.4-2.5: version is independent of runtime configuration.
	if len(os.Args) == 2 && os.Args[1] == "version" {
		fmt.Println(buildVersion)
		return
	}
	if invalid := validateSYSConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	if invalid := validateDATAConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	if invalid := validateAUTConfig(); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	attachmentConfig, err := loadCMPConfig()
	if err != nil {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": err.Error()})
		os.Exit(2)
	}
	slog.SetDefault(slog.New(slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{ReplaceAttr: func(_ []string, attr slog.Attr) slog.Attr {
		if attr.Key == slog.LevelKey {
			attr.Value = slog.StringValue(strings.ToLower(attr.Value.String()))
		}
		return attr
	}})))
	configuration, bad := loadFNDConfig()
	for _, input := range bad {
		slog.Error("configuration_invalid", "component", "bootstrap", "event", "config_invalid", "input", input)
	}
	if len(bad) != 0 {
		os.Exit(2)
	}
	dataPath := os.Getenv("DATA_PATH")
	if dataPath == "" {
		dataPath = "/data"
	}
	s := &state{dataPath: dataPath, values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, fedIssued: map[string]time.Time{}, fedActivity: map[string]time.Time{}, sessionTimes: map[string]sessionLifetime{}, users: map[string]user{}, attachments: map[string]attachment{}, resetTokens: map[string]resetToken{}, config: configuration, requests: map[metricKey]uint64{}, stop: make(chan struct{})}
	s.cmpConfig = attachmentConfig
	s.db, _ = sql.Open("pgx", configuration.DatabaseURL)
	if invalid := autStartupClockPreflight(s); invalid != "" {
		_ = json.NewEncoder(os.Stderr).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": invalid})
		os.Exit(2)
	}
	go initializeDatabase(s)
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPIWithState(s, mux)
	registerCMPUI(s, mux)
	server := &http.Server{Addr: configuration.Addr, Handler: requestID(dataGatewayBoundary(metrics(s, mux, dataRequestSecurity(s, mux)))), ReadHeaderTimeout: 5 * time.Second}
	go func() {
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			slog.Error("server_failed", "error", err)
			os.Exit(1)
		}
	}()
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, syscall.SIGTERM, syscall.SIGINT)
	<-sig
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	_ = server.Shutdown(ctx)
	close(s.stop)
	if s.db != nil {
		_ = s.db.Close()
	}
}

// CMP work-order 3.1-3.6: reject invalid or unwritable attachment storage before listening.
func loadCMPConfig() (cmpConfig, error) {
	p := os.Getenv("ATTACHMENT_STORE_PATH")
	if p == "" || !filepath.IsAbs(p) {
		return cmpConfig{}, fmt.Errorf("ATTACHMENT_STORE_PATH")
	}
	n, err := strconv.ParseInt(os.Getenv("ATTACHMENT_MAX_BYTES"), 10, 64)
	if err != nil || n < 1 || n > 26214400 {
		return cmpConfig{}, fmt.Errorf("ATTACHMENT_MAX_BYTES")
	}
	if err := os.MkdirAll(p, 0o750); err != nil {
		return cmpConfig{}, fmt.Errorf("ATTACHMENT_STORE_PATH")
	}
	test, err := os.CreateTemp(p, ".health-")
	if err != nil {
		return cmpConfig{}, fmt.Errorf("ATTACHMENT_STORE_PATH")
	}
	_ = test.Close()
	_ = os.Remove(test.Name())
	return cmpConfig{attachmentPath: p, attachmentMax: n}, nil
}

// Work-order FND-03 (6.1-6.4): unknown API routes keep the public JSON error contract.
func registerSYSUnknownAPI(mux *http.ServeMux) { registerSYSUnknownAPIWithState(nil, mux) }

func registerSYSUnknownAPIWithState(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/", func(w http.ResponseWriter, r *http.Request) {
		// SYS work-order 2.17: absent admin/staff handlers remain protected at
		// the API boundary, without claiming those operations are implemented.
		if s != nil && (strings.HasPrefix(r.URL.Path, "/api/v1/admin/") || strings.HasPrefix(r.URL.Path, "/api/v1/staff/")) {
			s.mu.Lock()
			actor := actorFrom(r, s)
			s.mu.Unlock()
			if actor == "" {
				apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
				return
			}
		}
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
	s.domainEvents, s.domainFingerprints, s.domainCursorKey = p.DomainEvents, p.DomainFingerprints, p.DomainCursorKey
	s.values, s.roles, s.sessions, s.fedIssued, s.fedActivity, s.users, s.attachments, s.audit, s.queues, s.reminders, s.revision = p.Values, p.Roles, p.Sessions, p.FedIssued, p.FedActivity, p.Users, p.Attachments, p.Audit, p.Queues, p.Reminders, p.Revision
	s.resetTokens = p.ResetTokens
	s.sessionTimes = p.SessionTimes
	s.serviceRequests, s.idempotency, s.nextRequest, s.eventVersions = p.ServiceRequests, p.Idempotency, p.NextRequest, p.EventVersions
	s.integrationClients = p.IntegrationClients
	s.imports, s.importedEmails = p.Imports, p.ImportedEmails
	s.sinkReceipts = p.SinkReceipts
	s.cmpRequests, s.cmpFields, s.namespaces, s.pages, s.charts, s.comments = p.CMPRequests, p.CMPFields, p.Namespaces, p.Pages, p.Charts, p.Comments
	s.categories, s.modules, s.records, s.revisions = p.Categories, p.Modules, p.Records, p.Revisions
	s.workflows, s.executions = p.Workflows, p.Executions
	if s.domainFingerprints == nil {
		s.domainFingerprints = s.dataEventBaselineLocked()
	}
	s.domainCommitted, _ = json.Marshal(s.persisted())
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
	if s.fedIssued == nil {
		s.fedIssued = map[string]time.Time{}
	}
	if s.fedActivity == nil {
		s.fedActivity = map[string]time.Time{}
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
	if s.serviceRequests == nil {
		s.serviceRequests = map[string]serviceRequest{}
	}
	if s.idempotency == nil {
		s.idempotency = map[string]idempotencyRecord{}
	}
	if s.eventVersions == nil {
		s.eventVersions = map[string]int{}
	}
	s.ensureIntegrationClient()
	if s.imports == nil {
		s.imports = map[string]dataImportOperation{}
	}
	if s.importedEmails == nil {
		s.importedEmails = map[string]bool{}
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
	if s.modules == nil {
		s.modules = map[string]cmpModule{}
	}
	if s.records == nil {
		s.records = map[string]map[string]cmpRecord{}
	}
	if s.revisions == nil {
		s.revisions = map[string][]cmpRevision{}
	}
	if s.workflows == nil {
		s.workflows = map[string]autWorkflow{}
	}
	s.provisionCMPCatalogue()
	s.provisionCityDirectory()
	if _, ok := s.users["staff@example.test"]; !ok {
		// Work-order SYS-02 (3.3.2, 10.5): seed credentials come from startup
		// configuration and are never persisted as plaintext.
		if password := os.Getenv("SEED_STAFF_PASSWORD"); password != "" {
			hash, err := hashPassword(password)
			if err == nil {
				s.users["staff@example.test"] = user{Email: "staff@example.test", PasswordHash: hash, Department: "public-works", Active: true}
				// CMP work-order 21.5: the clean deployment's staff fixture can administer Compose.
				if s.roles["staff@example.test"] == nil {
					s.roles["staff@example.test"] = map[string]bool{}
				}
				s.roles["staff@example.test"]["platform_administrator"] = true
				s.roles["staff@example.test"]["system.roles.write"] = true
			}
		}
	}
}

func (s *state) saveLocked() { autRecordClockLocked(s); s.commitDATAStateLocked() }

func (s *state) recordLocked(actor, object, action string, metadata map[string]string) {
	s.domainActorHint = actor
	defer func() { s.domainActorHint = "" }()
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
	token := sessionToken(r)
	actor := s.sessions[token]
	lifetime, exists := s.sessionTimes[token]
	now, clockValid := s.sysSessionLifetimeNowLocked(token)
	// SYS work-order 9.9-9.10: both sliding idle and absolute lifetimes apply.
	if !clockValid || actor == "" || !exists || lifetime.CreatedAt.IsZero() || lifetime.LastUsed.IsZero() || now.Sub(lifetime.LastUsed) >= 30*time.Minute || now.Sub(lifetime.CreatedAt) >= 8*time.Hour || !s.users[actor].Active {
		if actor != "" {
			delete(s.sessions, token)
			delete(s.sessionTimes, token)
			delete(s.values, sysFederationClockKey(token))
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
	if token := r.Header.Get("X-Session"); token != "" {
		return token
	}
	if auth := r.Header.Get("Authorization"); strings.HasPrefix(auth, "Bearer ") {
		return strings.TrimSpace(strings.TrimPrefix(auth, "Bearer "))
	}
	return ""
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
	// DATA work-order 8.5-8.8: retain the typed error envelope for inherited routes.
	if status >= 400 {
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
		next.ServeHTTP(rw, r)
		if rw.status == 0 {
			rw.status = http.StatusOK
		}
		// FND work-order 7.1-7.5: one correlated completion event per request.
		slog.Info("request_completed", "time", time.Now().Format(time.RFC3339), "component", "http", "event", "request_completed", "request_id", id, "method", r.Method, "path", sysSafeRequestLogPath(r), "status", rw.status)
	})
}

var validRequestID = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)

// Actual ServeMux patterns are server-owned; caller-supplied identifiers and
// unmatched paths can contain secrets and must never enter completion logs.
func sysSafeRequestLogPath(r *http.Request) string {
	route := r.Pattern
	if route == "" || route == "/" || route == "/api/" {
		return "unmatched"
	}
	return route
}
