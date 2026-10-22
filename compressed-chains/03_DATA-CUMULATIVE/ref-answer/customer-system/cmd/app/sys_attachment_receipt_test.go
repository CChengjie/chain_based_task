package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
	"time"
)

func resolveAttachmentReceipt(handler http.Handler, token, session string) *httptest.ResponseRecorder {
	body, _ := json.Marshal(map[string]string{"attachment_token": token})
	r := httptest.NewRequest(http.MethodPost, "/api/v1/portal/attachments/resolve", strings.NewReader(string(body)))
	if session != "" {
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: session})
	}
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, r)
	return w
}

func stageReceiptForTest(t *testing.T, handler http.Handler, session string) map[string]any {
	t.Helper()
	before := time.Now()
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, attachmentRequest(t, "receipt.txt", "text/plain", []byte("receipt-private-body"), session))
	var body map[string]any
	if w.Code != http.StatusCreated || json.Unmarshal(w.Body.Bytes(), &body) != nil {
		t.Fatalf("stage: %d %s", w.Code, w.Body.String())
	}
	expiry, err := time.Parse(time.RFC3339, body["expires_at"].(string))
	if err != nil || expiry.Before(before.Add(time.Hour).Truncate(time.Second)) || expiry.After(time.Now().Add(time.Hour)) {
		t.Fatalf("receipt lifetime is not 3600 seconds: %s", w.Body.String())
	}
	return body
}

func TestSYSAttachmentReceiptResolutionAuthorityAndExpiry(t *testing.T) {
	s := sysTestState(t)
	for _, actor := range []string{"owner", "other"} {
		s.users[actor] = user{ID: actor, Email: actor, Active: true}
		s.sessions[actor+"-session"] = actor
		s.sessionTimes[actor+"-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerSYS05(s, mux)
	owned := stageReceiptForTest(t, mux, "owner-session")
	anonymous := stageReceiptForTest(t, mux, "")
	for _, tc := range []struct {
		name, token, session string
		status               int
	}{
		{"owner", owned["attachment_token"].(string), "owner-session", 200},
		{"owner anonymous", owned["attachment_token"].(string), "", 401},
		{"other account", owned["attachment_token"].(string), "other-session", 403},
		{"anonymous bearer", anonymous["attachment_token"].(string), "", 200},
		{"authenticated bearer", anonymous["attachment_token"].(string), "other-session", 200},
		{"unknown token", strings.Repeat("f", 64), "owner-session", 404},
		{"identifier is not token", owned["attachment_id"].(string), "owner-session", 404},
		{"missing token", "", "owner-session", 422},
	} {
		t.Run(tc.name, func(t *testing.T) {
			w := resolveAttachmentReceipt(mux, tc.token, tc.session)
			if w.Code != tc.status {
				t.Fatalf("receipt: %d %s", w.Code, w.Body.String())
			}
			for _, forbidden := range []string{"receipt-private-body", `"attachment_token":`, "token_digest", "content_base64"} {
				if strings.Contains(w.Body.String(), forbidden) {
					t.Fatalf("receipt exposed body or credential: %s", w.Body.String())
				}
			}
			if w.Code == 200 {
				var got map[string]any
				_ = json.Unmarshal(w.Body.Bytes(), &got)
				want := owned
				if tc.token == anonymous["attachment_token"] {
					want = anonymous
				}
				if len(got) != 5 {
					t.Fatalf("unexpected receipt metadata: %s", w.Body.String())
				}
				for _, key := range []string{"attachment_id", "filename", "media_type", "size", "expires_at"} {
					if got[key] != want[key] {
						t.Fatalf("metadata changed for %s: %s", key, w.Body.String())
					}
				}
			} else if strings.Contains(w.Body.String(), "attachment_id") || strings.Contains(w.Body.String(), "receipt.txt") {
				t.Fatalf("denied receipt exposed metadata: %s", w.Body.String())
			}
		})
	}
	owner := s.users["owner"]
	owner.Active = false
	s.users["owner"] = owner
	if w := resolveAttachmentReceipt(mux, owned["attachment_token"].(string), "owner-session"); w.Code != 401 {
		t.Fatalf("disabled owner retained receipt authority: %d %s", w.Code, w.Body.String())
	}
	owner.Active = true
	s.users["owner"] = owner
	s.sessions["owner-session"] = "owner"
	s.sessionTimes["owner-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	for _, issued := range []map[string]any{owned, anonymous} {
		item := s.attachments[issued["attachment_id"].(string)]
		// This is an expiry-branch unit fixture, not the real one-hour acceptance run.
		item.ExpiresAt = time.Now().Add(-time.Nanosecond)
		s.attachments[item.ID] = item
		if w := resolveAttachmentReceipt(mux, issued["attachment_token"].(string), "owner-session"); w.Code != 404 || strings.Contains(w.Body.String(), "receipt.txt") {
			t.Fatalf("expired receipt accepted or exposed metadata: %d %s", w.Code, w.Body.String())
		}
	}
	for _, tc := range []struct {
		id     string
		status int
	}{{owned["attachment_id"].(string), 200}, {owned["attachment_token"].(string), 404}, {anonymous["attachment_id"].(string), 401}} {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/attachments/"+tc.id, nil)
		r.Header.Set("X-Session", "owner-session")
		if w := attachmentCall(mux, r); w.Code != tc.status {
			t.Fatalf("receipt resolution changed download boundary: %d %s", w.Code, w.Body.String())
		}
	}
}

func TestSYSAttachmentReceiptsRemainUsableAfterDatabaseRestart(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	first := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(first)
	if !first.ready.Load() {
		t.Fatal(first.dbErr)
	}
	first.users["receipt-owner"] = user{ID: "receipt-owner", Email: "receipt-owner", Active: true}
	first.sessions["receipt-session"] = "receipt-owner"
	first.sessionTimes["receipt-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYS05(first, mux)
	handler := transactionalRequests(first, mux)
	owned := stageReceiptForTest(t, handler, "receipt-session")
	anonymous := stageReceiptForTest(t, handler, "")
	restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	if !restarted.ready.Load() {
		t.Fatal(restarted.dbErr)
	}
	nextMux := http.NewServeMux()
	registerSYS05(restarted, nextMux)
	next := transactionalRequests(restarted, nextMux)
	for _, issued := range []map[string]any{owned, anonymous} {
		id, token := issued["attachment_id"].(string), issued["attachment_token"].(string)
		if !reflect.DeepEqual(first.attachments[id], restarted.attachments[id]) || restarted.attachments[id].TokenDigest == token {
			t.Fatal("restart lost or exposed receipt identity, digest, ownership or expiry")
		}
		if w := resolveAttachmentReceipt(next, token, "receipt-session"); w.Code != 200 {
			t.Fatalf("persisted receipt unusable: %d %s", w.Code, w.Body.String())
		}
	}
}

func TestLegacyAttachmentMetadataCannotMintReceipt(t *testing.T) {
	s := sysTestState(t)
	s.users["owner"] = user{Email: "owner", Active: true}
	s.sessions["owner-session"] = "owner"
	s.sessionTimes["owner-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYS05(s, mux)
	body, _ := json.Marshal(attachment{ID: "legacy", Name: "legacy.txt", Owner: "owner", MediaType: "text/plain", ContentBase64: "eA==", TokenDigest: resetTokenDigest("chosen-receipt"), ExpiresAt: time.Now().Add(48 * time.Hour)})
	r := httptest.NewRequest(http.MethodPost, "/api/v1/system/attachments", strings.NewReader(string(body)))
	r.Header.Set("X-Session", "owner-session")
	if w := attachmentCall(mux, r); w.Code != 201 {
		t.Fatalf("legitimate owned metadata write failed: %d %s", w.Code, w.Body.String())
	}
	if w := resolveAttachmentReceipt(mux, "chosen-receipt", "owner-session"); w.Code != 404 {
		t.Fatalf("legacy input minted an unbounded receipt: %d %s", w.Code, w.Body.String())
	}
}
