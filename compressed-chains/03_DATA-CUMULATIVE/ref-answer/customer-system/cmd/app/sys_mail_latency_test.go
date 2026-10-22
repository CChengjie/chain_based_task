package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"runtime"
	"strings"
	"sync"
	"testing"
	"time"
)

// The accepted 10,000-account import boundary (also covered by data_bulk_test.go)
// plus accumulated audit history must not move SMTP
// retries behind unrelated business snapshot work. Use real PostgreSQL, the
// production worker and concurrent public delivery-status reads, not db=nil.
func TestMailRetryDeadlineWithPostgreSQLHistoryAndStatusReads(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Minute)
	defer cancel()
	s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	s.mu.Lock()
	s.requestActive = true
	now := time.Now()
	actor := "mail-latency-admin@example.test"
	s.users[actor] = user{ID: "mail-latency-admin", Email: actor, LoginIdentifier: "mail-latency-admin", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}}
	s.sessions["mail-latency-session"] = actor
	s.sessionTimes["mail-latency-session"] = sessionLifetime{CreatedAt: now, LastUsed: now}
	for i := 0; i < 10000; i++ {
		email := fmt.Sprintf("history-%04d@example.test", i)
		s.users[email] = user{ID: fmt.Sprintf("history-%04d", i), Email: email, LoginIdentifier: fmt.Sprintf("history-%04d", i), DisplayName: "Retained resident", ActorType: "constituent", Active: true}
		s.recordLocked(actor, s.users[email].ID, "account.created", nil)
	}
	s.requestActive = false
	if err := s.persistWithContext(ctx); err != nil {
		s.mu.Unlock()
		t.Fatal(err)
	}
	s.mu.Unlock()

	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	type observation struct {
		connected, failed time.Time
		attempts          int
		err               error
	}
	observed := make(chan observation, 4)
	deliveryID := make(chan string, 1)
	go func() {
		id := <-deliveryID
		for {
			connection, err := listener.Accept()
			if err != nil {
				return
			}
			o := observation{connected: time.Now()}
			// An independent connection must already see the durable attempt.
			o.err = db.QueryRowContext(ctx, `SELECT (fields->>'attempts')::integer FROM data_records WHERE model='mail_delivery' AND source_key=$1`, id).Scan(&o.attempts)
			_, writeErr := io.WriteString(connection, "421 temporarily unavailable\r\n")
			o.failed = time.Now()
			if o.err == nil {
				o.err = writeErr
			}
			_ = connection.Close()
			observed <- o
		}
	}()
	s.mu.Lock()
	delivery, err := queueMailLocked(s, actor, mailMessage{Sender: "noreply@city.example", Recipients: []string{"recipient@example.test"}, Subject: "Retry timing", Text: "Persistent delivery"})
	s.mu.Unlock()
	if err != nil {
		t.Fatal(err)
	}
	deliveryID <- delivery.ID
	mux := http.NewServeMux()
	registerSYSMail(s, mux)
	server := httptest.NewServer(transactionalRequests(s, mux))
	defer server.Close()
	pollContext, stopPolling := context.WithCancel(ctx)
	var readers sync.WaitGroup
	pollErrors := make(chan error, 2)
	for i := 0; i < 2; i++ {
		readers.Add(1)
		go func() {
			defer readers.Done()
			for pollContext.Err() == nil {
				request, _ := http.NewRequestWithContext(pollContext, "GET", server.URL+"/api/v1/staff/mail/"+delivery.ID, nil)
				request.AddCookie(&http.Cookie{Name: "city311_session", Value: "mail-latency-session"})
				response, err := server.Client().Do(request)
				if err != nil {
					if pollContext.Err() == nil {
						pollErrors <- err
					}
					return
				}
				_, _ = io.Copy(io.Discard, response.Body)
				_ = response.Body.Close()
				if response.StatusCode != 200 {
					pollErrors <- fmt.Errorf("delivery read returned %d", response.StatusCode)
					return
				}
				select {
				case <-pollContext.Done():
					return
				case <-time.After(150 * time.Millisecond):
				}
			}
		}()
	}
	defer func() { stopPolling(); readers.Wait() }()
	startMailWorker(s)
	defer func() {
		close(s.stop)
		cancel()
		stopPolling()
		readers.Wait()
		// Both the original and repaired worker must actually exit. Waiting on
		// txMu alone does not cover the database worker's independent guard.
		until := time.Now().Add(5 * time.Second)
		for {
			stack := make([]byte, 1<<20)
			length := runtime.Stack(stack, true)
			workerRunning := strings.Contains(string(stack[:length]), "startMailWorker.func1")
			if !workerRunning && db.Stats().InUse == 0 {
				return
			}
			if time.Now().After(until) {
				t.Errorf("worker cleanup incomplete: running=%v database connections=%d", workerRunning, db.Stats().InUse)
				return
			}
			time.Sleep(20 * time.Millisecond)
		}
	}()
	var attempts []observation
	deadline := time.NewTimer(45 * time.Second)
	defer deadline.Stop()
	for len(attempts) < 3 {
		select {
		case o := <-observed:
			if o.err != nil || o.attempts != len(attempts)+1 {
				t.Fatalf("SMTP preceded its durable claim: attempt=%d err=%v", o.attempts, o.err)
			}
			attempts = append(attempts, o)
		case err := <-pollErrors:
			t.Fatal(err)
		case <-deadline.C:
			t.Fatalf("mail retry did not complete: attempts=%d", len(attempts))
		}
	}
	for i, expected := range []time.Duration{time.Second, 5 * time.Second} {
		interval := attempts[i+1].connected.Sub(attempts[i].failed)
		t.Logf("retry %d: failure-to-connect=%s", i+1, interval)
		if interval < expected-50*time.Millisecond || interval > expected+1250*time.Millisecond {
			t.Errorf("retry %d: interval %s outside [%s,%s] with committed history and concurrent status reads", i+1, interval, expected-50*time.Millisecond, expected+1250*time.Millisecond)
		}
	}
	stopPolling()
	readers.Wait()
	deadline.Reset(10 * time.Second)
	for {
		var payload []byte
		if err := db.QueryRowContext(ctx, `SELECT payload FROM sys_records WHERE id=$1`, "mail/"+delivery.ID).Scan(&payload); err != nil {
			t.Fatal(err)
		}
		var encoded string
		var stored mailDelivery
		if err := json.Unmarshal(payload, &encoded); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal([]byte(encoded), &stored); err != nil {
			t.Fatal(err)
		}
		if stored.State == "FAILED" && stored.Attempts == 3 {
			break
		}
		select {
		case <-deadline.C:
			t.Fatal("terminal retry state was not committed")
		case <-time.After(50 * time.Millisecond):
		}
	}
	var auditCount, eventCount int
	if err := db.QueryRowContext(ctx, `SELECT count(*) FROM sys_audit WHERE payload->>'entity_id'=$1 AND payload->>'event_type'='mail.delivery_outcome'`, delivery.ID).Scan(&auditCount); err != nil {
		t.Fatal(err)
	}
	if err := db.QueryRowContext(ctx, `SELECT count(*) FROM data_events WHERE payload->>'resource_id'=$1 AND payload->>'resource_type'='mail_delivery' AND payload->>'change_kind'='UPDATED'`, delivery.ID).Scan(&eventCount); err != nil {
		t.Fatal(err)
	}
	if auditCount != 1 || eventCount < 4 {
		t.Fatalf("missing durable outcomes: terminal audits=%d DATA updates=%d", auditCount, eventCount)
	}
}
