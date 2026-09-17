package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"net/http"
	"net/http/httptest"
	"testing"
)

func signedCallback(t *testing.T, server *httptest.Server, body, secret string) *http.Response {
	t.Helper()
	mac := hmac.New(sha256.New, []byte(secret))
	_, _ = mac.Write([]byte(body))
	req, err := http.NewRequest(http.MethodPost, server.URL+"/api/v1/ops/recovery/callback", bytes.NewBufferString(body))
	if err != nil {
		t.Fatal(err)
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-CivicWorks-Signature", "sha256="+hex.EncodeToString(mac.Sum(nil)))
	resp, err := server.Client().Do(req)
	if err != nil {
		t.Fatal(err)
	}
	return resp
}

func TestCivicWorksCallbackSignatureReplayAndVersion(t *testing.T) {
	t.Setenv("CIVICWORKS_WEBHOOK_SECRET", "test-secret")
	s := &state{dataPath: t.TempDir(), values: map[string]string{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}, users: map[string]user{}, attachments: map[string]attachment{}}
	mux := http.NewServeMux()
	registerOPS(s, mux)
	server := httptest.NewServer(mux)
	defer server.Close()

	body := `{"event_id":"EVT-1","work_order_id":"WO-1","status":"IN_PROGRESS","version":2}`
	resp := signedCallback(t, server, body, "wrong-secret")
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusUnauthorized {
		t.Fatalf("invalid signature: got %d", resp.StatusCode)
	}

	resp = signedCallback(t, server, body, "test-secret")
	resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("valid callback: got %d", resp.StatusCode)
	}

	resp = signedCallback(t, server, body, "test-secret")
	resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("replay must be idempotent: got %d", resp.StatusCode)
	}

	stale := `{"event_id":"EVT-2","work_order_id":"WO-1","status":"ASSIGNED","version":1}`
	resp = signedCallback(t, server, stale, "test-secret")
	resp.Body.Close()
	if resp.StatusCode != http.StatusConflict {
		t.Fatalf("stale version: got %d", resp.StatusCode)
	}
}
