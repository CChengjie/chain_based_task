package main

import (
	"crypto/rand"
	"encoding/hex"
	"net/http"
	"net/url"
	"os"
	"strings"
)

// Correlation and CORS run before authentication, including rejected requests.
func dataGatewayBoundary(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		id := r.Header.Get("X-Correlation-ID")
		if !validRequestID.MatchString(id) {
			id = w.Header().Get("X-Request-Id")
		}
		if !validRequestID.MatchString(id) {
			b := make([]byte, 16)
			if _, err := rand.Read(b); err != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "correlation unavailable", true)
				return
			}
			id = hex.EncodeToString(b)
		}
		w.Header().Set("X-Correlation-ID", id)
		r.Header.Set("X-Correlation-ID", id)
		if strings.HasPrefix(r.URL.Path, "/api/") {
			base, err := url.Parse(os.Getenv("APP_BASE_URL"))
			origin := r.Header.Get("Origin")
			allowed := err == nil && base.Scheme != "" && base.Host != "" && origin == base.Scheme+"://"+base.Host
			w.Header().Add("Vary", "Origin")
			if allowed {
				w.Header().Set("Access-Control-Allow-Origin", origin)
				w.Header().Set("Access-Control-Allow-Credentials", "true")
				w.Header().Set("Access-Control-Expose-Headers", "X-Correlation-ID, X-Request-Id, Retry-After")
			}
			if r.Method == http.MethodOptions && origin != "" && r.Header.Get("Access-Control-Request-Method") != "" {
				if allowed {
					w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
					w.Header().Set("Access-Control-Allow-Headers", "Authorization, Content-Type, X-CSRF-Token, X-Correlation-ID, X-Request-Id, If-Match, Idempotency-Key")
				}
				w.WriteHeader(http.StatusNoContent)
				return
			}
		}
		next.ServeHTTP(w, r)
	})
}
