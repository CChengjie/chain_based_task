package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"net/http"
	"net/http/httptest"
	"strconv"
	"strings"
	"testing"
	"time"
)

func TestDATARecordsOfficeSinkSignatureReplayAndReceipt(t *testing.T) {
	secret := strings.Repeat("s", 32)
	t.Setenv("GATEWAY_SINK_SECRET", secret)
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@example.test"] = user{Email: "admin@example.test", ActorType: "staff", Roles: []string{"platform_administrator"}, Active: true}
	s.sessions["admin-session"] = "admin@example.test"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerDATASink(s, mux)
	post := func(path, body, timestamp string, signed bool) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodPost, path, strings.NewReader(body))
		r.Header.Set("X-Sink-Timestamp", timestamp)
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write([]byte(timestamp + "." + body))
		signature := hex.EncodeToString(mac.Sum(nil))
		if !signed {
			signature = strings.Repeat("0", 64)
		}
		r.Header.Set("X-Sink-Signature", signature)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	path := "/api/gateway/sink/records-office"
	now := strconv.FormatInt(time.Now().Unix(), 10)
	body := `{"message_id":"receipt-1","export_entity":"accounts","generated_at":"2026-09-20T09:41:07Z","row_count":2}`
	if w := post(path, body, now, false); w.Code != http.StatusUnauthorized || len(s.data.Receipts) != 0 || !strings.Contains(w.Body.String(), "INVALID_SIGNATURE") {
		t.Fatalf("bad signature: %d %s", w.Code, w.Body.String())
	}
	if w := post(path, body, strconv.FormatInt(time.Now().Add(-301*time.Second).Unix(), 10), true); w.Code != http.StatusUnauthorized || len(s.data.Receipts) != 0 {
		t.Fatalf("stale signature: %d %s", w.Code, w.Body.String())
	}
	if w := post("/api/gateway/sink/not-registered", body, now, true); w.Code != http.StatusNotFound || len(s.data.Receipts) != 0 {
		t.Fatalf("unknown sink: %d %s", w.Code, w.Body.String())
	}
	first := post(path, body, now, true)
	if first.Code != http.StatusAccepted || len(s.data.Receipts) != 1 || !strings.Contains(first.Body.String(), "receipt-1") {
		t.Fatalf("accepted: %d %s", first.Code, first.Body.String())
	}
	if replay := post(path, body, now, true); replay.Code != http.StatusAccepted || replay.Body.String() != first.Body.String() || len(s.data.Receipts) != 1 {
		t.Fatalf("replay changed receipt: %d %s", replay.Code, replay.Body.String())
	}
	invalid := post(path, `{"export_entity":"accounts"}`, now, true)
	if invalid.Code != http.StatusUnprocessableEntity || len(s.data.Receipts) != 2 || s.data.Receipts[1].MessageID != nil || !strings.Contains(invalid.Body.String(), "/message_id") {
		t.Fatalf("invalid signed message not retained: %d %s", invalid.Code, invalid.Body.String())
	}
	r := httptest.NewRequest(http.MethodGet, path+"/messages", nil)
	r.Header.Set("X-Session", "admin-session")
	listed := httptest.NewRecorder()
	mux.ServeHTTP(listed, r)
	if listed.Code != http.StatusOK || !strings.Contains(listed.Body.String(), `"message_id":null`) || strings.Contains(listed.Body.String(), secret) || strings.Contains(listed.Body.String(), "export_entity") {
		t.Fatalf("receipt listing leaked data: %d %s", listed.Code, listed.Body.String())
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	if len(reloaded.data.Receipts) != 2 || reloaded.data.Receipts[0].ReceiptID != s.data.Receipts[0].ReceiptID {
		t.Fatalf("sink receipts lost after restart: %+v", reloaded.data.Receipts)
	}
}
