package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

func TestServiceRequestExportPagination(t *testing.T) {
	s := &state{serviceRequests: map[string]serviceRequest{
		"SR-000002": {ID: "SR-000002"},
		"SR-000001": {ID: "SR-000001"},
	}}
	mux := http.NewServeMux()
	registerDATA(s, mux)
	request := func(query string) *httptest.ResponseRecorder {
		t.Helper()
		r := httptest.NewRequest(http.MethodGet, "/api/v1/export/service-requests?"+query, nil)
		r.Header.Set("Authorization", "Bearer test")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	first := request("page_size=1")
	if first.Code != http.StatusOK {
		t.Fatalf("first page: %d %s", first.Code, first.Body.String())
	}
	var page struct {
		Items []serviceRequest `json:"items"`
		Next  string           `json:"next_page_token"`
	}
	if err := json.Unmarshal(first.Body.Bytes(), &page); err != nil || len(page.Items) != 1 || page.Items[0].ID != "SR-000001" || page.Next == "" {
		t.Fatalf("first page: %s (%v)", first.Body.String(), err)
	}
	second := request("page_size=1&page_token=" + url.QueryEscape(page.Next))
	page = struct {
		Items []serviceRequest `json:"items"`
		Next  string           `json:"next_page_token"`
	}{}
	if err := json.Unmarshal(second.Body.Bytes(), &page); second.Code != http.StatusOK || err != nil || len(page.Items) != 1 || page.Items[0].ID != "SR-000002" || page.Next != "" {
		t.Fatalf("second page: %d %s (%v)", second.Code, second.Body.String(), err)
	}
	for _, query := range []string{"page_token=garbage", "page_token=MQ", "page_size=1oops"} {
		response := request(query)
		if response.Code == http.StatusOK || !strings.Contains(response.Body.String(), "INVALID_") {
			t.Fatalf("invalid query %q: %d %s", query, response.Code, response.Body.String())
		}
	}
}
