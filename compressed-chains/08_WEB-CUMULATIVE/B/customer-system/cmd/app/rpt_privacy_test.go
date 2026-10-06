package main

import (
	"encoding/json"
	"github.com/golang-jwt/jwt/v5"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestRPTPrivacyConfirmationTombstoneCredentials(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["admin"] = user{ID: "a", Active: true}
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	s.users["private@example.test"] = user{ID: "private-id", Active: true, Email: "private@example.test", PasswordHash: "private-hash", DisplayName: "Private person"}
	s.sessions["admin-session"] = "admin"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.sessions["old-session"] = "private@example.test"
	s.sessionTimes["old-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.audit = append(s.audit, auditEvent{Actor: "private@example.test", Object: "private-id", Action: "create", Time: time.Now().UTC().Format(time.RFC3339)})
	s.values["sys.federated_identity.verified-provider-subject"] = "private@example.test"
	s.resetTokens["old-reset"] = resetToken{Email: "private@example.test"}
	s.saveLocked()
	m := http.NewServeMux()
	registerRPTPrivacy(s, m)
	call := func(method, op, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/api/v1/staff/privacy/accounts/private-id/"+op, strings.NewReader(body))
		r.Header.Set("X-Session", "admin-session")
		w := httptest.NewRecorder()
		m.ServeHTTP(w, r)
		return w
	}
	before, _ := json.Marshal(s.users["private@example.test"])
	w := call("POST", "delete", `{"confirmed":false}`)
	after, _ := json.Marshal(s.users["private@example.test"])
	if w.Code != 422 || string(before) != string(after) {
		t.Fatal("unconfirmed mutation")
	}
	w = call("POST", "delete", `{"confirmed":true}`)
	if w.Code != 200 {
		t.Fatalf("delete %d %s", w.Code, w.Body.String())
	}
	u := s.users["private@example.test"]
	if u.Active || u.Email != "" || u.PasswordHash != "" || s.sessions["old-session"] != "" || len(s.resetTokens) != 0 {
		t.Fatal("usable credential retained")
	}
	if s.values["sys.federated_identity.verified-provider-subject"] != "private@example.test" {
		t.Fatal("binding deleted permits provider recreation")
	}
	w = call("GET", "profile", "")
	if strings.Contains(w.Body.String(), "private@example.test") || strings.Contains(w.Body.String(), "Private person") {
		t.Fatal("profile identifying")
	}
	w = call("GET", "references", "")
	if w.Code != 200 || !strings.Contains(w.Body.String(), "AE-000000000001") {
		t.Fatal("audit reference lost")
	}
	if len(s.audit) != 1 {
		t.Fatal("immutable audit changed")
	}
}
func TestRPTContactRequiresRealFederationVerification(t *testing.T) {
	s := &state{users: map[string]user{"local": {Active: true, Email: "local@example.test"}, "verified": {Active: true, Email: "verified@example.test"}}, values: map[string]string{"sys.federated_identity.real-subject": "verified"}}
	if rptVerifiedEmail(s, "local") || !rptVerifiedEmail(s, "verified") {
		t.Fatal("unverified email trusted")
	}
	u := s.users["verified"]
	u.Active = false
	s.users["verified"] = u
	if rptVerifiedEmail(s, "verified") {
		t.Fatal("deleted email trusted")
	}
}

func TestRPTDeletedIdentityCannotBeOverwrittenByNewSignedSubject(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	status, _, _ := h.login(t, h.browser())
	if status != 200 {
		t.Fatal("initial signed subject login", status)
	}
	binding := "sys.federated_identity." + dataEventIdentityKey("oidc", "immutable-provider-account")
	actor := h.s.values[binding]
	accountID := h.s.users[actor].ID
	h.s.users["privacy-admin"] = user{ID: "privacy-admin-id", Active: true}
	h.s.roles["privacy-admin"] = map[string]bool{"platform_administrator": true, "system.users.write": true}
	h.s.sessions["privacy-admin-session"] = "privacy-admin"
	h.s.sessionTimes["privacy-admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	h.s.saveLocked()
	mux := http.NewServeMux()
	registerRPTPrivacy(h.s, mux)
	registerSYS01(h.s, mux)
	privacy := httptest.NewServer(mux)
	defer privacy.Close()
	req, _ := http.NewRequest("POST", privacy.URL+"/api/v1/staff/privacy/accounts/"+accountID+"/delete", strings.NewReader(`{"confirmed":true}`))
	req.Header.Set("X-Session", "privacy-admin-session")
	response, err := http.DefaultClient.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	response.Body.Close()
	if response.StatusCode != 200 {
		t.Fatal("public deletion", response.StatusCode)
	}
	before, _ := json.Marshal(h.s.users[actor])
	h.mutate = func(claims jwt.MapClaims) { claims["sub"] = "different-verified-provider-subject" }
	status, _, _ = h.login(t, h.browser())
	if status != 401 {
		t.Fatal("new signed subject overwrote deleted identity", status)
	}
	after, _ := json.Marshal(h.s.users[actor])
	if string(before) != string(after) || h.s.users[actor].Active || h.s.values[binding] != actor || h.s.values["sys.federated_identity."+dataEventIdentityKey("oidc", "different-verified-provider-subject")] != "" {
		t.Fatal("new subject mutated tombstone/bindings")
	}
	recreate, _ := http.NewRequest("POST", privacy.URL+"/api/v1/system/users", strings.NewReader(`{"email":"agent@city.example","password":"new-credential","department":"SANITATION","active":true}`))
	recreate.Header.Set("X-Session", "privacy-admin-session")
	recreated, err := http.DefaultClient.Do(recreate)
	if err != nil {
		t.Fatal(err)
	}
	recreated.Body.Close()
	if recreated.StatusCode != 409 || h.s.users[actor].Active {
		t.Fatal("admin reused reserved deleted key", recreated.StatusCode)
	}
	h.mutate = nil
	status, _, _ = h.login(t, h.browser())
	if status != 401 {
		t.Fatal("old signed subject revived", status)
	}
}
