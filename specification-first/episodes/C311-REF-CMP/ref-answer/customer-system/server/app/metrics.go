package app

import (
	"crypto/sha256"
	"crypto/subtle"
	"fmt"
	"net/http"
	"sort"
	"strconv"
	"sync"
)

type metricKey struct {
	code   string
	method string
	path   string
}

type RequestMetrics struct {
	service  string
	username [sha256.Size]byte
	password [sha256.Size]byte
	mu       sync.Mutex
	counts   map[metricKey]uint64
}

func NewRequestMetrics(service, username, password string) *RequestMetrics {
	return &RequestMetrics{
		service:  service,
		username: sha256.Sum256([]byte(username)),
		password: sha256.Sum256([]byte(password)),
		counts:   make(map[metricKey]uint64),
	}
}

func (metrics *RequestMetrics) Observe(status int, method, path string) {
	metrics.mu.Lock()
	defer metrics.mu.Unlock()
	metrics.counts[metricKey{code: http.StatusText(status), method: method, path: path}]++
}

func (metrics *RequestMetrics) ServeHTTP(writer http.ResponseWriter, request *http.Request) {
	username, password, ok := request.BasicAuth()
	usernameHash := sha256.Sum256([]byte(username))
	passwordHash := sha256.Sum256([]byte(password))
	if !ok || subtle.ConstantTimeCompare(usernameHash[:], metrics.username[:]) != 1 || subtle.ConstantTimeCompare(passwordHash[:], metrics.password[:]) != 1 {
		writer.Header().Set("WWW-Authenticate", `Basic realm="Metrics"`)
		writer.WriteHeader(http.StatusUnauthorized)
		return
	}

	metrics.mu.Lock()
	keys := make([]metricKey, 0, len(metrics.counts))
	for key := range metrics.counts {
		keys = append(keys, key)
	}
	sort.Slice(keys, func(i, j int) bool {
		if keys[i].path != keys[j].path {
			return keys[i].path < keys[j].path
		}
		if keys[i].method != keys[j].method {
			return keys[i].method < keys[j].method
		}
		return keys[i].code < keys[j].code
	})
	counts := make(map[metricKey]uint64, len(metrics.counts))
	for key, value := range metrics.counts {
		counts[key] = value
	}
	metrics.mu.Unlock()

	writer.Header().Set("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
	_, _ = fmt.Fprintln(writer, "# HELP chi_requests_total How many HTTP requests were processed.")
	_, _ = fmt.Fprintln(writer, "# TYPE chi_requests_total counter")
	for _, key := range keys {
		_, _ = fmt.Fprintf(writer, "chi_requests_total{code=%s,method=%s,path=%s,service=%s} %d\n",
			strconv.Quote(key.code), strconv.Quote(key.method), strconv.Quote(key.path), strconv.Quote(metrics.service), counts[key])
	}
}
