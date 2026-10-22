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

// A failed terminal commit retains a worker guard. Its database connection must
// be released on shutdown and reacquired after a connection failure, without
// sending the in-memory accepted result a second time.
func TestMailPendingResultGuardCancellationAndConnectionLoss(t *testing.T) {
	endpoint := os.Getenv("SYS_MAIL_TEST_OBSERVER")
	if endpoint == "" {
		t.Skip("requires isolated City Mailpit and PostgreSQL")
	}
	for _, mode := range []string{"shutdown", "connection-loss"} {
		t.Run(mode, func(t *testing.T) {
			db := isolatedSYSDatabase(t)
			ctx, cancel := context.WithCancel(context.Background())
			defer cancel()
			s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
			initializeDatabase(s)
			if !s.ready.Load() {
				t.Fatal(s.dbErr)
			}
			if _, err := db.Exec(`ALTER TABLE sys_audit ADD CONSTRAINT reject_guard_outcome CHECK(payload->>'event_type' <> 'mail.delivery_outcome')`); err != nil {
				t.Fatal(err)
			}
			token, err := newSessionToken()
			if err != nil {
				t.Fatal(err)
			}
			recipient := "guard-" + token + "@resident.example"
			delivery, err := queueMailLocked(s, "actor", mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{recipient}, Subject: "Guard lifecycle", Text: "Deliver once"})
			if err != nil {
				t.Fatal(err)
			}
			processMailDue(s)
			countMessages := func() int {
				t.Helper()
				client := &http.Client{Timeout: 3 * time.Second}
				response, err := client.Get(endpoint + "/api/v1/search?query=" + url.QueryEscape("to:"+recipient))
				if err != nil {
					t.Fatal(err)
				}
				defer response.Body.Close()
				if response.StatusCode != 200 {
					t.Fatal("observer status", response.StatusCode)
				}
				var body struct{ Messages []struct{ ID string } }
				if err := json.NewDecoder(response.Body).Decode(&body); err != nil {
					t.Fatal(err)
				}
				return len(body.Messages)
			}
			if count := countMessages(); count != 1 {
				t.Fatalf("SMTP accepted messages=%d want=1", count)
			}
			var guardPID int
			if err := db.QueryRow(`SELECT pid FROM pg_locks WHERE locktype='advisory' AND classid=3112026 AND objid=4 AND objsubid=2 AND granted AND database=(SELECT oid FROM pg_database WHERE datname=current_database())`).Scan(&guardPID); err != nil {
				t.Fatalf("pending result has no live worker guard: %v", err)
			}
			if mode == "connection-loss" {
				var stopped bool
				if err := db.QueryRow(`SELECT pg_terminate_backend($1)`, guardPID).Scan(&stopped); err != nil || !stopped {
					t.Fatalf("owned worker connection termination=%v err=%v", stopped, err)
				}
				if _, err := db.Exec(`ALTER TABLE sys_audit DROP CONSTRAINT reject_guard_outcome`); err != nil {
					t.Fatal(err)
				}
				processMailDue(s)
				var state string
				var attempts, audits int
				if err := db.QueryRow(`SELECT fields->>'state',(fields->>'attempts')::integer FROM data_records WHERE model='mail_delivery' AND source_key=$1`, delivery.ID).Scan(&state, &attempts); err != nil {
					t.Fatal(err)
				}
				if err := db.QueryRow(`SELECT count(*) FROM sys_audit WHERE payload->>'entity_id'=$1 AND payload->>'event_type'='mail.delivery_outcome'`, delivery.ID).Scan(&audits); err != nil {
					t.Fatal(err)
				}
				if state != "ACCEPTED" || attempts != 1 || audits != 1 {
					t.Fatalf("connection recovery did not commit accepted result atomically: state=%s attempts=%d audits=%d", state, attempts, audits)
				}
				if count := countMessages(); count != 1 {
					t.Fatalf("connection recovery resent accepted result: messages=%d", count)
				}
			}
			cancel()
			deadline := time.Now().Add(time.Second)
			for db.Stats().InUse != 0 && time.Now().Before(deadline) {
				time.Sleep(10 * time.Millisecond)
			}
			if n := db.Stats().InUse; n != 0 {
				t.Errorf("shutdown retained %d database connections", n)
			}
			closed := make(chan error, 1)
			go func() { closed <- db.Close() }()
			select {
			case err := <-closed:
				if err != nil {
					t.Fatal(err)
				}
			case <-time.After(time.Second):
				t.Fatal("database close exceeded bounded shutdown budget")
			}
		})
	}
}

func TestMailScheduleOnlyCommitPreservesTypedMetadataAndEvents(t *testing.T) {
	db := isolatedSYSDatabase(t)
	s := mailDueFixture(t, db)
	delivery := commitMailDueFixture(t, s, time.Now().Add(time.Hour), 1)
	snapshot := func() string {
		t.Helper()
		var value string
		if err := db.QueryRow(`SELECT jsonb_build_object('metadata',(SELECT payload FROM sys_records WHERE id='__metadata'),'typed',(SELECT to_jsonb(d) FROM data_records d WHERE model='mail_delivery' AND source_key=$1),'events',(SELECT COALESCE(jsonb_agg(payload ORDER BY id),'[]') FROM data_events))::text`, delivery.ID).Scan(&value); err != nil {
			t.Fatal(err)
		}
		return value
	}
	before := snapshot()
	delivery.NextAttempt = time.Now().Add(5 * time.Second)
	s.mailResult = &delivery
	processMailDue(s)
	if after := snapshot(); after != before {
		t.Fatal("scheduling-only commit changed typed metadata, versions, timestamps or events")
	}
	var encoded, payload string
	if err := db.QueryRow(`SELECT payload#>>'{}' FROM sys_records WHERE id=$1`, "mail/"+delivery.ID).Scan(&payload); err != nil {
		t.Fatal(err)
	}
	var stored mailDelivery
	if err := json.Unmarshal([]byte(payload), &stored); err != nil {
		t.Fatal(err)
	}
	encoded = stored.NextAttempt.Format(time.RFC3339Nano)
	if !stored.NextAttempt.Equal(delivery.NextAttempt) || stored.Attempts != 1 || stored.State != "PENDING" || s.mailResult != nil {
		t.Fatalf("scheduling-only commit lost retry state: next=%s attempts=%d state=%s", encoded, stored.Attempts, stored.State)
	}
}
