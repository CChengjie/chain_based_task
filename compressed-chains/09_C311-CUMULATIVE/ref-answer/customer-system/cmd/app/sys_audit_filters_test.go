package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"testing"
)

func TestSYSAuditNamedFiltersCombineWithDATATypedFilters(t *testing.T) {
	s := dataEventTestState(t)
	a := s.users["admin"]
	a.ID = "opaque-admin"
	s.users["admin"] = a
	s.audit = []auditEvent{
		{Actor: "admin", Object: "one", Action: "profile.updated", Time: "2026-10-01T00:00:00Z", Metadata: map[string]string{"entity_type": "account"}},
		{Actor: "admin", Object: "two", Action: "publication.publish", Time: "2026-10-02T00:00:00Z", Metadata: map[string]string{"entity_type": "branding"}},
		{Actor: "resident", Object: "three", Action: "profile.updated", Time: "2026-10-03T00:00:00Z", Metadata: map[string]string{"entity_type": "account"}},
	}
	mux := http.NewServeMux()
	registerDATAAuditList(s, mux)
	request := func(query string) (int, map[string]any) {
		r := httptest.NewRequest("GET", "/api/v1/staff/audit-events"+query, nil)
		r.Header.Set("X-Session", "admin")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var body map[string]any
		_ = json.Unmarshal(w.Body.Bytes(), &body)
		return w.Code, body
	}
	for _, query := range []string{"?entity_type=absent", "?event_type=absent", "?actor_id=absent", "?from=2100-01-01T00:00:00Z&to=2101-01-01T00:00:00Z"} {
		status, body := request(query)
		if status != 200 || len(body["items"].([]any)) != 0 || body["next_page_token"] != nil || body["total_count"] != float64(0) {
			t.Fatal(query, status, body)
		}
	}
	for _, query := range []string{"?entity_type=branding", "?event_type=publication.publish", "?entity_type=account&actor_id=opaque-admin", "?from=2026-10-02T00:00:00Z&to=2026-10-02T00:00:00Z", "?entity_type=account&filter=actor_id:eq:opaque-admin"} {
		status, body := request(query)
		if status != 200 || len(body["items"].([]any)) != 1 || len(body["applied_filters"].([]any)) == 0 {
			t.Fatal(query, status, body)
		}
	}
	for _, query := range []string{"?from=invalid", "?actor_id=one&actor_id=two", "?to="} {
		if status, body := request(query); status != 422 {
			t.Fatal(query, status, body)
		}
	}
	status, page := request("?entity_type=account&page_size=1")
	if status != 200 || page["next_page_token"] == nil {
		t.Fatal(status, page)
	}
	token := url.QueryEscape(page["next_page_token"].(string))
	if status, body := request("?entity_type=account&page_size=1&page_token=" + token); status != 200 || len(body["items"].([]any)) != 1 {
		t.Fatal("continuation", status, body)
	}
	if status, _ := request("?entity_type=branding&page_size=1&page_token=" + token); status != 400 {
		t.Fatal("query replay was not rejected", status)
	}
}
