package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestRPTAuditScopedImmutableAndDeletedTombstone(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["manager"] = user{ID: "manager-id", Active: true, Department: "own"}
	s.roles["manager"] = map[string]bool{"department_manager": true}
	s.sessions["audit-test"] = "manager"
	s.sessionTimes["audit-test"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.audit = []auditEvent{{Actor: "former@example.test", Object: "former@example.test", Action: "create", Time: time.Now().UTC().Format(time.RFC3339), Metadata: map[string]string{"department_code": "own", "source_channel": "api"}}, {Actor: "foreign", Object: "protected-canary", Action: "create", Time: time.Now().UTC().Format(time.RFC3339), Metadata: map[string]string{"department_code": "foreign"}}}
	raw, _ := json.Marshal(rptDeletion{TombstoneID: "opaque-tombstone", Status: "completed"})
	s.values["rpt.deleted.former@example.test"] = string(raw)
	s.saveLocked()
	m := http.NewServeMux()
	registerRPTAuditRead(s, m)
	call := func(method, id string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/api/v1/staff/audit-events/"+id, nil)
		r.Header.Set("X-Session", "audit-test")
		w := httptest.NewRecorder()
		m.ServeHTTP(w, r)
		return w
	}
	w := call("GET", "AE-000000000001")
	if w.Code != 200 || strings.Contains(w.Body.String(), "former@example.test") || !strings.Contains(w.Body.String(), "opaque-tombstone") {
		t.Fatalf("tombstone projection %d %s", w.Code, w.Body.String())
	}
	before := s.audit[0]
	for _, method := range []string{"PATCH", "DELETE"} {
		w = call(method, "AE-000000000001")
		if w.Code != 405 {
			t.Fatal("immutable method accepted")
		}
	}
	if s.audit[0].Object != before.Object || len(s.audit) != 2 {
		t.Fatal("underlying immutable event altered")
	}
	w = call("GET", "AE-000000000002")
	if w.Code != 403 || strings.Contains(w.Body.String(), "protected-canary") {
		t.Fatal("foreign event disclosed")
	}
}
