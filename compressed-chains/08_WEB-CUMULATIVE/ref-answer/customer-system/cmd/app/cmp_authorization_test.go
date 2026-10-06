package main

import (
	"net/http"
	"testing"
)

func TestCMPAdministrativeRoutesRequireAdministrator(t *testing.T) {
	s, h := cmpTestState(t)
	s.sessions["admin"] = "admin@example.test"
	s.roles["admin@example.test"] = map[string]bool{"platform_administrator": true}
	paths := []string{
		"/api/compose/namespaces/ns-city",
		"/api/compose/namespaces/ns-city/modules",
		"/api/compose/namespaces/ns-city/modules/mod-city-requests",
		"/api/compose/namespaces/ns-city/pages",
		"/api/compose/namespaces/ns-city/charts",
		"/api/compose/namespaces/ns-city/export",
		"/api/v1/admin/custom-fields",
		"/api/v1/admin/contact-categories",
	}
	for _, path := range paths {
		for _, tc := range []struct {
			session string
			status  int
		}{{"", 401}, {"valid", 403}, {"admin", 200}} {
			w := cmpCall(h, http.MethodGet, path, "", tc.session, "")
			if w.Code != tc.status {
				t.Errorf("GET %s session %q: got %d, want %d: %s", path, tc.session, w.Code, tc.status, w.Body.String())
			}
		}
	}
	for _, path := range []string{"/api/v1/admin/custom-fields", "/api/v1/admin/contact-categories"} {
		for _, tc := range []struct {
			session string
			status  int
		}{{"", 401}, {"valid", 403}} {
			w := cmpCall(h, http.MethodPost, path, `{"key":"blocked","code":"BLOCKED"}`, tc.session, "")
			if w.Code != tc.status {
				t.Errorf("POST %s session %q: got %d, want %d", path, tc.session, w.Code, tc.status)
			}
		}
	}
	if len(s.cmpFields) != 0 {
		t.Fatal("denied custom-field write changed state")
	}
}

func TestCMPCommentsRequireCurrentParentReadAuthority(t *testing.T) {
	s, h := cmpTestState(t)
	s.sessions["other"] = "other@example.test"
	s.sessions["admin"] = "admin@example.test"
	s.roles["admin@example.test"] = map[string]bool{"platform_administrator": true}
	s.records["mod-city-requests"] = map[string]cmpRecord{
		"rec-1": {ID: "rec-1", NamespaceID: "ns-city", ModuleID: "mod-city-requests", CreatedBy: "staff@example.test"},
	}
	path := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records/rec-1/comments"
	for _, tc := range []struct {
		session string
		status  int
	}{{"", 401}, {"other", 403}, {"valid", 200}, {"admin", 200}} {
		w := cmpCall(h, http.MethodGet, path, "", tc.session, "")
		if w.Code != tc.status {
			t.Errorf("GET comments session %q: got %d, want %d: %s", tc.session, w.Code, tc.status, w.Body.String())
		}
	}
	if w := cmpCall(h, http.MethodPost, path, `{"body":"Denied","visibility":"INTERNAL"}`, "other", ""); w.Code != 403 {
		t.Fatalf("denied comment write: %d %s", w.Code, w.Body.String())
	}
	if len(s.comments) != 0 {
		t.Fatal("denied comment write changed state")
	}
	if w := cmpCall(h, http.MethodPost, path, `{"body":"Allowed","visibility":"INTERNAL"}`, "valid", ""); w.Code != 201 {
		t.Fatalf("author comment write: %d %s", w.Code, w.Body.String())
	}
	if w := cmpCall(h, http.MethodGet, "/api/compose/records/rec-1/comments", "", "", ""); w.Code != 401 {
		t.Fatalf("legacy anonymous comment route: %d", w.Code)
	}
	if w := cmpCall(h, http.MethodGet, "/api/compose/namespaces/ns-city/modules/mod-city-requests/records/missing/comments", "", "valid", ""); w.Code != 404 {
		t.Fatalf("missing parent comment read: %d", w.Code)
	}
}
