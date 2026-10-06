package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

// DATA administrator authority must follow the assigned application role,
// including its revocation, rather than the staff identity classification.
func TestDATAApplicationRoleGrantAndRevocation(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	actor := "staff-role@example.test"
	s.users[actor] = user{Email: actor, ActorType: "staff", Active: true}
	s.sessions["role-session"] = actor
	s.sessionTimes["role-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerDATAModels(s, mux)
	call := func(token string) int {
		r := httptest.NewRequest(http.MethodGet, "/api/gateway/models", nil)
		r.Header.Set("X-Session", token)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w.Code
	}
	if got := call(""); got != 401 {
		t.Fatalf("anonymous: %d", got)
	}
	if got := call("role-session"); got != 403 {
		t.Fatalf("unprivileged staff: %d", got)
	}
	s.roles[actor] = map[string]bool{"platform_administrator": true}
	if got := call("role-session"); got != 200 {
		t.Fatalf("granted admin: %d", got)
	}
	delete(s.roles[actor], "platform_administrator")
	if got := call("role-session"); got != 403 {
		t.Fatalf("revoked admin: %d", got)
	}
}
