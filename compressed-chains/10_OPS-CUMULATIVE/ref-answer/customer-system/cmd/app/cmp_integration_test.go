package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestCMPAndDATAFeaturesRegisterTogether(t *testing.T) {
	s := &state{}
	s.ensureState()
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	registerCMPUI(s, mux)
}

func TestCMPInheritedProtectedFallback(t *testing.T) {
	now := time.Now()
	s := &state{
		dataPath:     t.TempDir(),
		sessions:     map[string]string{"staff-session": "staff@example.test"},
		sessionTimes: map[string]sessionLifetime{"staff-session": {CreatedAt: now, LastUsed: now}},
		users:        map[string]user{"staff@example.test": {Email: "staff@example.test", Active: true}},
	}
	mux := http.NewServeMux()
	registerSYSUnknownAPIWithState(s, mux)
	for _, tc := range []struct {
		path, session string
		status        int
	}{
		{"/api/v1/admin/branding", "", http.StatusUnauthorized},
		{"/api/v1/staff/audit-events", "", http.StatusUnauthorized},
		{"/api/v1/admin/branding", "staff-session", http.StatusNotFound},
		{"/api/unserved", "", http.StatusNotFound},
	} {
		r := httptest.NewRequest(http.MethodGet, tc.path, nil)
		if tc.session != "" {
			r.Header.Set("X-Session", tc.session)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != tc.status {
			t.Errorf("%s with session %t: got %d, want %d", tc.path, tc.session != "", w.Code, tc.status)
		}
	}
}

func TestCMPStateIncludedInPersistedPayload(t *testing.T) {
	s := &state{cmpRequests: map[string]cmpRequest{"key": {ID: "key"}}, namespaces: map[string]cmpNamespace{"ns": {ID: "ns"}}}
	p := s.persisted()
	if p.CMPRequests["key"].ID != "key" || p.Namespaces["ns"].ID != "ns" {
		t.Fatal("CMP state missing from persisted payload")
	}
	restored := &state{}
	restored.restore(p)
	restored.ensureState()
	if restored.cmpRequests["key"].ID != "key" || restored.namespaces["ns"].ID != "ns" {
		t.Fatal("CMP state missing after restore")
	}
}
