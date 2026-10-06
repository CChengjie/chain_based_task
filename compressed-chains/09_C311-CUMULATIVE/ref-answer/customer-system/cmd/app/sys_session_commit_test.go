package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestCanonicalSessionRejectsFailedDurableCommit(t *testing.T) {
	s := sysTestState(t)
	hash, err := hashPassword("Aa1!validPassword")
	if err != nil {
		t.Fatal(err)
	}
	s.users["resident@example.test"] = user{Email: "resident@example.test", LoginIdentifier: "resident", PasswordHash: hash, Active: true}
	s.saveLocked()
	// Preserve a genuine baseline, then force storage failure without a mock.
	blocked := filepath.Join(t.TempDir(), "file")
	if err = os.WriteFile(blocked, []byte("not a directory"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = blocked
	mux := http.NewServeMux()
	registerSYSSession(s, mux)
	r := httptest.NewRequest("POST", "/api/v1/session", strings.NewReader(`{"login_identifier":"resident","password":"Aa1!validPassword"}`))
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != http.StatusServiceUnavailable || len(w.Result().Cookies()) != 0 || len(s.sessions) != 0 {
		t.Fatalf("failed persistence issued session: status=%d cookies=%d sessions=%d", w.Code, len(w.Result().Cookies()), len(s.sessions))
	}
}

func TestCanonicalPublicSessionHasNoActorIdentity(t *testing.T) {
	s := sysTestState(t)
	p := s.sessionProjection("")
	if p["actor_id"] != nil {
		t.Fatal("public visitor exposed actor identity", p)
	}
}
func TestProfileRejectsReadOnlyIdentifierWithoutMutation(t *testing.T) {
	s := sysTestState(t)
	s.users["resident"] = user{Active: true, LoginIdentifier: "unchanged", DisplayName: "Original"}
	s.sessions["session"] = "resident"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYSProfile(s, mux)
	r := httptest.NewRequest("PATCH", "/api/v1/account/profile", strings.NewReader(`{"display_name":"Modified","login_identifier":"new-id"}`))
	r.Header.Set("X-Session", "session")
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if w.Code != 422 || !strings.Contains(w.Body.String(), `"code":"READ_ONLY"`) || s.users["resident"].LoginIdentifier != "unchanged" || s.users["resident"].DisplayName != "Original" {
		t.Fatal(w.Code, w.Body.String(), s.users["resident"])
	}
}
