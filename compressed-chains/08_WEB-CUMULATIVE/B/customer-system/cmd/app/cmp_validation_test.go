package main

import (
	"encoding/json"
	"net/http"
	"strings"
	"sync"
	"testing"
)

func cmpValidationModule() cmpModule {
	return cmpModule{ID: "mod-city-requests", NamespaceID: "ns-city", Permissions: map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}, "service_agent": {"create": true, "read": true, "update": true, "delete": true}}, Fields: []map[string]any{
		{"handle": "text", "type": "TEXT", "required": true, "min_length": float64(2), "max_length": float64(5)},
		{"handle": "integer", "type": "INTEGER", "min": float64(0), "max": float64(10)},
		{"handle": "decimal", "type": "DECIMAL", "min": float64(0), "max": float64(10)},
		{"handle": "date", "type": "DATE", "min": "2026-01-01", "max": "2026-12-31"},
		{"handle": "datetime", "type": "DATETIME"},
		{"handle": "email", "type": "EMAIL", "unique": true},
		{"handle": "url", "type": "URL"},
		{"handle": "user", "type": "USER"},
		{"handle": "reference", "type": "RECORD", "ref_module_id": "target"},
	}}
}

func TestCMPRecordFieldFormatsRangesAndAtomicity(t *testing.T) {
	s, h := cmpTestState(t)
	s.modules["mod-city-requests"] = cmpValidationModule()
	base := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	cases := []struct {
		value       string
		field, code string
	}{
		{`{"text":"valid","date":"2026-99-99"}`, "date", "INVALID_FORMAT"},
		{`{"text":"valid","date":"2025-12-31"}`, "date", "OUT_OF_RANGE"},
		{`{"text":"valid","datetime":"yesterday"}`, "datetime", "INVALID_FORMAT"},
		{`{"text":"valid","email":"bad"}`, "email", "INVALID_FORMAT"},
		{`{"text":"valid","url":"not a url"}`, "url", "INVALID_FORMAT"},
		{`{"text":"valid","integer":-1}`, "integer", "OUT_OF_RANGE"},
		{`{"text":"valid","integer":1.5}`, "integer", "INVALID_FORMAT"},
		{`{"text":"valid","decimal":10.1}`, "decimal", "OUT_OF_RANGE"},
		{`{"text":["aa","bb"]}`, "text", "TOO_MANY_ITEMS"},
		{`{"text":"valid","reference":"missing"}`, "reference", "INVALID_VALUE"},
		{`{"text":"valid","user":"missing"}`, "user", "INVALID_VALUE"},
	}
	for _, tc := range cases {
		w := cmpCall(h, http.MethodPost, base, `{"values":`+tc.value+`}`, "valid", "")
		if w.Code != 422 {
			t.Fatalf("%s: %d %s", tc.value, w.Code, w.Body.String())
		}
		var response struct {
			Errors []map[string]string `json:"errors"`
		}
		_ = json.Unmarshal(w.Body.Bytes(), &response)
		found := false
		for _, issue := range response.Errors {
			if issue["field"] == "/values/"+tc.field && issue["code"] == tc.code {
				found = true
			}
		}
		if !found {
			t.Fatalf("wrong error: %s", w.Body.String())
		}
		if len(s.records["mod-city-requests"]) != 0 || len(s.audit) != 0 || len(s.revisions) != 0 {
			t.Fatal("rejected create changed persistent state")
		}
	}
	w := cmpCall(h, http.MethodPost, base, `{"values":{"text":"valid","integer":0,"decimal":10,"date":"2026-12-31","datetime":"2026-09-20T00:00:00Z","email":"a@example.test","url":"https://example.test/path"}}`, "valid", "")
	if w.Code != 201 {
		t.Fatalf("inclusive boundaries: %d %s", w.Code, w.Body.String())
	}
	var record cmpRecord
	_ = json.Unmarshal(w.Body.Bytes(), &record)
	before := len(s.audit)
	history := len(s.revisions[record.ID])
	w = cmpCall(h, http.MethodPatch, base+"/"+record.ID, `{"values":{"email":"bad"}}`, "valid", `"1"`)
	if w.Code != 422 || s.records[record.ModuleID][record.ID].Version != 1 || s.records[record.ModuleID][record.ID].Values["email"] != "a@example.test" || len(s.audit) != before || len(s.revisions[record.ID]) != history {
		t.Fatalf("rejected update changed record/history: %d %s", w.Code, w.Body.String())
	}
}

func TestCMPRecordUniqueCommitConcurrency(t *testing.T) {
	s, h := cmpTestState(t)
	s.modules["mod-city-requests"] = cmpValidationModule()
	base := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	var group sync.WaitGroup
	codes := make(chan int, 8)
	for i := 0; i < 8; i++ {
		group.Add(1)
		go func() {
			defer group.Done()
			codes <- cmpCall(h, http.MethodPost, base, `{"values":{"text":"valid","email":"same@example.test"}}`, "valid", "").Code
		}()
	}
	group.Wait()
	close(codes)
	created, rejected := 0, 0
	for code := range codes {
		if code == 201 {
			created++
		} else if code == 422 {
			rejected++
		} else {
			t.Fatalf("unexpected result %d", code)
		}
	}
	if created != 1 || rejected != 7 || len(s.records["mod-city-requests"]) != 1 || len(s.audit) != 1 {
		t.Fatalf("uniqueness race: created %d rejected %d", created, rejected)
	}
	var id string
	for key := range s.records["mod-city-requests"] {
		id = key
	}
	if w := cmpCall(h, http.MethodPatch, base+"/"+id, `{"values":{"email":"same@example.test"}}`, "valid", `"1"`); w.Code != 200 {
		t.Fatalf("self uniqueness incorrectly rejected: %d %s", w.Code, w.Body.String())
	}
}

func TestCMPFieldValidationOrderingReferencesAndEscapedPointer(t *testing.T) {
	m := cmpValidationModule()
	issues := cmpFieldErrors(m, map[string]any{"email": "bad", "integer": "bad", "text": "x"}, nil)
	expected := []string{"/values/text", "/values/integer", "/values/email"}
	if len(issues) != len(expected) {
		t.Fatal(issues)
	}
	for i, path := range expected {
		if issues[i]["field"] != path {
			t.Fatal(issues)
		}
	}
	m.Fields = []map[string]any{{"handle": "a~/b", "type": "INTEGER"}}
	issues = cmpFieldErrors(m, map[string]any{"a~/b": "bad"}, nil)
	if issues[0]["field"] != "/values/a~0~1b" {
		t.Fatal(issues)
	}
	s := &state{users: map[string]user{"a@example.test": {ID: "actor-a"}}, records: map[string]map[string]cmpRecord{"target": {"record-a": {ID: "record-a"}}}}
	issues = cmpRecordFieldErrorsLocked(s, cmpValidationModule(), map[string]any{"text": "valid", "user": "actor-a", "reference": "record-a"}, nil, "")
	if len(issues) != 0 {
		t.Fatal(issues)
	}
	multi := cmpModule{Fields: []map[string]any{{"handle": "emails", "type": "EMAIL", "multi": true, "max_items": float64(1)}}}
	issues = cmpFieldErrors(multi, map[string]any{"emails": []any{"a@example.test", "b@example.test"}}, nil)
	if len(issues) != 1 || issues[0]["code"] != "TOO_MANY_ITEMS" {
		t.Fatal(issues)
	}
	file := cmpModule{Fields: []map[string]any{{"handle": "files", "type": "FILE", "multi": true}}}
	issues = cmpFieldErrors(file, map[string]any{"files": []any{map[string]any{"filename": "a.txt", "media_type": "text/plain", "sensitivity": "INTERNAL", "content_base64": "YQ=="}}}, nil)
	if len(issues) != 0 {
		t.Fatal("valid FILE object representation regressed", issues)
	}
	if !strings.HasPrefix(cmpFieldPointer("x"), "/values/") {
		t.Fatal("pointer not rooted at request")
	}
}
