package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCMPChartsAggregateCurrentRecordScopeAndRejectRemovedFields(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.sessionTimes = nil
	for _, actor := range []string{"admin", "agent"} {
		s.users[actor] = user{Email: actor, ActorType: "staff", Active: true}
		s.sessions[actor+"-session"] = actor
	}
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	s.roles["agent"] = map[string]bool{"service_agent": true}
	s.namespaces["n"] = cmpNamespace{ID: "n", Slug: "test", Enabled: true}
	m := cmpModule{ID: "m", NamespaceID: "n", Fields: []map[string]any{{"handle": "group", "type": "BOOLEAN", "active": true}, {"handle": "number", "type": "INTEGER", "active": true}}, Permissions: map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}, "service_agent": {"create": true, "read": true, "update": true, "delete": true, "condition": map[string]any{"kind": "creator"}}}}
	s.modules["m"] = m
	s.records["m"] = map[string]cmpRecord{"a": {ID: "a", CreatedBy: "agent", Values: map[string]any{"group": true, "number": 3.}}, "b": {ID: "b", CreatedBy: "admin", Values: map[string]any{"group": true, "number": 7.}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	call := func(method, path, body, session string) (int, map[string]any) {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("X-Session", session)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		out := map[string]any{}
		json.Unmarshal(w.Body.Bytes(), &out)
		return w.Code, out
	}
	for _, aggregation := range []string{"COUNT", "SUM", "AVG", "MIN", "MAX"} {
		metric := "number"
		if aggregation == "COUNT" {
			metric = "count"
		}
		body := fmt.Sprintf(`{"handle":"chart-%s","name":"Chart","module_id":"m","report_definition":{"dimension":"group","metric":"%s","aggregation":"%s"}}`, strings.ToLower(aggregation), metric, aggregation)
		status, chart := call("POST", "/api/compose/namespaces/n/charts", body, "admin-session")
		if status != 201 {
			t.Fatalf("create %d %v", status, chart)
		}
		id := chart["chart_id"].(string)
		path := "/api/compose/namespaces/n/charts/" + id + "/report"
		status, report := call("GET", path, "", "agent-session")
		if status != 200 {
			t.Fatalf("read %d %v", status, report)
		}
		rows := report["rows"].([]any)
		row := rows[0].(map[string]any)
		want := 3.
		if aggregation == "COUNT" {
			want = 1
		}
		if len(rows) != 1 || row["value"] != want || row["record_count"] != 1. {
			t.Fatalf("scope aggregation %s %v", aggregation, report)
		}
		_, report = call("GET", path, "", "admin-session")
		if report["rows"].([]any)[0].(map[string]any)["record_count"] != 2. {
			t.Fatal("admin report not separately scoped")
		}
		if aggregation == "SUM" {
			m.Fields[1]["active"] = false
			s.modules["m"] = m
			if status, _ = call("GET", path, "", "admin-session"); status != 422 {
				t.Fatal("removed metric accepted")
			}
			m.Fields[1]["active"] = true
			s.modules["m"] = m
		}
	}
	if status, _ := call("POST", "/api/compose/namespaces/n/charts", `{"handle":"bad","name":"Bad","module_id":"m","report_definition":{"dimension":"missing","metric":"count","aggregation":"COUNT"}}`, "admin-session"); status != 422 {
		t.Fatal("unknown dimension admitted")
	}
}
