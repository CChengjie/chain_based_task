package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"runtime"
	"strings"
	"testing"
	"time"
)

func mailDueFixture(t *testing.T, db *sql.DB) *state {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	t.Cleanup(cancel)
	s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	return s
}

func commitMailDueFixture(t *testing.T, s *state, due time.Time, attempts int) mailDelivery {
	t.Helper()
	s.txMu.Lock()
	defer s.txMu.Unlock()
	s.mu.Lock()
	defer s.mu.Unlock()
	ctx, cancel := s.operationContext()
	defer cancel()
	if err := s.beginDATAChangeLocked(ctx); err != nil {
		t.Fatal(err)
	}
	defer s.cancelDATAChangeLocked()
	s.requestActive = true
	defer func() { s.requestActive = false }()
	delivery, err := queueMailLocked(s, "platform.admin@city.example", mailMessage{Text: "mail scheduling fixture"})
	if err != nil {
		t.Fatal(err)
	}
	delivery.NextAttempt, delivery.Attempts = due, attempts
	saveMailLocked(s, delivery)
	if err := s.finishDATAChangeLocked(ctx); err != nil {
		t.Fatal(err)
	}
	return delivery
}

func TestMailFuturePendingDoesNotEnterBusinessTransaction(t *testing.T) {
	db := isolatedSYSDatabase(t)
	s := mailDueFixture(t, db)
	delivery := commitMailDueFixture(t, s, time.Now().Add(time.Hour), 0)
	var pending int
	if err := db.QueryRow(`SELECT count(*) FROM data_records WHERE model='mail_delivery' AND fields->>'state'='PENDING'`).Scan(&pending); err != nil || pending != 1 {
		t.Fatalf("future pending fixture not committed: count=%d err=%v", pending, err)
	}
	// Waiting on this lock proves entry into the business transaction path.
	// No actual SMTP service is needed because the only record is not due.
	s.txMu.Lock()
	done := make(chan struct{})
	go func() { processMailDue(s); close(done) }()
	entered := false
	started := time.Now()
	workerStack := ""
	select {
	case <-done:
	case <-time.After(time.Second):
		entered = true
		stack := make([]byte, 1<<20)
		length := runtime.Stack(stack, true)
		for _, block := range strings.Split(string(stack[:length]), "\n\n") {
			if strings.Contains(block, "processMailDue(") {
				workerStack = block
				break
			}
		}
	}
	s.txMu.Unlock()
	select {
	case <-done:
	case <-time.After(5 * time.Second):
		t.Fatal("worker did not finish after releasing test transaction lock")
	}
	if entered {
		t.Fatalf("future-only worker did not complete while business transaction lock was held; elapsed=%s; worker stack (distinguish mutex wait from DB/scheduling delay):\n%s", time.Since(started), workerStack)
	}
	stored, ok := readMailLocked(s, delivery.ID)
	if !ok || stored.State != "PENDING" || stored.Attempts != 0 || !stored.NextAttempt.Equal(delivery.NextAttempt) {
		t.Fatal("future delivery was changed")
	}
}

func TestMailDueFromAnotherStateIsVisibleBesideFutureWork(t *testing.T) {
	db := isolatedSYSDatabase(t)
	worker := mailDueFixture(t, db)
	future := commitMailDueFixture(t, worker, time.Now().Add(time.Hour), 0)
	processMailDue(worker)
	// Independent state instances must use committed DB state, never a local
	// cached deadline from the first future-only observation.
	other := mailDueFixture(t, db)
	due := commitMailDueFixture(t, other, time.Now().Add(-time.Second), 3)
	processMailDue(worker)
	loaded := mailDueFixture(t, db)
	stored, ok := readMailLocked(loaded, due.ID)
	if !ok || stored.State != "FAILED" || stored.Outcome != "ATTEMPTS_EXHAUSTED" || stored.Attempts != 3 {
		t.Fatal("newly committed due delivery was hidden by existing future work", stored)
	}
	unchanged, ok := readMailLocked(loaded, future.ID)
	if !ok || unchanged.State != "PENDING" || unchanged.Attempts != 0 || !unchanged.NextAttempt.Equal(future.NextAttempt) {
		t.Fatal("processing due mail changed the unrelated future delivery")
	}
}

func TestMailPendingResultIsCommittedBeforeDueFiltering(t *testing.T) {
	db := isolatedSYSDatabase(t)
	s := mailDueFixture(t, db)
	delivery := commitMailDueFixture(t, s, time.Now().Add(time.Hour), 0)
	// Model an already observed SMTP result whose persistence remains pending.
	// The recovery path must not issue SMTP or discard it because of a due hint.
	delivery.State, delivery.Outcome, delivery.Attempts = "ACCEPTED", "ACCEPTED", 1
	s.mu.Lock()
	s.mailResult = &delivery
	s.mu.Unlock()
	processMailDue(s)
	loaded := mailDueFixture(t, db)
	stored, ok := readMailLocked(loaded, delivery.ID)
	if !ok || stored.State != "ACCEPTED" || stored.Attempts != 1 || s.mailResult != nil {
		t.Fatal("pending SMTP result was hidden by future deadline filtering", stored)
	}
	count := 0
	for _, event := range loaded.audit {
		if event.Object == delivery.ID && event.Action == "mail.delivery_outcome" {
			count++
		}
	}
	if count != 1 {
		t.Fatalf("terminal delivery result must commit with exactly one audit event: %d", count)
	}
	before, err := json.Marshal(loaded.snapshot())
	if err != nil {
		t.Fatal(err)
	}
	processMailDue(loaded)
	after, err := json.Marshal(loaded.snapshot())
	if err != nil || string(before) != string(after) {
		t.Fatal("terminal delivery was changed on the next worker cycle", err)
	}
}
