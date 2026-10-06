package main

import (
	"io"
	"net"
	"testing"
	"time"
)

func TestAUTMailDurableAcceptanceDeduplicatesWithoutAwaitingSMTP(t *testing.T) {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	go func() {
		for {
			c, err := listener.Accept()
			if err != nil {
				return
			}
			io.WriteString(c, "550 terminal failure\r\n")
			c.Close()
		}
	}()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SENDER", "city@example.test")
	s := autRuntimeTestState(t)
	defer func() {
		for i := 0; i < 100; i++ {
			s.mu.Lock()
			pending := false
			for _, d := range s.sysMailStoreLocked().Deliveries {
				pending = pending || d.State == "PENDING"
			}
			s.mu.Unlock()
			if !pending {
				return
			}
			time.Sleep(10 * time.Millisecond)
		}
		t.Error("mail fixture did not terminate its worker")
	}()
	s.roles["designer@test"]["service_agent"] = true
	legacyCalls := 0
	s.sendMail = func(to, subject, body string) error { legacyCalls++; return nil }
	item := autWorkflow{RunAs: "designer@test"}
	action := map[string]any{"kind": "SEND_MAIL", "to": []any{`"resident@example.test"`}, "subject": `"Durable acceptance"`, "body": `"Plain text"`}
	first := autPerformAction(s, item, "execution-one", 0, action, map[string]any{})
	replay := autPerformAction(s, item, "execution-one", 0, action, map[string]any{})
	if first.Outcome != "SUCCEEDED" || first.DeliveryID == nil || replay.DeliveryID == nil || *first.DeliveryID != *replay.DeliveryID || legacyCalls != 0 {
		t.Fatalf("workflow waited for synchronous SMTP or duplicated delivery: %+v %+v calls=%d", first, replay, legacyCalls)
	}
	s.mu.Lock()
	store := s.sysMailStoreLocked()
	delivery := store.Deliveries[*first.DeliveryID]
	count := len(store.Deliveries)
	s.mu.Unlock()
	if count != 1 || delivery.Actor != "designer@test" || delivery.Message.Text != "Plain text" {
		t.Fatal(count, delivery)
	}
	second := autPerformAction(s, item, "execution-one", 1, action, map[string]any{})
	if second.DeliveryID == nil || *second.DeliveryID == *first.DeliveryID {
		t.Fatal("distinct action position reused idempotency key")
	}
}

func TestAUTMailChecksCurrentIdentityAuthorityBeforeDurableWrite(t *testing.T) {
	s := autRuntimeTestState(t)
	action := map[string]any{"kind": "SEND_MAIL", "to": []any{`"resident@example.test"`}, "subject": `"Restricted"`, "body": `"Body"`}
	result := autPerformAction(s, autWorkflow{RunAs: "designer@test"}, "execution-denied", 0, action, map[string]any{})
	if result.Outcome != "FAILED" || result.Reason == nil || *result.Reason != "FORBIDDEN" || len(s.sysMailStoreLocked().Deliveries) != 0 {
		t.Fatal(result)
	}
}

func TestAUTNonStaffConfiguredIdentityIsUnavailable(t *testing.T) {
	s := autRuntimeTestState(t)
	account := s.users["designer@test"]
	account.ActorType = "unknown"
	s.users[account.Email] = account
	result := autPerformAction(s, autWorkflow{RunAs: account.Email}, "execution-nonstaff", 0, map[string]any{"kind": "SEND_MAIL"}, map[string]any{})
	if result.Reason == nil || *result.Reason != "RUN_AS_UNAVAILABLE" {
		t.Fatal(result)
	}
}
