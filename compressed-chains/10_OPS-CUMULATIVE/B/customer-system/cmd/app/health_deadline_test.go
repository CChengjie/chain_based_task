package main

import (
	"database/sql"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestHealthBlackholeDatabaseHasBoundedSafeResponse(t *testing.T) {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	stop := make(chan struct{})
	defer close(stop)
	go func() {
		for {
			conn, err := listener.Accept()
			if err != nil {
				return
			}
			go func() { defer conn.Close(); <-stop }()
		}
	}()
	db, err := sql.Open("pgx", "postgres://health:private-health-password@"+listener.Addr().String()+"/health?sslmode=disable")
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	s := &state{ready: true, db: db}
	mux := http.NewServeMux()
	registerFND01(s, mux)
	server := httptest.NewServer(mux)
	defer server.Close()
	started := time.Now()
	client := &http.Client{Timeout: 4 * time.Second}
	response, err := client.Get(server.URL + "/healthz")
	elapsed := time.Since(started)
	if err != nil {
		t.Fatal(err)
	}
	defer response.Body.Close()
	if response.StatusCode != 503 || elapsed > 3*time.Second {
		t.Fatalf("unbounded outage status=%d elapsed=%s", response.StatusCode, elapsed)
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest("GET", "/healthz", nil))
	for _, secret := range []string{"private-health-password", "postgres://", listener.Addr().String()} {
		if strings.Contains(w.Body.String(), secret) {
			t.Fatalf("health leaked dependency detail %q", secret)
		}
	}
	if !strings.Contains(w.Body.String(), "TEMPORARILY_UNAVAILABLE") {
		t.Fatal(w.Body.String())
	}
}

func TestHealthStateWriterCannotDefeatDependencyDeadline(t *testing.T) {
	s := &state{ready: true}
	mux := http.NewServeMux()
	registerFND01(s, mux)
	s.mu.Lock()
	defer s.mu.Unlock()
	server := httptest.NewServer(mux)
	defer server.Close()
	started := time.Now()
	client := &http.Client{Timeout: 4 * time.Second}
	response, err := client.Get(server.URL + "/healthz")
	if err != nil {
		t.Fatal(err)
	}
	defer response.Body.Close()
	if response.StatusCode != 503 || time.Since(started) > 3*time.Second {
		t.Fatal("held state writer defeated health deadline")
	}
}
