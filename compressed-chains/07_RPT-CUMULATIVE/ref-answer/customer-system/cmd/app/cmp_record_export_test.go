package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestFEDCMPExportSnapshotUsesCurrentRequesterScope(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	for token, actor := range map[string]string{"admin": "admin@test", "viewer": "viewer@test", "public": "public@test"} {
		s.users[actor] = user{Email: actor, Active: true, ActorType: "staff"}
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	s.users["public@test"] = user{Email: "public@test", Active: true, ActorType: "constituent"}
	s.roles["admin@test"] = map[string]bool{"platform_administrator": true}
	s.roles["viewer@test"] = map[string]bool{"service_agent": true}
	s.namespaces["n"] = cmpNamespace{ID: "n", Slug: "n", Enabled: true}
	m := cmpModule{ID: "m", NamespaceID: "n", Handle: "m", Version: 1, Fields: []map[string]any{{"handle": "marker", "type": "TEXT", "active": true}, {"handle": "inactive", "type": "TEXT", "active": false}}, Permissions: cmpDefaultPermissions()}
	m.Permissions["service_agent"] = map[string]any{"create": true, "read": true, "update": false, "delete": false, "condition": map[string]any{"kind": "creator"}}
	s.modules["m"] = m
	s.records["m"] = map[string]cmpRecord{"a": {ID: "a", NamespaceID: "n", ModuleID: "m", Version: 1, CreatedBy: "viewer@test", Values: map[string]any{"marker": "visible", "inactive": "do-not-export-inactive", "password": "do-not-export-password", "files": []any{map[string]any{"attachment_id": "meta-only", "content_base64": "do-not-export-bytes"}}}}, "b": {ID: "b", NamespaceID: "n", ModuleID: "m", Version: 1, CreatedBy: "admin@test", Values: map[string]any{"marker": "protected-canary"}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	handler := requestID(mux)
	call := func(method, path, token, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", token)
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	path := "/api/compose/namespaces/n/modules/m/records/export"
	first := call("GET", path, "viewer", "")
	if first.Code != 200 || !strings.HasPrefix(first.Header().Get("Content-Disposition"), "attachment;") || first.Header().Get("Cache-Control") != "no-store" {
		t.Fatal(first.Code, first.Header(), first.Body)
	}
	var body struct {
		GeneratedAt string      `json:"generated_at"`
		Items       []cmpRecord `json:"items"`
		Format      string      `json:"format"`
	}
	if err := json.Unmarshal(first.Body.Bytes(), &body); err != nil {
		t.Fatal(err)
	}
	if _, err := time.Parse(time.RFC3339Nano, body.GeneratedAt); err != nil {
		t.Fatal(err)
	}
	if body.Format != "city311-compose-record-export/1" || len(body.Items) != 1 || body.Items[0].ID != "a" || strings.Contains(first.Body.String(), "protected-canary") || strings.Contains(first.Body.String(), "do-not-export-inactive") || strings.Contains(first.Body.String(), "do-not-export-password") || strings.Contains(first.Body.String(), "do-not-export-bytes") {
		t.Fatal(first.Body)
	}
	event := s.audit[len(s.audit)-1]
	if event.Action != "export.completed" || event.Actor != "viewer@test" || event.Object != "m" || event.Metadata["entity_type"] != "export" || event.Metadata["correlation_id"] != first.Header().Get("X-Request-Id") {
		t.Fatal(event)
	}
	if strings.Contains(event.Metadata["after_values"], "visible") || strings.Contains(event.Metadata["after_values"], "protected-canary") {
		t.Fatal("export audit copied record body", event)
	}
	initial := first.Body.String()
	revoke := `{"rules":{"service_agent":{"create":true,"read":false,"update":false,"delete":false}}}`
	if w := call("PATCH", "/api/compose/namespaces/n/modules/m/permissions", "admin", revoke); w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	count := len(s.audit)
	denied := call("GET", path, "viewer", "")
	if denied.Code != 403 || strings.Contains(denied.Body.String(), "visible") || strings.Contains(denied.Body.String(), "protected-canary") || len(s.audit) != count {
		t.Fatal(denied.Code, denied.Body)
	}
	if first.Body.String() != initial {
		t.Fatal("prior download snapshot changed after revocation")
	}
	grant := `{"rules":{"service_agent":{"create":true,"read":true,"update":false,"delete":false}}}`
	if w := call("PATCH", "/api/compose/namespaces/n/modules/m/permissions", "admin", grant); w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	current := call("GET", path, "viewer", "")
	json.Unmarshal(current.Body.Bytes(), &body)
	if current.Code != 200 || len(body.Items) != 2 || body.Items[0].ID != "a" || body.Items[1].ID != "b" {
		t.Fatal(current.Code, current.Body)
	}
	for _, tc := range []struct {
		token string
		want  int
	}{{"", 401}, {"public", 403}} {
		if w := call("GET", path, tc.token, ""); w.Code != tc.want || strings.Contains(w.Body.String(), "protected-canary") {
			t.Fatal(w.Code, w.Body)
		}
	}
}
