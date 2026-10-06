package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestCMPApplicationsRespectLiveRolesAndNamespaceMembership(t *testing.T) {
	s := &state{users: map[string]user{"agent@test": {ActorType: "staff"}}, roles: map[string]map[string]bool{"agent@test": {"service_agent": true}}, sessions: map[string]string{"session": "agent@test"}, namespaces: map[string]cmpNamespace{"staff-ns": {ID: "staff-ns", Enabled: true, ApplicationIDs: []string{"app_staff"}}, "hidden": {ID: "hidden", Enabled: false, ApplicationIDs: []string{"app_staff"}}}}
	mux := http.NewServeMux()
	registerCMPApplications(s, mux)
	read := func() []map[string]any {
		r := httptest.NewRequest("GET", "/api/compose/applications", nil)
		r.Header.Set("X-Session", "session")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var body struct {
			Items []map[string]any `json:"items"`
		}
		if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &body) != nil {
			t.Fatalf("%d %s", w.Code, w.Body.String())
		}
		return body.Items
	}
	items := read()
	if len(items) != 1 || items[0]["application_id"] != "app_staff" || len(items[0]["namespace_ids"].([]any)) != 1 {
		t.Fatalf("staff visible applications %v", items)
	}
	s.roles["agent@test"]["platform_administrator"] = true
	items = read()
	if len(items) != 2 || items[1]["application_id"] != "app_admin" {
		t.Fatalf("admin scope %v", items)
	}
	delete(s.roles["agent@test"], "platform_administrator")
	if len(read()) != 1 {
		t.Fatal("revocation stale")
	}
}
