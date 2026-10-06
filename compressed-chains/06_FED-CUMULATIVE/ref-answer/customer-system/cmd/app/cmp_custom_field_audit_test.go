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

func TestCMPCanonicalCustomFieldAuditCausalitySafeSnapshots(t *testing.T) {
	t.Setenv("SESSION_SECRET", "Custom-Field-Audit-Regression-2026")
	s := sysTestState(t)
	s.ensureState()
	actor := "administrator@test"
	s.users[actor] = user{ID: "opaque-staff", Email: actor, Active: true, ActorType: "staff"}
	s.roles[actor] = map[string]bool{"platform_administrator": true}
	s.sessions["admin-session"] = actor
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.namespaces["n"] = cmpNamespace{ID: "n", Enabled: true}
	s.modules["m"] = cmpModule{ID: "m", NamespaceID: "n", Handle: "m", Version: 1, Fields: []map[string]any{}, Permissions: cmpDefaultPermissions()}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	handler := requestID(dataRequestSecurity(s, mux))
	call := func(method, path, body, match, cause string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
		r.Header.Set("X-Session", "admin-session")
		r.Header.Set("X-CSRF-Token", sessionCSRF("admin-session"))
		r.Header.Set("If-Match", match)
		r.Header.Set("X-Request-Id", cause)
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/admin/custom-fields"
	w := call("POST", path, `{"field_key":"extra","module_id":"m","type":"TEXT","labels":{"EN":"Original","ES":"Original","VI":"Original"}}`, "", "create-field-cause")
	if w.Code != 201 {
		t.Fatal(w.Code, w.Body)
	}
	event := s.audit[len(s.audit)-1]
	if event.Actor != actor || event.Object != "extra" || event.Action != "custom_field.created" || event.Metadata["entity_type"] != "custom_field" || event.Metadata["source_channel"] != "api" || event.Metadata["correlation_id"] != w.Header().Get("X-Request-Id") || event.Metadata["before_values"] != "{}" {
		t.Fatal(event)
	}
	var after map[string]any
	json.Unmarshal([]byte(event.Metadata["after_values"]), &after)
	if after["field_key"] != "extra" || after["version"] != float64(1) {
		t.Fatal(after)
	}
	// Previously persisted reserved credential/body fields must never enter audit snapshots.
	s.cmpFields["extra"]["password"] = "stored-password-canary"
	s.cmpFields["extra"]["client_secret"] = "stored-secret-canary"
	s.cmpFields["extra"]["mail_body"] = "stored-mail-canary"
	s.cmpFields["extra"]["attachment_body"] = "stored-attachment-canary"
	w = call("PATCH", path+"/extra", `{"labels":{"EN":"Changed","ES":"Changed","VI":"Changed"}}`, `"1"`, "update-field-cause")
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	event = s.audit[len(s.audit)-1]
	if event.Actor != actor || event.Action != "custom_field.updated" || event.Metadata["source_channel"] != "api" || event.Metadata["correlation_id"] != "update-field-cause" {
		t.Fatal(event)
	}
	var before map[string]any
	json.Unmarshal([]byte(event.Metadata["before_values"]), &before)
	json.Unmarshal([]byte(event.Metadata["after_values"]), &after)
	if before["version"] != float64(1) || after["version"] != float64(2) || before["labels"].(map[string]any)["EN"] != "Original" || after["labels"].(map[string]any)["EN"] != "Changed" {
		t.Fatal(before, after)
	}
	for _, canary := range []string{"stored-password-canary", "stored-secret-canary", "stored-mail-canary", "stored-attachment-canary"} {
		if strings.Contains(event.Metadata["before_values"]+event.Metadata["after_values"], canary) {
			t.Fatal("audit disclosed reserved stored value", canary)
		}
	}
	count := len(s.audit)
	for _, tc := range []struct {
		method, body, match string
		want                int
	}{{"PATCH", `{"active":false}`, `"1"`, 409}, {"PATCH", `{"type":"DATE"}`, `"2"`, 422}, {"DELETE", "", `"2"`, 405}} {
		w = call(tc.method, path+"/extra", tc.body, tc.match, "reject-field-cause")
		if w.Code != tc.want || len(s.audit) != count || cmpDefinitionVersion(s.cmpFields["extra"]["version"]) != 2 {
			t.Fatal(w.Code, w.Body, len(s.audit), count)
		}
	}
}
