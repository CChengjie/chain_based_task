package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCivicWorksCallbackUpdatesRequestAndRejectsReplayVersion(t *testing.T) {
	t.Setenv("CIVICWORKS_WEBHOOK_SECRET", "callback-secret")
	c311Mu.Lock()
	c311Requests = map[string]serviceRequest{"SR-1": {ID: "SR-1", Number: "SR-1", Status: "ASSIGNED"}}
	c311Idempotency = map[string]string{}
	civicWorksEvents = map[string]bool{}
	civicWorksVersions = map[string]int{}
	c311Mu.Unlock()
	mux := http.NewServeMux()
	registerC311(nil, mux)
	registerCivicWorksCallback(nil, mux)
	body := `{"event_id":"EVT-1","work_order_id":"WO-1","source_case_id":"SR-1","status":"IN_PROGRESS","version":2}`
	send := func(payload, secret string) *httptest.ResponseRecorder {
		mac := hmac.New(sha256.New, []byte(secret))
		_, _ = mac.Write([]byte(payload))
		req := httptest.NewRequest(http.MethodPost, "/api/v1/civicworks/callback", bytes.NewBufferString(payload))
		req.Header.Set("X-CivicWorks-Signature", "sha256="+hex.EncodeToString(mac.Sum(nil)))
		rec := httptest.NewRecorder()
		mux.ServeHTTP(rec, req)
		return rec
	}
	if rec := send(body, "wrong"); rec.Code != http.StatusUnauthorized {
		t.Fatalf("bad signature: %d", rec.Code)
	}
	if rec := send(body, "callback-secret"); rec.Code != http.StatusOK {
		t.Fatalf("valid callback: %d %s", rec.Code, rec.Body.String())
	}
	req := httptest.NewRequest(http.MethodGet, "/api/v1/service-requests/SR-1", nil)
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, req)
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), "IN_PROGRESS") {
		t.Fatalf("updated request: %d %s", rec.Code, rec.Body.String())
	}
	if rec := send(body, "callback-secret"); rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), "duplicate") {
		t.Fatalf("replay: %d %s", rec.Code, rec.Body.String())
	}
	stale := `{"event_id":"EVT-2","work_order_id":"WO-1","source_case_id":"SR-1","status":"ASSIGNED","version":1}`
	if rec := send(stale, "callback-secret"); rec.Code != http.StatusConflict {
		t.Fatalf("stale: %d %s", rec.Code, rec.Body.String())
	}
}
