package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/mail"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

// Workflow acceptance uses the durable mail store. SMTP execution and retries
// belong to attemptSysMail, independently of the workflow's terminal result.
func autEnqueueMail(s *state, identity, executionID string, position int, recipients []string, subject, body string) (string, string) {
	if len(recipients) == 0 || strings.TrimSpace(subject) == "" || strings.TrimSpace(body) == "" || strings.ContainsAny(subject, "\r\n") {
		return "", "INVALID_VALUE"
	}
	for _, address := range recipients {
		parsed, err := mail.ParseAddress(address)
		if err != nil || parsed.Address != address || strings.ContainsAny(address, "\r\n") {
			return "", "TYPE_MISMATCH"
		}
	}
	message := sysMailMessage{Subject: subject, Sender: os.Getenv("MAIL_SENDER"), Recipients: recipients, Text: body}
	normalized := message
	normalized.Recipients = append([]string(nil), recipients...)
	sort.Strings(normalized.Recipients)
	raw, _ := json.Marshal(normalized)
	fingerprint := requestFingerprint(raw)
	digest := sha256.Sum256([]byte(executionID + ":" + strconv.Itoa(position)))
	key := "workflow:" + hex.EncodeToString(digest[:])
	s.mu.Lock()
	actor, active := autRunAsLocked(s, identity)
	if !active {
		s.mu.Unlock()
		return "", "RUN_AS_UNAVAILABLE"
	}
	allowed := false
	for _, role := range []string{"service_agent", "supervisor", "department_manager", "platform_administrator"} {
		allowed = allowed || s.permitted(actor, role) || s.users[actor].ActorType == role
	}
	if !allowed {
		s.mu.Unlock()
		return "", "FORBIDDEN"
	}
	store := s.sysMailStoreLocked()
	if id, exists := store.Keys[key]; exists {
		d := store.Deliveries[id]
		s.mu.Unlock()
		if d.Actor != actor || store.Fingerprints[id] != fingerprint {
			return "", "IDEMPOTENCY_CONFLICT"
		}
		return id, ""
	}
	id := fmt.Sprintf("mail_%d_%d", time.Now().UnixNano(), len(store.Deliveries))
	d := sysMailDelivery{ID: id, Key: id, Actor: actor, Message: message, Recipients: recipients, State: "PENDING"}
	store.Deliveries[id] = d
	store.Keys[key] = id
	store.Fingerprints[id] = fingerprint
	s.saveSysMailLocked(store)
	s.recordLocked(actor, id, "mail.created", map[string]string{"entity_type": "mail_delivery", "source_channel": "automation", "correlation_id": executionID})
	s.mu.Unlock()
	go s.attemptSysMail(id)
	return id, ""
}
