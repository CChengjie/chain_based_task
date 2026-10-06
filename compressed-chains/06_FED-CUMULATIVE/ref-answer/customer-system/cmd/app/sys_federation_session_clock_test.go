package main

import (
	"encoding/json"
	"net/http"
	"net/url"
	"testing"
	"time"
)

func controlledFederation(t *testing.T) (*sysOIDCTestHarness, *http.Client, string) {
	h := newSYSOIDCTestHarness(t)
	t.Setenv("BENCHMARK_NOW", "2026-10-04T10:00:00Z")
	client := h.browser()
	status, _, _ := h.login(t, client)
	if status != 200 {
		t.Fatal(status)
	}
	base, _ := url.Parse(h.app.URL)
	for _, c := range client.Jar.Cookies(base) {
		if c.Name == "city311_session" {
			return h, client, c.Value
		}
	}
	t.Fatal("real provider callback did not issue session")
	return nil, nil, ""
}
func controlledProfile(t *testing.T, h *sysOIDCTestHarness, client *http.Client) int {
	t.Helper()
	response, e := client.Get(h.app.URL + "/api/v1/auth/profile")
	if e != nil {
		t.Fatal(e)
	}
	defer response.Body.Close()
	var body map[string]any
	json.NewDecoder(response.Body).Decode(&body)
	return response.StatusCode
}
func TestFederationClockPinsLaunchInputAndRetainsRealProviderValidation(t *testing.T) {
	h, client, token := controlledFederation(t)
	initial := h.s.sessionTimes[token]
	t.Setenv("BENCHMARK_NOW", "2036-10-04T10:00:00Z")
	if controlledProfile(t, h, client) != 200 {
		t.Fatal("changing workflow clock moved a live session clock")
	}
	h.s.mu.Lock()
	now, valid := h.s.sysSessionLifetimeNowLocked(token)
	h.s.mu.Unlock()
	if !valid || now.Sub(initial.CreatedAt) > time.Minute || now.Before(initial.CreatedAt) {
		t.Fatal("pinned monotonic session clock drift", now, initial)
	}
}
func TestFederationControlledIdleThresholdRequiresActualSessionUse(t *testing.T) {
	h, client, _ := controlledFederation(t)
	h.s.mu.Lock()
	h.s.federationClock.Base = h.s.federationClock.Base.Add(1799 * time.Second)
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 200 {
		t.Fatal("session expired before30minute idle threshold")
	}
	h.s.mu.Lock()
	h.s.federationClock.Base = h.s.federationClock.Base.Add(1801 * time.Second)
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 401 {
		t.Fatal("session survived30minute inactivity")
	}
}
func TestFederationControlledAbsoluteExpiryDespiteContinuedActivity(t *testing.T) {
	h, client, _ := controlledFederation(t)
	for i := 0; i < 31; i++ {
		h.s.mu.Lock()
		h.s.federationClock.Base = h.s.federationClock.Base.Add(15 * time.Minute)
		h.s.mu.Unlock()
		if controlledProfile(t, h, client) != 200 {
			t.Fatal("active session expired before8h", i)
		}
	}
	h.s.mu.Lock()
	h.s.federationClock.Base = h.s.federationClock.Base.Add(899 * time.Second)
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 200 {
		t.Fatal("session expired before absolute8h boundary")
	}
	h.s.mu.Lock()
	h.s.federationClock.Base = h.s.federationClock.Base.Add(2 * time.Second)
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 401 {
		t.Fatal("continued activity extended absolute8h lifetime")
	}
}
func TestFederationControlledClockRollbackAndModeChangeFailClosed(t *testing.T) {
	h, client, token := controlledFederation(t)
	h.s.mu.Lock()
	h.s.federationClock.Base = h.s.federationClock.Base.Add(-time.Hour)
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 401 {
		t.Fatal("clockrollback extended authenticated session")
	}
	if _, exists := h.s.sessions[token]; exists {
		t.Fatal("invalid clock session not revoked")
	}
	h, client, token = controlledFederation(t)
	t.Setenv("BENCHMARK_NOW", "")
	h.s.mu.Lock()
	h.s.federationClock = nil
	h.s.mu.Unlock()
	if controlledProfile(t, h, client) != 401 {
		t.Fatal("controlled session survived incompatible host clock epoch")
	}
}
