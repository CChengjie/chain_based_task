package main

import (
	"fmt"
	"net"
	"net/http"
	"net/url"
	"os"
	"strconv"
	"strings"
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
	if !validWebURL(c.BaseURL, true) {
		bad = append(bad, "APP_BASE_URL")
	} else {
		c.BaseURL = strings.TrimSuffix(c.BaseURL, "/")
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
func metrics(s *state, next http.Handler) http.Handler {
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
		next.ServeHTTP(rw, r)
		if rw.status == 0 {
			rw.status = http.StatusOK
		}
		route := r.Pattern
		if route == "" || route == "/" || route == "/api/" {
			route = "unmatched"
		}
		s.metricsMu.Lock()
		s.requests[metricKey{method: boundedMethod(r.Method), path: route, service: s.config.MetricsName, status: rw.status}]++
		s.metricsMu.Unlock()
	})
}

func boundedMethod(method string) string {
	switch method {
	case "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS":
		return method
	}
	return "OTHER"
}
