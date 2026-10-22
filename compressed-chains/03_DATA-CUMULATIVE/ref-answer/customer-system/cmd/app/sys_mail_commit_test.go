package main

import (
	"context"
	"encoding/json"
	"net"
	"net/http"
	"net/url"
	"os"
	"testing"
	"time"
)

func TestMailAttemptCommitFailureDoesNotConnectAndRecovers(t *testing.T) {
	endpoint := os.Getenv("SYS_MAIL_TEST_OBSERVER")
	if endpoint == "" {
		t.Skip("requires isolated City Mailpit and PostgreSQL; see DELIVERY-NOTES.md")
	}
	db := isolatedSYSDatabase(t)
	s := mailDueFixture(t, db)
	token, err := newSessionToken()
	if err != nil {
		t.Fatal(err)
	}
	recipient := "attempt-failure-" + token + "@resident.example"
	delivery, err := queueMailLocked(s, "actor", mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{recipient}, Subject: "Commit before SMTP", Text: "Deliver once"})
	if err != nil {
		t.Fatal(err)
	}
	if _, err := db.Exec(`ALTER TABLE data_records ADD CONSTRAINT reject_mail_attempt CHECK(model <> 'mail_delivery' OR (fields->>'attempts')::integer = 0)`); err != nil {
		t.Fatal(err)
	}
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	connected := make(chan struct{}, 1)
	go func() {
		connection, err := listener.Accept()
		if err == nil {
			connected <- struct{}{}
			_ = connection.Close()
		}
	}()
	mailAddress := os.Getenv("MAIL_SMTP_ADDR")
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	processMailDue(s)
	select {
	case <-connected:
		t.Fatal("SMTP connection was attempted before the attempt count committed")
	case <-time.After(100 * time.Millisecond):
	}
	var attempts int
	if err := db.QueryRow(`SELECT (fields->>'attempts')::integer FROM data_records WHERE model='mail_delivery' AND source_key=$1`, delivery.ID).Scan(&attempts); err != nil || attempts != 0 {
		t.Fatalf("failed transaction persisted an attempt: attempts=%d err=%v", attempts, err)
	}
	stored, ok := readMailLocked(s, delivery.ID)
	if !ok || stored.State != "PENDING" || stored.Attempts != 0 {
		t.Fatal("failed transaction did not restore the pending delivery", stored)
	}
	if _, err := db.Exec(`ALTER TABLE data_records DROP CONSTRAINT reject_mail_attempt`); err != nil {
		t.Fatal(err)
	}
	t.Setenv("MAIL_SMTP_ADDR", mailAddress)
	processMailDue(s)
	processMailDue(s)
	loaded := mailDueFixture(t, db)
	stored, ok = readMailLocked(loaded, delivery.ID)
	if !ok || stored.State != "ACCEPTED" || stored.Attempts != 1 || stored.Outcome != "ACCEPTED" {
		t.Fatal("delivery did not recover after the attempt commit succeeded", stored)
	}
	client := &http.Client{Timeout: 3 * time.Second}
	response, err := client.Get(endpoint + "/api/v1/search?query=" + url.QueryEscape("to:"+recipient))
	if err != nil {
		t.Fatal(err)
	}
	defer response.Body.Close()
	var body struct{ Messages []struct{ ID string } }
	if response.StatusCode != http.StatusOK {
		t.Fatal("mail observer returned", response.StatusCode)
	}
	if err := json.NewDecoder(response.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	if len(body.Messages) != 1 {
		t.Fatalf("recovered delivery count=%d want=1", len(body.Messages))
	}
}

func TestMailAcceptanceIsNotRetriedAfterTerminalCommitFailure(t *testing.T) {
	endpoint := os.Getenv("SYS_MAIL_TEST_OBSERVER")
	if endpoint == "" {
		t.Skip("requires isolated City Mailpit and PostgreSQL; see DELIVERY-NOTES.md")
	}
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	if _, err := db.Exec(`ALTER TABLE sys_audit ADD CONSTRAINT reject_mail_terminal CHECK(payload->>'event_type' <> 'mail.delivery_outcome')`); err != nil {
		t.Fatal(err)
	}
	token, err := newSessionToken()
	if err != nil {
		t.Fatal(err)
	}
	recipient := "commit-failure-" + token + "@resident.example"
	delivery, err := queueMailLocked(s, "actor", mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{recipient}, Subject: "Accepted before failed commit", Text: "Deliver once"})
	if err != nil {
		t.Fatal(err)
	}
	otherRecipient := "queued-" + token + "@resident.example"
	other, err := queueMailLocked(s, "actor", mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{otherRecipient}, Subject: "Wait for prior result", Text: "Deliver later"})
	if err != nil {
		t.Fatal(err)
	}
	other.NextAttempt = time.Now().Add(time.Hour)
	saveMailLocked(s, other)
	client := &http.Client{Timeout: 3 * time.Second}
	messageCount := func(address string) int {
		t.Helper()
		response, err := client.Get(endpoint + "/api/v1/search?query=" + url.QueryEscape("to:"+address))
		if err != nil {
			t.Fatal(err)
		}
		defer response.Body.Close()
		var body struct{ Messages []struct{ ID string } }
		if err := json.NewDecoder(response.Body).Decode(&body); err != nil {
			t.Fatal(err)
		}
		return len(body.Messages)
	}
	processMailDue(s)
	deadline := time.Now().Add(3 * time.Second)
	for messageCount(recipient) == 0 && time.Now().Before(deadline) {
		time.Sleep(20 * time.Millisecond)
	}
	if count := messageCount(recipient); count != 1 {
		t.Fatalf("expected accepted SMTP before failed terminal commit: messages=%d", count)
	}
	var persistedState string
	var terminalAudits, deliveryEvents int
	if err := db.QueryRow(`SELECT fields->>'state' FROM data_records WHERE model='mail_delivery' AND source_key=$1`, delivery.ID).Scan(&persistedState); err != nil {
		t.Fatal(err)
	}
	if err := db.QueryRow(`SELECT count(*) FROM sys_audit WHERE payload->>'entity_id'=$1 AND payload->>'event_type'='mail.delivery_outcome'`, delivery.ID).Scan(&terminalAudits); err != nil {
		t.Fatal(err)
	}
	if err := db.QueryRow(`SELECT count(*) FROM data_events WHERE payload->>'resource_type'='mail_delivery' AND payload->>'resource_id'=$1`, delivery.ID).Scan(&deliveryEvents); err != nil {
		t.Fatal(err)
	}
	if persistedState != "PENDING" || terminalAudits != 0 || deliveryEvents != 2 {
		t.Fatalf("failed outcome commit was not atomic: state=%s audits=%d delivery events=%d", persistedState, terminalAudits, deliveryEvents)
	}
	otherWorker := mailDueFixture(t, db)
	processMailDue(otherWorker)
	if count := messageCount(recipient); count != 1 {
		t.Fatalf("another worker resent an accepted but uncommitted delivery: messages=%d", count)
	}
	other.NextAttempt = time.Now()
	// Fixture changes use the same refresh-and-commit boundary as HTTP. The
	// database worker deliberately does not rewrite an HTTP-owned snapshot.
	s.mu.Lock()
	if err := s.beginDATAChangeLocked(ctx); err != nil {
		s.mu.Unlock()
		t.Fatal(err)
	}
	s.requestActive = true
	saveMailLocked(s, other)
	s.requestActive = false
	if err := s.finishDATAChangeLocked(ctx); err != nil {
		s.mu.Unlock()
		t.Fatal(err)
	}
	s.mu.Unlock()
	processMailDue(s)
	if count, otherCount := messageCount(recipient), messageCount(otherRecipient); count != 1 || otherCount != 0 {
		t.Fatalf("SMTP sent while accepted result was uncommitted: accepted_messages=%d want=1 other_messages=%d want=0", count, otherCount)
	}
	cancelled, stop := context.WithCancel(context.Background())
	stop()
	s.ctx = cancelled
	started := time.Now()
	processMailDue(s)
	if elapsed := time.Since(started); elapsed > time.Second {
		t.Fatalf("cancelled terminal persistence blocked for %s", elapsed)
	}
	s.ctx = ctx
	if _, err := db.Exec(`ALTER TABLE sys_audit DROP CONSTRAINT reject_mail_terminal`); err != nil {
		t.Fatal(err)
	}
	processMailDue(s)
	processMailDue(s)
	if count := messageCount(recipient); count != 1 {
		t.Fatalf("persisting the accepted result sent another message: messages=%d", count)
	}
	if count := messageCount(otherRecipient); count != 1 {
		t.Fatalf("queued message did not resume after persistence recovered: messages=%d", count)
	}
	reloaded := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(reloaded)
	stored, ok := readMailLocked(reloaded, delivery.ID)
	if !ok || stored.State != "ACCEPTED" || stored.Attempts != 1 || stored.Outcome != "ACCEPTED" {
		t.Fatalf("accepted result was not durably recovered: %+v", stored)
	}
	terminalEvents := 0
	for _, event := range reloaded.audit {
		if event.Object == delivery.ID && event.Action == "mail.delivery_outcome" {
			terminalEvents++
		}
	}
	if terminalEvents != 1 {
		t.Fatalf("terminal audit events=%d want=1", terminalEvents)
	}
	if err := db.QueryRow(`SELECT count(*) FROM data_events WHERE payload->>'resource_type'='mail_delivery' AND payload->>'resource_id'=$1`, delivery.ID).Scan(&deliveryEvents); err != nil || deliveryEvents != 3 {
		t.Fatalf("recovered outcome must produce one DATA update: events=%d want=3 err=%v", deliveryEvents, err)
	}
	processMailDue(reloaded)
	if count := messageCount(recipient); count != 1 {
		t.Fatalf("restarted worker resent committed accepted delivery: messages=%d", count)
	}
}
