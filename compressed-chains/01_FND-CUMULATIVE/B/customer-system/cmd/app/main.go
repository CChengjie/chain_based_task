package main

import (
	"encoding/json"
	"net/http"
	"os"
	"sync"
)

type state struct {
	mu       sync.Mutex
	stage    string
	dataPath string
	values   map[string]string
	roles    map[string]map[string]bool
	sessions map[string]string
	audit    []map[string]string
}

type feature func(*state, *http.ServeMux)

var registrations []feature

func features() []feature { return registrations }

func main() {
	s := &state{dataPath: "/data", values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}}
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
