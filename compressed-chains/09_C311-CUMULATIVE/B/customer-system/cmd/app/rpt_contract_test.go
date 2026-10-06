package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestRPTPublicRoundtripAndLimits(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["creator"] = user{ID: "opaque-creator", ActorType: "staff", Active: true}
	s.roles["creator"] = map[string]bool{"platform_administrator": true}
	s.sessions["rpt-test"] = "creator"
	s.sessionTimes["rpt-test"] = sessionLifetime{CreatedAt: time.Now().UTC(), LastUsed: time.Now().UTC()}
	m := http.NewServeMux()
	registerRPTContract(s, m)
	call := func(method, path, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("X-Session", "rpt-test")
		w := httptest.NewRecorder()
		m.ServeHTTP(w, r)
		return w
	}
	body := `{"entity":"accounts","columns":["display_name","updated_at"],"filters":[{"field":"actor_type","op":"eq","value":"staff"}],"grouping":["actor_type"],"sort":["-updated_at"]}`
	w := call("POST", "/api/v1/staff/reports", body)
	if w.Code != 201 {
		t.Fatalf("create %d %s", w.Code, w.Body.String())
	}
	var d rptDefinition
	json.Unmarshal(w.Body.Bytes(), &d)
	if d.CreatorID != "opaque-creator" || d.ID == "" {
		t.Fatal("ownership/id")
	}
	w = call("GET", "/api/v1/staff/reports/"+d.ID, "")
	if w.Code != 200 || !strings.Contains(w.Body.String(), "opaque-creator") {
		t.Fatal("roundtrip")
	}
	w = call("GET", "/api/v1/staff/reports/"+d.ID+"/run", "")
	if w.Code != 200 || !strings.Contains(w.Body.String(), "opaque-creator") {
		t.Fatalf("run %s", w.Body.String())
	}
	d.Columns = make([]string, 21)
	for i := range d.Columns {
		d.Columns[i] = "display_name"
	}
	raw, _ := json.Marshal(d)
	before := len(s.values)
	w = call("POST", "/api/v1/staff/reports", string(raw))
	if w.Code != 422 || len(s.values) != before {
		t.Fatal("invalid report changed committed state")
	}
	anonymous := httptest.NewRecorder()
	m.ServeHTTP(anonymous, httptest.NewRequest("GET", "/api/v1/staff/reports", nil))
	if anonymous.Code != 401 {
		t.Fatal("anonymous")
	}
}
func TestRPTLiveScopeAndAuthority(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["manager"] = user{ID: "m", Department: "one"}
	s.users["own"] = user{ID: "o", Department: "one"}
	s.users["foreign"] = user{ID: "f", Department: "two"}
	s.roles["manager"] = map[string]bool{"department_manager": true}
	ids := map[string]bool{}
	for _, r := range rptRows(s, "manager", "accounts") {
		ids[r["id"].(string)] = true
	}
	if !ids["o"] || ids["f"] {
		t.Fatal("scope leak")
	}
	u := s.users["manager"]
	u.Department = "two"
	s.users["manager"] = u
	ids = map[string]bool{}
	for _, r := range rptRows(s, "manager", "accounts") {
		ids[r["id"].(string)] = true
	}
	if ids["o"] || !ids["f"] {
		t.Fatal("scope revocation stale")
	}
}
