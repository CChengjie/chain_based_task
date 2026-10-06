package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

type config struct {
	Addr, BaseURL, DatabaseURL, SessionSecret, Timezone, Seed, Build, LogLevel, MetricsName, MetricsUser, MetricsPassword string
	Metrics                                                                                                               bool
}

type metricKey struct {
	method, path, service string
	status                int
}

// FND work-order 4.1-4.5: validate the inherited bootstrap inputs as well as
// the additional SYS configuration before opening the listener.
func loadFNDConfig() (config, []string) {
	c := config{Addr: os.Getenv("HTTP_ADDR"), BaseURL: os.Getenv("APP_BASE_URL"), DatabaseURL: os.Getenv("DATABASE_URL"), SessionSecret: os.Getenv("SESSION_SECRET"), Timezone: os.Getenv("BENCHMARK_TIMEZONE"), Seed: os.Getenv("BENCHMARK_SEED"), Build: os.Getenv("BUILD_VERSION"), LogLevel: os.Getenv("LOG_LEVEL"), MetricsName: os.Getenv("HTTP_METRICS_NAME"), MetricsUser: os.Getenv("HTTP_METRICS_USERNAME"), MetricsPassword: os.Getenv("HTTP_METRICS_PASSWORD")}
	c.Metrics = os.Getenv("HTTP_METRICS") == "true"
	var bad []string
	if c.BaseURL == "" {
		bad = append(bad, "APP_BASE_URL")
	} else if u, err := url.Parse(c.BaseURL); err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.RawQuery != "" || u.Fragment != "" {
		bad = append(bad, "APP_BASE_URL")
	}
	if c.Addr == "" {
		bad = append(bad, "HTTP_ADDR")
	} else if _, port, err := net.SplitHostPort(c.Addr); err != nil || portNumber(port) < 1 || portNumber(port) > 65535 {
		bad = append(bad, "HTTP_ADDR")
	}
	if c.DatabaseURL == "" {
		bad = append(bad, "DATABASE_URL")
	} else if u, err := url.Parse(c.DatabaseURL); err != nil || (u.Scheme != "postgres" && u.Scheme != "postgresql") || u.Host == "" || strings.Trim(u.Path, "/") == "" {
		bad = append(bad, "DATABASE_URL")
	}
	if c.LogLevel != "debug" && c.LogLevel != "info" && c.LogLevel != "warn" && c.LogLevel != "error" {
		bad = append(bad, "LOG_LEVEL")
	}
	if !c.Metrics {
		bad = append(bad, "HTTP_METRICS")
	}
	for _, input := range []struct{ name, value string }{{"HTTP_METRICS_NAME", c.MetricsName}, {"HTTP_METRICS_USERNAME", c.MetricsUser}, {"HTTP_METRICS_PASSWORD", c.MetricsPassword}} {
		if input.value == "" {
			bad = append(bad, input.name)
		}
	}
	return c, bad
}

func portNumber(value string) int {
	port, _ := strconv.Atoi(value)
	return port
}

type statusWriter struct {
	http.ResponseWriter
	status int
}

func (w *statusWriter) WriteHeader(status int) {
	w.status = status
	w.ResponseWriter.WriteHeader(status)
}

func (w *statusWriter) Write(body []byte) (int, error) {
	if w.status == 0 {
		w.status = http.StatusOK
	}
	return w.ResponseWriter.Write(body)
}

// FND work-order 8.1-8.9: metrics are authenticated and labeled with bounded
// route patterns, never caller path text.
func metrics(s *state, next *http.ServeMux, protected ...http.Handler) http.Handler {
	var handler http.Handler = next
	if len(protected) > 0 {
		handler = protected[0]
	}
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/metrics" {
			user, password, ok := r.BasicAuth()
			if !ok || user != s.config.MetricsUser || password != s.config.MetricsPassword {
				w.Header().Set("WWW-Authenticate", `Basic realm="metrics"`)
				apiError(w, http.StatusUnauthorized, "UNAUTHORIZED", "metrics authentication required", false)
				return
			}
			w.Header().Set("Content-Type", "text/plain; version=0.0.4")
			s.metricsMu.Lock()
			defer s.metricsMu.Unlock()
			for key, count := range s.requests {
				fmt.Fprintf(w, "chi_requests_total{code=\"%d\",method=\"%s\",path=\"%s\",service=\"%s\"} %d\n", key.status, key.method, key.path, key.service, count)
			}
			return
		}
		rw := &statusWriter{ResponseWriter: w}
		handler.ServeHTTP(rw, r)
		if rw.status == 0 {
			rw.status = http.StatusOK
		}
		_, route := next.Handler(r)
		if route == "" || route == "/" || route == "/api/" {
			route = "unmatched"
		}
		s.metricsMu.Lock()
		s.requests[metricKey{method: r.Method, path: route, service: s.config.MetricsName, status: rw.status}]++
		s.metricsMu.Unlock()
	})
}

// FND work-order 5.7-5.12 and 11.1-11.9: database recovery applies the
// inherited schema and initial help before declaring readiness.
func initializeDatabase(s *state) {
	for {
		if err := s.db.Ping(); err == nil {
			_, err = s.db.Exec(`CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS runtime_sentinel (id INTEGER PRIMARY KEY CHECK (id = 1), value TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS help_content (help_key TEXT PRIMARY KEY, context_key TEXT NOT NULL, content TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1, updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
INSERT INTO schema_migrations(version) VALUES ('001_init') ON CONFLICT (version) DO NOTHING;
INSERT INTO help_content(help_key, context_key, content) VALUES
 ('public_request_submission','public.request.submit','Describe the issue, choose its type, and provide the location where City service is needed.'),
 ('anonymous_status_lookup','public.request.lookup','Enter the request number and the email used when the request was submitted.'),
 ('staff_triage','staff.request.triage','Confirm the service type, owning department, location, priority, and possible duplicate group.'),
 ('reassignment','staff.request.reassign','Choose an authorised primary assignee and explain why responsibility is changing.'),
 ('bulk_update','staff.request.bulk-update','Review the selected requests and confirm that the same change should apply to every eligible record.'),
 ('workflow_authoring','admin.workflow.author','Choose a trigger, add conditions and actions, test the workflow, then activate it.'),
 ('report_creation','staff.report.create','Choose a report, apply filters, grouping, and sorting, then save or export the result.'),
 ('branding_publication','admin.branding.publish','Preview mobile, tablet, and desktop views before publishing the new brand version.')
 ON CONFLICT (help_key) DO NOTHING;
CREATE TABLE IF NOT EXISTS sys_state (id INTEGER PRIMARY KEY CHECK (id = 1), payload JSONB NOT NULL);
INSERT INTO schema_migrations(version) VALUES ('002_sys_state') ON CONFLICT (version) DO NOTHING;`)
			if err == nil {
				err = s.loadDatabase()
			}
			if err == nil {
				s.mu.Lock()
				s.ready = true
				s.dbErr = nil
				s.mu.Unlock()
				return
			}
			s.mu.Lock()
			s.dbErr = err
			s.mu.Unlock()
		} else {
			s.mu.Lock()
			s.dbErr = err
			s.mu.Unlock()
		}
		select {
		case <-time.After(500 * time.Millisecond):
		case <-s.stop:
			return
		}
	}
}

func (s *state) loadDatabase() error {
	var data []byte
	err := s.db.QueryRow(`SELECT payload FROM sys_state WHERE id = 1`).Scan(&data)
	if err == sql.ErrNoRows {
		// Import an older JSON volume exactly once, then use PostgreSQL only.
		s.mu.Lock()
		defer s.mu.Unlock()
		s.load()
		data, err = json.Marshal(s.persisted())
		if err != nil {
			return err
		}
		_, err = s.db.Exec(`INSERT INTO sys_state(id, payload) VALUES (1, $1) ON CONFLICT (id) DO NOTHING`, string(data))
		return err
	}
	if err != nil {
		return err
	}
	var persisted persistedState
	if err := json.Unmarshal(data, &persisted); err != nil {
		return err
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	needsCatalogue := persisted.Values["cmp.catalogue.provisioned.2026.3"] == ""
	s.restore(persisted)
	s.ensureState()
	if needsCatalogue {
		s.commitDATAStateLocked()
		if s.dbErr != nil {
			return s.dbErr
		}
	}
	return nil
}
