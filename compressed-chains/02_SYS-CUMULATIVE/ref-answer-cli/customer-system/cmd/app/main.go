package main

import (
	"c311-ref-stage/migrations"
	"context"
	"crypto/rand"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"log/slog"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/signal"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"syscall"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"
)

type config struct {
	Addr, BaseURL, DatabaseURL, SessionSecret, Timezone, Seed, Build, LogLevel, MetricsName, MetricsUser, MetricsPassword string
	Extra                                                                                                                 map[string]string
	Metrics                                                                                                               bool
}
type state struct {
	mu              sync.Mutex
	stage, dataPath string
	values          map[string]string
	roles           map[string]map[string]bool
	sessions        map[string]string
	audit           []map[string]string
	config          config
	ready           bool
	requests        map[metricKey]uint64
	db              *sql.DB
	dbErr           error
	stop            chan struct{}
}
type metricKey struct {
	method, path, service string
	status                int
}
type feature func(*state, *http.ServeMux)

var registrations []feature
var buildVersion = "city311-development"

func features() []feature { return registrations }

func loadConfig() (config, []string) {
	c := config{Addr: os.Getenv("HTTP_ADDR"), BaseURL: os.Getenv("APP_BASE_URL"), DatabaseURL: os.Getenv("DATABASE_URL"), SessionSecret: os.Getenv("SESSION_SECRET"), Timezone: os.Getenv("BENCHMARK_TIMEZONE"), Seed: os.Getenv("BENCHMARK_SEED"), Build: os.Getenv("BUILD_VERSION"), LogLevel: os.Getenv("LOG_LEVEL"), MetricsName: os.Getenv("HTTP_METRICS_NAME"), MetricsUser: os.Getenv("HTTP_METRICS_USERNAME"), MetricsPassword: os.Getenv("HTTP_METRICS_PASSWORD")}
	c.Metrics = os.Getenv("HTTP_METRICS") == "true"
	var bad []string
	// Work-order 4.1-4.3: every active input is required/validated before listen.
	if c.BaseURL == "" {
		bad = append(bad, "APP_BASE_URL")
	} else if u, e := url.Parse(c.BaseURL); e != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.Path != "" || u.RawPath != "" || u.RawQuery != "" || u.Fragment != "" {
		bad = append(bad, "APP_BASE_URL")
	}
	if c.Addr == "" {
		bad = append(bad, "HTTP_ADDR")
	} else if _, p, e := net.SplitHostPort(c.Addr); e != nil || portNumber(p) < 1 || portNumber(p) > 65535 {
		bad = append(bad, "HTTP_ADDR")
	}
	if c.DatabaseURL == "" {
		bad = append(bad, "DATABASE_URL")
	} else if u, e := url.Parse(c.DatabaseURL); e != nil || (u.Scheme != "postgres" && u.Scheme != "postgresql") || u.Host == "" || strings.Trim(u.Path, "/") == "" {
		bad = append(bad, "DATABASE_URL")
	}
	if c.LogLevel != "debug" && c.LogLevel != "info" && c.LogLevel != "warn" && c.LogLevel != "error" {
		bad = append(bad, "LOG_LEVEL")
	}
	if !c.Metrics {
		bad = append(bad, "HTTP_METRICS")
	}
	if c.MetricsName == "" {
		bad = append(bad, "HTTP_METRICS_NAME")
	}
	if c.MetricsUser == "" {
		bad = append(bad, "HTTP_METRICS_USERNAME")
	}
	if c.MetricsPassword == "" {
		bad = append(bad, "HTTP_METRICS_PASSWORD")
	}
	bad = append(bad, validateSYSConfig(&c)...)
	return c, bad
}
func main() {
	if len(os.Args) > 1 && os.Args[1] == "version" {
		fmt.Println(buildVersion)
		return
	}
	slog.SetDefault(slog.New(slog.NewJSONHandler(os.Stderr, &slog.HandlerOptions{ReplaceAttr: func(_ []string, a slog.Attr) slog.Attr {
		if a.Key == slog.LevelKey {
			a.Value = slog.StringValue(strings.ToLower(a.Value.String()))
		}
		return a
	}})))
	c, bad := loadConfig()
	dataPath := os.Getenv("DATA_PATH")
	if dataPath == "" {
		dataPath = "/data"
	}
	s := &state{dataPath: dataPath, values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, config: c, requests: map[metricKey]uint64{}, stop: make(chan struct{})}
	for _, input := range bad {
		// Work-order 4.4-4.5: JSON diagnostic names only the invalid input.
		slog.Error("configuration_invalid", "component", "bootstrap", "event", "config_invalid", "input", input)
	}
	if len(bad) > 0 {
		os.Exit(2)
	}
	if len(bad) == 0 {
		s.db, _ = sql.Open("pgx", c.DatabaseURL)
		go initializeDatabase(s)
		go s.mailWorker()
	}
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if strings.HasPrefix(r.URL.Path, "/api/") {
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			return
		}
		if r.URL.Path == "/" {
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			_, _ = w.Write([]byte(`<!doctype html><html><body><main><h1>City311</h1><form><label>Language <select name="language"><option>EN</option><option>ES</option><option>VI</option></select></label><input aria-label="Request description"><button type="submit">Submit</button></form></main></body></html>`))
			return
		}
		http.NotFound(w, r)
	})
	server := &http.Server{Addr: c.Addr, Handler: requestID(metrics(s, mux)), ReadHeaderTimeout: 5 * time.Second}
	go func() {
		if e := server.ListenAndServe(); e != nil && e != http.ErrServerClosed {
			slog.Error("server_failed", "component", "http")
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
func jsonResponse(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}
func apiError(w http.ResponseWriter, status int, code, msg string, retry bool) {
	jsonResponse(w, status, map[string]any{"error": code, "message": msg, "retryable": retry})
}
func requireMethod(w http.ResponseWriter, r *http.Request, method string) bool {
	if r.Method == method {
		return true
	}
	w.Header().Set("Allow", method)
	apiError(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
	return false
}
func requestID(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		id := r.Header.Get("X-Request-Id")
		valid, _ := regexp.MatchString(`^[A-Za-z0-9._-]{1,64}$`, id)
		if !valid {
			b := make([]byte, 16)
			_, _ = rand.Read(b)
			id = hex.EncodeToString(b)
		}
		rw := &statusWriter{ResponseWriter: w}
		rw.Header().Set("X-Request-Id", id)
		r.Header.Set("X-Request-Id", id)
		ctx, cancel := context.WithTimeout(r.Context(), 3*time.Second)
		defer cancel()
		*r = *r.WithContext(ctx)
		func() {
			defer func() {
				if recover() != nil {
					apiError(rw, 500, "INTERNAL_ERROR", "request could not be completed", false)
				}
			}()
			next.ServeHTTP(rw, r)
		}()
		if rw.status == 0 {
			rw.status = 200
		}
		// Work-order 7.1-7.6: one structured completion event with a bounded route.
		path := r.Pattern
		if path == "" || path == "/" {
			path = "unmatched"
		}
		slog.Info("request_completed", "time", time.Now().Format(time.RFC3339), "component", "http", "event", "request_completed", "request_id", id, "method", boundedMethod(r.Method), "path", path, "status", rw.status)
	})
}
func metrics(s *state, next *http.ServeMux) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/metrics" {
			u, p, ok := r.BasicAuth()
			if !ok || u != s.config.MetricsUser || p != s.config.MetricsPassword {
				w.Header().Set("WWW-Authenticate", `Basic realm="metrics"`)
				apiError(w, 401, "UNAUTHORIZED", "metrics authentication required", false)
				return
			}
			w.Header().Set("Content-Type", "text/plain; version=0.0.4")
			// Work-order 8.5-8.7: emit counters for each completed request label.
			s.mu.Lock()
			defer s.mu.Unlock()
			for key, n := range s.requests {
				fmt.Fprintf(w, "chi_requests_total{code=\"%d\",method=%q,path=%q,service=%q} %d\n", key.status, key.method, key.path, key.service, n)
			}
			return
		}
		rw := &statusWriter{ResponseWriter: w}
		next.ServeHTTP(rw, r)
		if rw.status == 0 {
			rw.status = http.StatusOK
		}
		// Work-order 8.5-8.7: bound path labels to registered route patterns.
		_, route := next.Handler(r)
		if route == "" || route == "/" {
			route = "unmatched"
		}
		s.mu.Lock()
		s.requests[metricKey{method: boundedMethod(r.Method), path: route, service: s.config.MetricsName, status: rw.status}]++
		s.mu.Unlock()
	})
}
func portNumber(s string) int { n, _ := strconv.Atoi(s); return n }

func migrateAndProvision(ctx context.Context, s *state) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	files, err := migrations.Files.ReadDir(".")
	if err != nil {
		return err
	}
	for _, file := range files {
		content, err := migrations.Files.ReadFile(file.Name())
		if err != nil {
			return err
		}
		if _, err := tx.ExecContext(ctx, string(content)); err != nil {
			return err
		}
	}
	catalogue := readCatalogue()
	for key, contextKey := range helpContexts {
		content, err := json.Marshal(catalogue.Help[contextKey])
		if err != nil {
			return err
		}
		if _, err := tx.ExecContext(ctx, `INSERT INTO help_content(help_key, context_key, content) VALUES ($1,$2,$3) ON CONFLICT (help_key) DO NOTHING`, key, contextKey, string(content)); err != nil {
			return err
		}
	}
	if err := provisionSYS(ctx, tx, s.config); err != nil {
		return err
	}
	return tx.Commit()
}

func initializeDatabase(s *state) {
	for {
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		err := s.db.PingContext(ctx)
		if err == nil {
			err = migrateAndProvision(ctx, s)
		}
		cancel()
		s.mu.Lock()
		s.dbErr = err
		if err == nil {
			s.ready = true
		}
		s.mu.Unlock()
		if err == nil {
			return
		}
		select {
		case <-time.After(500 * time.Millisecond):
		case <-s.stop:
			return
		}
	}
}

func (s *state) isReady() bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.ready
}

type statusWriter struct {
	http.ResponseWriter
	status int
}

func (w *statusWriter) WriteHeader(code int) { w.status = code; w.ResponseWriter.WriteHeader(code) }
func (w *statusWriter) Write(p []byte) (int, error) {
	if w.status == 0 {
		w.status = 200
	}
	return w.ResponseWriter.Write(p)
}

func boundedMethod(method string) string {
	switch method {
	case "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "CONNECT", "TRACE":
		return method
	default:
		return "OTHER"
	}
}
