package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

// This is an AUT reference backport: new FED identity operations remain absent.
func TestAUTBackportDoesNotIntroduceFEDLoginProfileOrLogout(t *testing.T) {
	t.Setenv("SEED_STAFF_PASSWORD", "")
	s := &state{}
	s.ensureState()
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPIWithState(s, mux)
	for _, path := range []string{"/api/v1/auth/federation/login", "/api/v1/auth/profile", "/api/v1/auth/federation/logout"} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("POST", path, nil))
		if w.Code != 404 {
			t.Errorf("FED operation introduced into05: %s status%d", path, w.Code)
		}
	}
}
