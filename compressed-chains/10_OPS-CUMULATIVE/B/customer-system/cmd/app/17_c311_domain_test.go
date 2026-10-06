package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"reflect"
	"strings"
	"testing"
	"time"
)

func c311Harness(t *testing.T) (*state, *http.ServeMux) {
	t.Helper()
	s := sysTestState(t)
	s.ensureState()
	for _, a := range []string{"owner", "other", "admin"} {
		s.users[a] = user{Email: a + "@example.test", Active: true, ActorType: "constituent"}
		s.sessions[a] = a
		s.sessionTimes[a] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	u := s.users["admin"]
	u.ActorType = "staff"
	s.users["admin"] = u
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	m := http.NewServeMux()
	registerC311Domain(s, m)
	return s, m
}
func c311Call(m *http.ServeMux, method, path, body, actor, key string, version int) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, bytes.NewBufferString(body))
	r.Header.Set("X-Session", actor)
	r.Header.Set("Idempotency-Key", key)
	if version > 0 {
		r.Header.Set("If-Match", fmt.Sprintf(`"%d"`, version))
	}
	w := httptest.NewRecorder()
	m.ServeHTTP(w, r)
	return w
}
func c311Decode(t *testing.T, w *httptest.ResponseRecorder) map[string]any {
	t.Helper()
	var b map[string]any
	if json.Unmarshal(w.Body.Bytes(), &b) != nil {
		t.Fatalf("decode %d %s", w.Code, w.Body)
	}
	return b
}

const c311Valid = `{"service_type":"GENERAL_INQUIRY","summary":"General question","description":"Please explain collection times.","requester":{"name":"Resident","email":"resident@example.test"}}`

func TestC311CanonicalCreateReplayPrivacyAndRestart(t *testing.T) {
	s, m := c311Harness(t)
	w := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "k", 0)
	if w.Code != 201 {
		t.Fatalf("create %d %s", w.Code, w.Body)
	}
	p := c311Decode(t, w)
	id := p["request_id"].(string)
	rec, ok := c311RequestLocked(s, id)
	if !ok || rec.Values["request_number"] != p["request_number"] || s.modules[rec.ModuleID].Handle != "service_requests" {
		t.Fatal("not actual Compose record")
	}
	replay := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "k", 0)
	if replay.Code != 200 || !reflect.DeepEqual(p, c311Decode(t, replay)) {
		t.Fatalf("replay changed %s", replay.Body)
	}
	conflict := c311Call(m, "POST", "/api/v1/portal/service-requests", strings.Replace(c311Valid, "General question", "Changed question", 1), "owner", "k", 0)
	if conflict.Code != 409 {
		t.Fatal("conflict accepted")
	}
	query := fmt.Sprintf(`{"request_number":%q,"email":"resident@example.test"}`, p["request_number"])
	lookup := c311Call(m, "POST", "/api/v1/public/service-request-status", query, "", "", 0)
	if lookup.Code != 200 || strings.Contains(lookup.Body.String(), "requester_email") || strings.Contains(lookup.Body.String(), "Resident") {
		t.Fatal("public projection leak", lookup.Body)
	}
	a := c311Call(m, "POST", "/api/v1/public/service-request-status", strings.Replace(query, "resident@example.test", "other@example.test", 1), "", "", 0)
	b := c311Call(m, "POST", "/api/v1/public/service-request-status", `{"request_number":"unknown","email":"other@example.test"}`, "", "", 0)
	if a.Code != 404 || b.Code != 404 || a.Body.String() != b.Body.String() {
		t.Fatal("lookup enumeration")
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	saved, ok := c311RequestLocked(restored, id)
	if !ok || !reflect.DeepEqual(saved, rec) {
		t.Fatal("restart mismatch")
	}
}
func TestC311DraftOwnerVersionValidationAndLifecycle(t *testing.T) {
	s, m := c311Harness(t)
	w := c311Call(m, "POST", "/api/v1/portal/service-request-drafts", `{"summary":"Draft"}`, "owner", "draft", 0)
	if w.Code != 201 {
		t.Fatal(w.Code, w.Body)
	}
	p := c311Decode(t, w)
	id := p["request_id"].(string)
	path := "/api/v1/portal/service-request-drafts/" + id
	before, _ := c311RequestLocked(s, id)
	if before.Values["request_number"] != nil {
		t.Fatal("draft allocated number")
	}
	if c311Call(m, "GET", path, "", "other", "", 0).Code != 404 {
		t.Fatal("foreign draft exposed")
	}
	invalid := c311Call(m, "POST", path+"/submit", "", "owner", "", 1)
	after, _ := c311RequestLocked(s, id)
	if invalid.Code != 422 || !reflect.DeepEqual(before, after) {
		t.Fatal("invalid submit mutated")
	}
	if c311Call(m, "PATCH", path, c311Valid, "owner", "", 1).Code != 200 {
		t.Fatal("patch")
	}
	if c311Call(m, "PATCH", path, c311Valid, "owner", "", 1).Code != 409 {
		t.Fatal("stale version accepted")
	}
	submit := c311Call(m, "POST", path+"/submit", "", "owner", "", 2)
	if submit.Code != 200 {
		t.Fatal(submit.Code, submit.Body)
	}
	rec, _ := c311RequestLocked(s, id)
	base := "/api/v1/staff/service-requests/" + id
	invalid = c311Call(m, "POST", base+"/transitions", `{"status":"RESOLVED"}`, "admin", "", 3)
	same, _ := c311RequestLocked(s, id)
	if invalid.Code != 409 || !reflect.DeepEqual(rec, same) {
		t.Fatal("invalid lifecycle mutated")
	}
	valid := c311Call(m, "POST", base+"/transitions", `{"status":"TRIAGED"}`, "admin", "", 3)
	if valid.Code != 200 {
		t.Fatal(valid.Code, valid.Body)
	}
	if c311Call(m, "GET", base, "", "owner", "", 0).Code != 403 {
		t.Fatal("constituent staff access")
	}
}
func TestC311FailedCreateRestoresNumberReceiptMailAndModule(t *testing.T) {
	s, m := c311Harness(t)
	stableValues := func() map[string]string {
		out := map[string]string{}
		for k, v := range s.values {
			if k != "aut.clock.server_high_water" {
				out[k] = v
			}
		}
		return out
	}
	before, _ := json.Marshal(map[string]any{"records": s.records, "modules": s.modules, "namespaces": s.namespaces, "audit": s.audit, "values": stableValues()})
	file := s.dataPath + "/blocked"
	if err := os.WriteFile(file, []byte("x"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = file
	w := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "rollback", 0)
	after, _ := json.Marshal(map[string]any{"records": s.records, "modules": s.modules, "namespaces": s.namespaces, "audit": s.audit, "values": stableValues()})
	if w.Code != 503 || !bytes.Equal(before, after) {
		t.Fatalf("failed mutation retained domain state %d %s", w.Code, w.Body)
	}
}

func TestC311CapabilitiesMatchRoleAndLifecycleHTTP(t *testing.T) {
	s, m := c311Harness(t)
	for actor, role := range map[string]string{"designer": "workflow_designer", "manager": "department_manager", "operator": "service_agent"} {
		s.users[actor] = user{Email: actor + "@test", Active: true, ActorType: "staff", DepartmentCodes: []string{"GENERAL_SERVICES"}, DistrictCodes: []string{"NORTH"}}
		s.roles[actor] = map[string]bool{role: true}
		s.sessions[actor] = actor
		s.sessionTimes[actor] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	w := c311Call(m, "POST", "/api/v1/portal/service-requests", c311Valid, "owner", "actions", 0)
	p := c311Decode(t, w)
	id := p["request_id"].(string)
	path := "/api/v1/staff/service-requests/" + id
	detail := func(actor string) []any {
		t.Helper()
		w := c311Call(m, "GET", path, "", actor, "", 0)
		if w.Code != 200 {
			t.Fatal(actor, w.Code, w.Body)
		}
		return c311Decode(t, w)["available_actions"].([]any)
	}
	has := func(xs []any, value string) bool {
		for _, x := range xs {
			if x == value {
				return true
			}
		}
		return false
	}
	if len(detail("designer")) != 0 || c311Call(m, "POST", path+"/notes", `{"text":"Designer may not operate"}`, "designer", "", 1).Code != 403 {
		t.Fatal("workflow-only gained request write")
	}
	if !has(detail("operator"), "staff.request.transition") || has(detail("operator"), "staff.request.reassign") {
		t.Fatal("submitted actions")
	}
	triage := c311Call(m, "POST", path+"/transitions", `{"status":"TRIAGED"}`, "operator", "", 1)
	if triage.Code != 200 {
		t.Fatal(triage.Body)
	}
	if !has(detail("operator"), "staff.request.reassign") || has(detail("operator"), "staff.request.transition") {
		t.Fatal("triaged actions")
	}
	s.mu.Lock()
	rec, _ := c311RequestLocked(s, id)
	rec.Values["status"] = "RESOLVED"
	rec.Values["district_code"] = "SOUTH"
	s.records[rec.ModuleID][id] = rec
	s.mu.Unlock()
	if c311Contains(c311ActionsLocked(s, "operator", rec), "staff.request.transition") {
		t.Fatal("agent may reopen")
	}
	if !has(detail("manager"), "staff.request.transition") {
		t.Fatal("manager department scope/approval absent")
	}
	reopen := c311Call(m, "POST", path+"/transitions", `{"status":"REOPENED"}`, "manager", "", 2)
	if reopen.Code != 200 {
		t.Fatal("manager reopen", reopen.Code, reopen.Body)
	}
	s.mu.Lock()
	rec, _ = c311RequestLocked(s, id)
	rec.Values["status"] = "DRAFT"
	s.records[rec.ModuleID][id] = rec
	s.mu.Unlock()
	if len(detail("manager")) != 0 {
		t.Fatal("draft leaked staff actions")
	}
	if c311Call(m, "POST", path+"/transitions", `{"status":"SUBMITTED"}`, "manager", "", 3).Code != 409 {
		t.Fatal("staff draft transition accepted")
	}
}
