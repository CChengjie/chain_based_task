package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func sysPublicationTestMux(t *testing.T) (*state, *http.ServeMux) {
	t.Helper()
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@test"] = user{Email: "admin@test", Active: true, ActorType: "staff"}
	s.roles["admin@test"] = map[string]bool{"platform_administrator": true}
	s.users["agent@test"] = user{Email: "agent@test", Active: true, ActorType: "staff"}
	s.roles["agent@test"] = map[string]bool{"service_agent": true}
	for token, actor := range map[string]string{"admin": "admin@test", "agent": "agent@test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerFND05(s, mux)
	registerSYSPublications(s, mux)
	return s, mux
}
func sysPublicationCall(mux *http.ServeMux, method, path, body, token string, version int) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
	r.Header.Set("X-Session", token)
	if version > 0 {
		r.Header.Set("If-Match", fmt.Sprintf(`"%d"`, version))
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	return w
}
func TestSYSPublicationDraftPreviewPublishRollbackAndRestart(t *testing.T) {
	s, mux := sysPublicationTestMux(t)
	initial := sysPublicationCall(mux, "GET", "/api/v1/admin/content/HOME", "", "admin", 0)
	var p sysPublication
	json.Unmarshal(initial.Body.Bytes(), &p)
	if initial.Code != 200 || p.Published != nil || p.Version != 1 {
		t.Fatalf("initial %s", initial.Body)
	}
	unpublished := sysPublicationCall(mux, "GET", "/api/v1/public/content/HOME", "", "", 0)
	if unpublished.Code != 404 {
		t.Fatal("draft exposed as public")
	}
	patch := sysPublicationCall(mux, "PATCH", "/api/v1/admin/content/HOME", `{"EN":"First","ES":"Primero","VI":"Một"}`, "admin", 1)
	if patch.Code != 200 {
		t.Fatalf("patch %s", patch.Body)
	}
	preview := sysPublicationCall(mux, "POST", "/api/v1/admin/content/HOME/preview", "", "admin", 0)
	var view map[string]any
	json.Unmarshal(preview.Body.Bytes(), &view)
	if preview.Code != 200 || view["preview_version"] != float64(3) || view["state"].(map[string]any)["EN"] != "First" {
		t.Fatalf("preview %s", preview.Body)
	}
	before := sysPublicationCall(mux, "GET", "/api/v1/public/content/HOME", "", "", 0)
	if before.Code != 404 {
		t.Fatal("preview published draft")
	}
	publish := sysPublicationCall(mux, "POST", "/api/v1/admin/content/HOME/publish", "", "admin", 2)
	json.Unmarshal(publish.Body.Bytes(), &p)
	if publish.Code != 200 || p.Version != 3 || p.Published["EN"] != "First" {
		t.Fatalf("publish %s", publish.Body)
	}
	public := sysPublicationCall(mux, "GET", "/api/v1/public/content/HOME?language=ES", "", "", 0)
	json.Unmarshal(public.Body.Bytes(), &view)
	if public.Code != 200 || view["content"] != "Primero" || view["draft"] != nil {
		t.Fatalf("published content %s", public.Body)
	}
	stale := sysPublicationCall(mux, "PATCH", "/api/v1/admin/content/HOME", `{"EN":"Bad"}`, "admin", 1)
	if stale.Code != 409 {
		t.Fatal("stale update accepted")
	}
	missing := sysPublicationCall(mux, "PATCH", "/api/v1/admin/content/HOME", `{"EN":"Bad"}`, "admin", 0)
	if missing.Code != 428 {
		t.Fatal("unversioned update accepted")
	}
	sysPublicationCall(mux, "PATCH", "/api/v1/admin/content/HOME", `{"EN":"Second"}`, "admin", 3)
	sysPublicationCall(mux, "POST", "/api/v1/admin/content/HOME/publish", "", "admin", 4)
	rolled := sysPublicationCall(mux, "POST", "/api/v1/admin/content/HOME/rollback", "", "admin", 5)
	json.Unmarshal(rolled.Body.Bytes(), &p)
	if rolled.Code != 200 || p.Version != 6 || p.Published["EN"] != "First" {
		t.Fatalf("rollback %s", rolled.Body)
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	restored.mu.Lock()
	again, ok := sysGetPublicationLocked(restored, "CONTENT", "HOME")
	restored.mu.Unlock()
	if !ok || again.Version != 6 || again.Published["EN"] != "First" || again.Draft["EN"] != "Second" || len(again.History) != 3 {
		t.Fatalf("restart replaced publication %+v", again)
	}
}
func TestSYSPublicationAuthorityAndHelpIsPublishedState(t *testing.T) {
	_, mux := sysPublicationTestMux(t)
	for _, path := range []string{"/api/v1/admin/branding", "/api/v1/admin/content", "/api/v1/admin/help/staff_triage"} {
		unauth := sysPublicationCall(mux, "GET", path, "", "", 0)
		if unauth.Code != 401 {
			t.Fatalf("unauth %s %d", path, unauth.Code)
		}
		denied := sysPublicationCall(mux, "GET", path, "", "agent", 0)
		if denied.Code != 403 {
			t.Fatalf("nonadmin %s %d", path, denied.Code)
		}
	}
	original := sysPublicationCall(mux, "GET", "/api/v1/public/help/staff_triage", "", "", 0)
	sysPublicationCall(mux, "PATCH", "/api/v1/admin/help/staff_triage", `{"EN":"Changed help","ES":"","VI":""}`, "admin", 1)
	before := sysPublicationCall(mux, "GET", "/api/v1/public/help/staff_triage", "", "", 0)
	var a, b map[string]any
	json.Unmarshal(original.Body.Bytes(), &a)
	json.Unmarshal(before.Body.Bytes(), &b)
	if a["content"] != b["content"] {
		t.Fatal("help draft leaked")
	}
	sysPublicationCall(mux, "POST", "/api/v1/admin/help/staff_triage/publish", "", "admin", 2)
	after := sysPublicationCall(mux, "GET", "/api/v1/public/help/staff_triage?language=VI", "", "", 0)
	json.Unmarshal(after.Body.Bytes(), &b)
	if after.Code != 200 || b["content"] != "Changed help" || b["content_language"] != "EN" || b["version"] != float64(3) {
		t.Fatalf("help not driven by published state %s", after.Body)
	}
}
func TestSYSVocabulariesPreserveFoundationAndAddDeclaredRows(t *testing.T) {
	rows := vocabularies("EN")
	for _, key := range []string{"service_request_status", "actor_role", "application_role", "department_code", "district_code", "contact_category", "audit_actor_type", "integration_kind", "identity_provider"} {
		if rows[key] == nil {
			t.Errorf("missing vocabulary %s", key)
		}
	}
	raw, _ := json.Marshal(rows["actor_role"])
	if string(raw) != `[{"value":"service_agent"},{"value":"supervisor"},{"value":"department_manager"},{"value":"platform_administrator"},{"value":"workflow_designer"}]` {
		t.Fatalf("incorrect SYS roles %s", raw)
	}
}

func TestSYSPublicationBrandValidationAndOrderedHistory(t *testing.T) {
	_, mux := sysPublicationTestMux(t)
	initial := sysPublicationCall(mux, "GET", "/api/v1/admin/branding", "", "admin", 0)
	var p sysPublication
	if err := json.Unmarshal(initial.Body.Bytes(), &p); err != nil || initial.Code != 200 || p.Key != nil || p.Published != nil {
		t.Fatalf("initial brand %s", initial.Body)
	}
	for _, body := range []string{`{"primary_colour":"red"}`, `{"font_family":"Unknown"}`, `{"organisation_name":null}`, `{"unknown":"value"}`} {
		bad := sysPublicationCall(mux, "PATCH", "/api/v1/admin/branding", body, "admin", 1)
		if bad.Code != 422 {
			t.Fatalf("invalid branding accepted %s: %d %s", body, bad.Code, bad.Body)
		}
	}
	for version, name := range []string{"First City", "Second City"} {
		patch := sysPublicationCall(mux, "PATCH", "/api/v1/admin/branding", fmt.Sprintf(`{"organisation_name":%q,"primary_colour":"#123abc","font_family":"Inter"}`, name), "admin", version*2+1)
		if patch.Code != 200 {
			t.Fatalf("valid brand %s", patch.Body)
		}
		published := sysPublicationCall(mux, "POST", "/api/v1/admin/branding/publish", "", "admin", version*2+2)
		if published.Code != 200 {
			t.Fatalf("publish brand %s", published.Body)
		}
	}
	history := sysPublicationCall(mux, "GET", "/api/v1/admin/branding/versions", "", "admin", 0)
	var result struct {
		Items []sysPublicationVersion `json:"items"`
	}
	if err := json.Unmarshal(history.Body.Bytes(), &result); err != nil || len(result.Items) != 2 || result.Items[0].Version != 5 || result.Items[1].Version != 3 {
		t.Fatalf("history ordering %s", history.Body)
	}
	for _, row := range result.Items {
		if row.PublishedBy != "admin@test" || row.PublishedAt == "" || row.State["organisation_name"] == nil {
			t.Fatalf("history missing actual publication metadata %+v", row)
		}
	}
	public := sysPublicationCall(mux, "GET", "/api/v1/public/branding", "", "", 0)
	var response map[string]any
	json.Unmarshal(public.Body.Bytes(), &response)
	if public.Code != 200 || response["draft"] != nil {
		t.Fatalf("public branding %s", public.Body)
	}
}
