package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/url"
	"os"
	"testing"
	"time"
)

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
	if !s.ready {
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
	if count := messageCount(recipient); count != 1 || s.transactionError == nil {
		t.Fatalf("expected accepted SMTP and failed terminal commit: messages=%d error=%v", count, s.transactionError)
	}
	other.NextAttempt = time.Now()
	saveMailLocked(s, other)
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
}
