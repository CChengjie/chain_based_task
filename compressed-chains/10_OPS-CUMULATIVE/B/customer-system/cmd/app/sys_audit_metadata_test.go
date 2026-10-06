package main

import (
	"encoding/csv"
	"encoding/json"
	"io"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestSYSPublicationAuditActualBeforeAfterCorrelationAndOpaqueActor(t *testing.T) {
	s, mux := sysPublicationTestMux(t)
	a := s.users["admin@test"]
	a.ID = "opaque-admin-id"
	s.users["admin@test"] = a
	registerDATAAuditList(s, mux)
	registerSYSExportsAPI(s, mux)
	handler := requestID(mux)
	call := func(method, path, body, version, requestid string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("X-Session", "admin")
		if version != "" {
			r.Header.Set("If-Match", version)
		}
		if requestid != "" {
			r.Header.Set("X-Request-Id", requestid)
		}
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	initial := call("GET", "/api/v1/admin/branding", "", "", "")
	var before map[string]any
	_ = json.Unmarshal(initial.Body.Bytes(), &before)
	patch := call("PATCH", "/api/v1/admin/branding", `{"public_header":"Published audit evidence"}`, `"1"`, "patch-causal-id")
	if patch.Code != 200 {
		t.Fatal(patch.Code, patch.Body.String())
	}
	published := call("POST", "/api/v1/admin/branding/publish", "", `"2"`, "")
	if published.Code != 200 {
		t.Fatal(published.Code, published.Body.String())
	}
	var after map[string]any
	_ = json.Unmarshal(published.Body.Bytes(), &after)
	read := call("GET", "/api/v1/staff/audit-events", "", "", "")
	if read.Code != 200 {
		t.Fatal(read.Code, read.Body.String())
	}
	var list map[string]any
	_ = json.Unmarshal(read.Body.Bytes(), &list)
	var found map[string]any
	for _, raw := range list["items"].([]any) {
		item := raw.(map[string]any)
		if item["event_type"] == "publication.publish" {
			found = item
		}
	}
	if found == nil || found["entity_type"] != "branding" || found["actor_id"] != "opaque-admin-id" || found["correlation_id"] != published.Header().Get("X-Request-Id") {
		t.Fatal("audit identity/causality", found)
	}
	prior := found["before_values"].(map[string]any)
	next := found["after_values"].(map[string]any)
	if prior["published"] != before["published"] || next["published"].(map[string]any)["public_header"] != after["published"].(map[string]any)["public_header"] {
		t.Fatal("actual publication snapshots lost", found)
	}
	// The CSV route must retain the same event ID and same JSON snapshots.
	export := call("POST", "/api/v1/staff/audit-events/export", "{}", "", "")
	if export.Code != 200 {
		t.Fatal(export.Code, export.Body.String())
	}
	reader := csv.NewReader(strings.NewReader(export.Body.String()))
	columns, err := reader.Read()
	if err != nil {
		t.Fatal(err)
	}
	matched := false
	for {
		row, err := reader.Read()
		if err == io.EOF {
			break
		}
		if err != nil {
			t.Fatal(err)
		}
		values := map[string]string{}
		for i, k := range columns {
			values[k] = row[i]
		}
		if values["event_id"] == found["event_id"] {
			matched = true
			var stored map[string]any
			_ = json.Unmarshal([]byte(values["after_values"]), &stored)
			if stored["published"].(map[string]any)["public_header"] != "Published audit evidence" {
				t.Fatal(values)
			}
		}
	}
	if !matched {
		t.Fatal("publication audit missing from CSV")
	}
}
func TestSYSRequestAuditSnapshotExcludesNestedSecretsAndBodies(t *testing.T) {
	raw := sysAuditSnapshot(map[string]any{"safe": "retained", "password": "unsafe-password", "PasswordHash": "unsafe-hash", "nested": map[string]any{"client_secret": "unsafe-secret", "credential": "unsafe-credential", "credential_hash": "unsafe-credentialhash", "link_token": "unsafe-link", "session": "unsafe-session", "text_body": "unsafe-mail", "html_body": "unsafe-html", "content_base64": "unsafe-attachment", "credential_configured": true}})
	if strings.Contains(raw, "unsafe-") || !strings.Contains(raw, "retained") || !strings.Contains(raw, "credential_configured") {
		t.Fatal(raw)
	}
}
func TestSYSPublicationFailedCommitRollsBackSnapshotAndAudit(t *testing.T) {
	s, mux := sysPublicationTestMux(t)
	sysPublicationCall(mux, "GET", "/api/v1/admin/branding", "", "admin", 0)
	before := sysAuditSnapshot(func() sysPublication { p, _ := sysGetPublicationLocked(s, "BRANDING", ""); return p }())
	auditCount := len(s.audit)
	events := len(s.domainEvents)
	blocked := filepath.Join(t.TempDir(), "file")
	if err := os.WriteFile(blocked, []byte("blocked"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = blocked
	r := httptest.NewRequest("PATCH", "/api/v1/admin/branding", strings.NewReader(`{"public_header":"should rollback"}`))
	r.Header.Set("X-Session", "admin")
	r.Header.Set("If-Match", `"1"`)
	w := httptest.NewRecorder()
	requestID(mux).ServeHTTP(w, r)
	p, _ := sysGetPublicationLocked(s, "BRANDING", "")
	if w.Code != 503 || sysAuditSnapshot(p) != before || len(s.audit) != auditCount || len(s.domainEvents) != events {
		t.Fatal("failed commit left audit/state", w.Code, len(s.audit), len(s.domainEvents))
	}
}
