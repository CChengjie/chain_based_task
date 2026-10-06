package main

import (
	"encoding/json"
	"net/http/httptest"
	"testing"
)

func TestCMPRecordListTypedFiltersBoundsAndPaging(t *testing.T) {
	s := &state{users: map[string]user{"agent": {ID: "a", ActorType: "staff"}}, roles: map[string]map[string]bool{"agent": {"service_agent": true}}, sessions: map[string]string{"s": "agent"}, modules: map[string]cmpModule{}}
	m := cmpModule{ID: "m", Version: 1, Fields: []map[string]any{{"handle": "number", "type": "INTEGER", "active": true}, {"handle": "flag", "type": "BOOLEAN", "active": true}, {"handle": "date", "type": "DATE", "active": true}, {"handle": "files", "type": "FILE", "active": true}}}
	s.modules[m.ID] = m
	rows := []cmpRecord{{ID: "a", Values: map[string]any{"number": 1., "flag": true, "date": "2026-01-01", "files": []any{}}}, {ID: "b", Values: map[string]any{"number": 3., "flag": true, "date": "2026-01-03"}}, {ID: "c", Values: map[string]any{"number": 2., "flag": false}}}
	call := func(q string) (int, map[string]any) {
		r := httptest.NewRequest("GET", "/api/compose/namespaces/n/modules/m/records"+q, nil)
		r.Header.Set("X-Session", "s")
		w := httptest.NewRecorder()
		cmpRecordListResponse(s, w, r, m, rows)
		var body map[string]any
		if json.Unmarshal(w.Body.Bytes(), &body) != nil {
			t.Fatal(w.Body.String())
		}
		return w.Code, body
	}
	status, body := call("?filter=number:ge:0&filter=flag:eq:true&sort=-number&filter=date:ge:2026-01-01&page_size=1")
	if status != 200 || body["total_count"] != 2. || body["items"].([]any)[0].(map[string]any)["record_id"] != "b" {
		t.Fatalf("filter/sort failed %v", body)
	}
	f := body["applied_filters"].([]any)[0].(map[string]any)
	if f["field"] != "number" || f["value"] != 0. {
		t.Fatal("typed predicate projection")
	}
	token := body["next_page_token"].(string)
	_, next := call("?filter=number:ge:0&filter=flag:eq:true&sort=-number&filter=date:ge:2026-01-01&page_size=1&page_token=" + token)
	if next["items"].([]any)[0].(map[string]any)["record_id"] != "a" {
		t.Fatal("paging duplicated/lost records")
	}
	if status, body := call("?page_size=invalid"); status != 422 || body["parameter"] != "?page_size" || body["errors"].([]any)[0].(map[string]any)["field"] != "" {
		t.Fatal("annex query error representation")
	}
	if status, _ := call("?filter=files:eq:any"); status != 422 {
		t.Fatal("file eq admitted")
	}
	if status, _ := call("?sort=files"); status != 422 {
		t.Fatal("file sort admitted")
	}
	if status, _ := call("?filter=number:eq:NaN"); status != 422 {
		t.Fatal("nonfinite value admitted")
	}
	if status, _ := call("?filter=date:eq:2026-01-90"); status != 422 {
		t.Fatal("invalid date admitted")
	}
	_, body = call("?filter=files:present:true")
	if body["total_count"] != 0. {
		t.Fatal("empty FILE considered present")
	}
	rows = rows[:1]
	if status, _ := call("?filter=number:ge:0&filter=flag:eq:true&sort=-number&filter=date:ge:2026-01-01&page_size=1&page_token=" + token); status != 400 {
		t.Fatal("snapshot exposed record after scope restriction")
	}
	s.roles["agent"]["service_agent"] = false
	if status, _ := call("?filter=number:ge:0&filter=flag:eq:true&sort=-number&filter=date:ge:2026-01-01&page_size=1&page_token=" + token); status != 400 {
		t.Fatal("snapshot reused after membership change")
	}
}
