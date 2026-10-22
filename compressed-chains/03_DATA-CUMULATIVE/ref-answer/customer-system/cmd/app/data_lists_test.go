package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

func TestDATAListFiltersSortPagingAndValidation(t *testing.T) {
	s := sysTestState(t)
	rows := []map[string]any{{"id": "id-b", "client_id": "b", "active": true, "registered_at": "2026-01-01T00:00:00Z"}, {"id": "id-a", "client_id": "a", "active": true, "registered_at": "2026-01-01T00:00:00Z"}, {"id": "id-c", "client_id": "c", "active": false, "registered_at": "2026-01-01T00:00:00Z"}}
	call := func(query string) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		serveDATAListLocked(w, httptest.NewRequest("GET", "/list"+query, nil), s, "clients", "admin", rows)
		return w
	}
	first := call("?page_size=1&filter=active:eq:true&sort=registered_at")
	if first.Code != 200 {
		t.Fatal(first.Body.String())
	}
	var page map[string]any
	_ = json.Unmarshal(first.Body.Bytes(), &page)
	if page["items"].([]any)[0].(map[string]any)["client_id"] != "a" || page["total_count"] != float64(2) {
		t.Fatal(page)
	}
	token := page["next_page_token"].(string)
	next := call("?page_size=1&filter=active:eq:true&sort=registered_at&page_token=" + url.QueryEscape(token))
	_ = json.Unmarshal(next.Body.Bytes(), &page)
	if page["items"].([]any)[0].(map[string]any)["client_id"] != "b" || page["next_page_token"] != nil {
		t.Fatal(page)
	}
	for _, tc := range []struct {
		query, code string
		status      int
	}{{"?page_size=-1", "OUT_OF_RANGE", 422}, {"?page_size=1.5", "INVALID_FORMAT", 422}, {"?sort=active", "INVALID_VALUE", 422}, {"?sort=client_id,registered_at,client_id,registered_at", "TOO_MANY_ITEMS", 422}, {"?page_token=bogus", "INVALID_PAGE_TOKEN", 400}, {"?filter=active:eq:yes", "INVALID_FILTER", 422}, {"?filter=client_id:eq:a&filter=unknown:eq:a", "failing_filter", 422}} {
		w := call(tc.query)
		if w.Code != tc.status || !strings.Contains(w.Body.String(), tc.code) {
			t.Fatalf("%s: %d %s", tc.query, w.Code, w.Body.String())
		}
	}
	if w := call("?filter=client_id:eq:missing"); w.Code != 200 || !strings.Contains(w.Body.String(), `"items":[]`) {
		t.Fatal(w.Body.String())
	}
	filters, index := parseDATAFilters([]string{`client_id:in:one\,two,back\\slash`}, dataLists["clients"])
	if index != -1 || filters[0].Value.([]any)[0] != "one,two" || filters[0].Value.([]any)[1] != `back\slash` {
		t.Fatal(filters, index)
	}
}
func TestDATAEventsCursorResumesAcrossReload(t *testing.T) {
	s := sysTestState(t)
	s.ensureDATAStateLocked()
	s.data.Events = []domainEvent{{ID: "a", ResourceType: "account", ResourceID: "account-a", ChangeKind: "CREATED", OccurredAt: "2026-01-01T00:00:00Z"}}
	call := func(s *state, token string) map[string]any {
		rows := []map[string]any{}
		for _, e := range s.data.Events {
			rows = append(rows, dataObject(e))
		}
		w := httptest.NewRecorder()
		serveDATAListLocked(w, httptest.NewRequest(http.MethodGet, "/events?page_token="+token, nil), s, "events", "admin", rows)
		var page map[string]any
		_ = json.Unmarshal(w.Body.Bytes(), &page)
		return page
	}
	first := call(s, "")
	token := first["next_page_token"].(string)
	if token == "" {
		t.Fatal("null event cursor")
	}
	encoded, _ := json.Marshal(s.snapshot())
	var p persistedState
	_ = json.Unmarshal(encoded, &p)
	loaded := sysTestState(t)
	loaded.restore(p)
	loaded.data.Events = append(loaded.data.Events, domainEvent{ID: "b", ResourceType: "account", ResourceID: "account-b", ChangeKind: "UPDATED", OccurredAt: "2026-01-01T00:00:01Z"})
	page := call(loaded, token)
	items := page["items"].([]any)
	if len(items) != 1 || items[0].(map[string]any)["event_id"] != "b" {
		t.Fatal(page)
	}
	page = call(loaded, page["next_page_token"].(string))
	if len(page["items"].([]any)) != 0 || page["next_page_token"] == nil {
		t.Fatal(page)
	}
}

func TestDATAFilterEscapesAndOrderedTypes(t *testing.T) {
	for _, raw := range []string{`client_id:eq:one\,two`, `client_id:ne:back\\slash`} {
		f, index := parseDATAFilters([]string{raw}, dataLists["clients"])
		if index != -1 || strings.Contains(f[0].Value.(string), `\,`) || strings.Contains(f[0].Value.(string), `\\`) {
			t.Fatal("escape not decoded", raw, f, index)
		}
	}
	for _, raw := range []string{`client_id:eq:bad\q`, `client_id:lt:abc`, `active:ge:true`, `client_id:eq:trailing\`} {
		if _, index := parseDATAFilters([]string{raw}, dataLists["clients"]); index != 0 {
			t.Fatal("invalid filter accepted", raw)
		}
	}
}
