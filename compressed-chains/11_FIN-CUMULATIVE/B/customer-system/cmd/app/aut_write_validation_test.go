package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

func TestAUTConfinedPathBoundary(t *testing.T) {
	for _, path := range []string{"/", "/a", "/" + strings.Repeat("界", 1023), "/caf%C3%A9"} {
		if !autHTTPPathValid(path) {
			t.Errorf("valid path rejected %q", path)
		}
	}
	for _, path := range []string{"", "a", "//evil/a", "https://evil/a", "/a?", "/a?x=1", "/a#", "/a#f", "/a/../b", "/a/./b", "/%2e%2e/b", "/a\\b", "/a%5Cb", "/%2f/evil", "/" + strings.Repeat("a", 1024)} {
		if autHTTPPathValid(path) {
			t.Errorf("invalid path accepted %q", path)
		}
	}
}

// Reject the whole resulting definition without changing draft/version/history.
func TestAUTInvalidWritesAtomicAndValidBoundaries(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["designer@test"] = user{Email: "designer@test", Active: true, ActorType: "staff"}
	s.roles["designer@test"] = map[string]bool{"workflow_designer": true}
	s.sessions["session"] = "designer@test"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.namespaces["n"] = cmpNamespace{ID: "n", Slug: "ns", Enabled: true}
	s.modules["m"] = cmpModule{ID: "m", NamespaceID: "n", Handle: "mod", Fields: []map[string]any{{"handle": "title", "type": "STRING", "active": true, "required": true}, {"handle": "owner", "type": "USER", "active": true}, {"handle": "old", "type": "STRING", "active": false}}}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	base := map[string]any{"handle": "valid", "name": "Valid", "run_as": "designer@test", "trigger": map[string]any{"event_type": "schedule.due", "schedule": map[string]any{"every_seconds": float64(60)}}, "actions": []any{map[string]any{"kind": "HTTP_CALL", "path": "/one", "body": map[string]any{}}}}
	call := func(method, path string, body any, match string) *httptest.ResponseRecorder {
		data, _ := json.Marshal(body)
		r := httptest.NewRequest(method, path, bytes.NewReader(data))
		r.Header.Set("X-Session", "session")
		if match != "" {
			r.Header.Set("If-Match", match)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	clone := func() map[string]any {
		data, _ := json.Marshal(base)
		var item map[string]any
		json.Unmarshal(data, &item)
		return item
	}
	created := call("POST", "/api/v1/admin/workflows", base, "")
	if created.Code != 201 {
		t.Fatalf("valid create %d %s", created.Code, created.Body)
	}
	var stored autWorkflow
	json.Unmarshal(created.Body.Bytes(), &stored)
	tests := []struct {
		name, field string
		change      func(map[string]any)
	}{
		{"run-as", "/run_as", func(v map[string]any) { v["run_as"] = "nobody@test" }},
		{"schedule-zero", "/trigger/schedule/every_seconds", func(v map[string]any) {
			v["trigger"].(map[string]any)["schedule"] = map[string]any{"every_seconds": float64(0)}
		}},
		{"schedule-59", "/trigger/schedule/every_seconds", func(v map[string]any) {
			v["trigger"].(map[string]any)["schedule"] = map[string]any{"every_seconds": float64(59)}
		}},
		{"schedule-fraction", "/trigger/schedule/every_seconds", func(v map[string]any) {
			v["trigger"].(map[string]any)["schedule"] = map[string]any{"every_seconds": 60.5}
		}},
		{"schedule-both", "/trigger/schedule", func(v map[string]any) {
			v["trigger"].(map[string]any)["schedule"] = map[string]any{"every_seconds": float64(60), "at": "2030-01-01T00:00:00Z"}
		}},
		{"timezone", "/trigger/schedule/at", func(v map[string]any) {
			v["trigger"].(map[string]any)["schedule"] = map[string]any{"at": "2030-01-01T00:00:00"}
		}},
		{"trigger-unresolved", "/trigger/module", func(v map[string]any) {
			v["trigger"] = map[string]any{"event_type": "record.created", "namespace": "ns", "module": "missing"}
		}},
	}
	for _, path := range []string{"https://evil/a", "/../a", "/a?", "/a#", "/a%5cb", "/" + strings.Repeat("a", 1024)} {
		p := path
		tests = append(tests, struct {
			name, field string
			change      func(map[string]any)
		}{"path-" + p, "/actions/0/path", func(v map[string]any) {
			v["actions"] = []any{map[string]any{"kind": "HTTP_CALL", "path": p, "body": map[string]any{}}}
		}})
	}
	actions := []struct {
		name, field string
		a           map[string]any
	}{
		{"unknown-kind", "/actions/0/kind", map[string]any{"kind": "DELETE_RECORD"}},
		{"missing-kind", "/actions/0/kind", map[string]any{}},
		{"body-missing", "/actions/0/body", map[string]any{"kind": "HTTP_CALL", "path": "/a"}},
		{"body-scalar", "/actions/0/body", map[string]any{"kind": "HTTP_CALL", "path": "/a", "body": "bad"}},
		{"mail-empty", "/actions/0/to", map[string]any{"kind": "SEND_MAIL", "to": []any{}, "subject": "\"hi\"", "body": "\"body\""}},
		{"mail-subject", "/actions/0/subject", map[string]any{"kind": "SEND_MAIL", "to": []any{"\"a@test\""}, "body": "\"body\""}},
		{"schedule-set", "/actions/0", map[string]any{"kind": "SET_FIELD", "field": "title", "value": "\"hello\""}},
		{"schedule-assign", "/actions/0", map[string]any{"kind": "ASSIGN", "field": "owner", "value": "\"a@test\""}},
		{"create-unresolved", "/actions/0/module", map[string]any{"kind": "CREATE_RECORD", "namespace": "ns", "module": "missing", "values": map[string]any{}}},
		{"create-required", "/actions/0/values/title", map[string]any{"kind": "CREATE_RECORD", "namespace": "ns", "module": "mod", "values": map[string]any{}}},
		{"create-inactive", "/actions/0/values/old", map[string]any{"kind": "CREATE_RECORD", "namespace": "ns", "module": "mod", "values": map[string]any{"title": "\"a\"", "old": "\"a\""}}},
		{"schedule-record", "/actions/0/body/name", map[string]any{"kind": "HTTP_CALL", "path": "/a", "body": map[string]any{"name": "record.title"}}},
	}
	for _, a := range actions {
		a := a
		tests = append(tests, struct {
			name, field string
			change      func(map[string]any)
		}{a.name, a.field, func(v map[string]any) { v["actions"] = []any{a.a} }})
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			v := clone()
			v["handle"] = "invalid"
			tc.change(v)
			for _, method := range []string{"POST", "PATCH"} {
				path := "/api/v1/admin/workflows"
				match := ""
				if method == "PATCH" {
					path += "/" + stored.ID
					match = `"1"`
				}
				w := call(method, path, v, match)
				if w.Code != 422 || !strings.Contains(w.Body.String(), `"field":"`+tc.field+`"`) {
					t.Errorf("%s %d %s", method, w.Code, w.Body)
				}
				if len(s.workflows) != 1 || s.workflows[stored.ID].Version != 1 || s.workflows[stored.ID].Name != "Valid" {
					t.Fatal("rejected write mutated state")
				}
			}
		})
	}
	valid := []map[string]any{{"kind": "HTTP_CALL", "path": "/safe", "body": map[string]any{"name": "\"record.private\""}}, {"kind": "SEND_MAIL", "to": []any{"\"a@test\""}, "subject": "\"hi\"", "body": "\"body\""}, {"kind": "CREATE_RECORD", "namespace": "ns", "module": "mod", "values": map[string]any{"title": "\"a\""}}}
	for i, a := range valid {
		v := clone()
		v["handle"] = "valid-" + strings.Repeat("a", i+1)
		v["actions"] = []any{a}
		w := call("POST", "/api/v1/admin/workflows", v, "")
		if w.Code != 201 {
			t.Errorf("valid action %d %s", w.Code, w.Body)
		}
	}
}

func TestAUTInvalidRuntimePathHasNoOutboundEffect(t *testing.T) {
	var calls atomic.Int32
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { calls.Add(1); w.WriteHeader(200) }))
	defer server.Close()
	t.Setenv("WORKFLOW_HTTP_BASE_URL", server.URL)
	t.Setenv("WORKFLOW_OAUTH_TOKEN_URL", server.URL+"/token")
	s := sysTestState(t)
	s.ensureState()
	for _, p := range []string{"/a?", "/%2e%2e/a", "/a%5cb", "//elsewhere/a"} {
		out := autHTTPAction(s, autWorkflow{ID: "one"}, "execution", 0, map[string]any{"kind": "HTTP_CALL", "path": p, "body": map[string]any{}}, map[string]any{})
		if out.Outcome == "SUCCEEDED" {
			t.Errorf("invalid path success %q", p)
		}
	}
	if calls.Load() != 0 {
		t.Fatalf("invalid path caused %d outbound calls", calls.Load())
	}
}
