package main

import (
	"encoding/json"
	"net/http"
	"testing"
)

func TestWEBLogoAlternativeTextFollowsPublication(t *testing.T) {
	s, mux := sysPublicationTestMux(t)
	for _, bad := range []string{`{"logo_alt":""}`, `{"logo_alt":false}`} {
		if r := sysPublicationCall(mux, "PATCH", "/api/v1/admin/branding", bad, "admin", 1); r.Code != 422 {
			t.Fatalf("invalid alternative text accepted: %d", r.Code)
		}
	}
	for i, alt := range []string{"City river emblem", "New accessible emblem"} {
		body, _ := json.Marshal(map[string]string{"logo": "/assets/logo.svg", "logo_alt": alt})
		if r := sysPublicationCall(mux, "PATCH", "/api/v1/admin/branding", string(body), "admin", 1+2*i); r.Code != 200 {
			t.Fatalf("draft: %d %s", r.Code, r.Body)
		}
		if i == 0 && sysPublicationCall(mux, "GET", "/api/v1/public/branding", "", "", 0).Code != 404 {
			t.Fatal("unpublished draft exposed")
		}
		if r := sysPublicationCall(mux, "POST", "/api/v1/admin/branding/publish", "", "admin", 2+2*i); r.Code != 200 {
			t.Fatalf("publish: %d %s", r.Code, r.Body)
		}
	}
	if r := sysPublicationCall(mux, "POST", "/api/v1/admin/branding/rollback", "", "admin", 5); r.Code != 200 {
		t.Fatalf("rollback: %d %s", r.Code, r.Body)
	}
	r := sysPublicationCall(mux, "GET", "/api/v1/public/branding", "", "", 0)
	var published map[string]any
	if json.Unmarshal(r.Body.Bytes(), &published) != nil || published["logo_alt"] != "City river emblem" {
		t.Fatalf("rollback lost matching alternative text: %s", r.Body)
	}
	loaded := &state{dataPath: s.dataPath}
	loaded.load()
	loaded.mu.Lock()
	p, ok := sysGetPublicationLocked(loaded, "BRANDING", "")
	loaded.mu.Unlock()
	if !ok || p.Published["logo_alt"] != "City river emblem" || p.Draft["logo_alt"] != "New accessible emblem" {
		t.Fatal("restart lost independent published/draft alternative text")
	}
	if r := sysPublicationCall(mux, http.MethodPatch, "/api/v1/admin/branding", `{"logo_alt":"Forbidden"}`, "agent", 6); r.Code != 403 {
		t.Fatal("non-administrator changed alternative text")
	}
}
