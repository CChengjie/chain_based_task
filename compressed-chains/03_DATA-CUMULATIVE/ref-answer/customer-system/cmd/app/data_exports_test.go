package main

import (
	"encoding/json"
	"net/http/httptest"
	"net/url"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestDATAExportSnapshotResumeFieldsAndRate(t *testing.T) {
	s := sysTestState(t)
	s.users = map[string]user{}
	for _, id := range []string{"c", "a", "b"} {
		s.users[id] = user{ID: id, Email: id + "@example.test", LoginIdentifier: id, ActorType: "constituent", Active: true, Roles: []string{"constituent"}, CreatedAt: "2020-01-01T00:00:00Z", PasswordHash: "never-export-password"}
	}
	if err := s.prepareDATARecordsLocked(); err != nil {
		t.Fatal(err)
	}
	call := func(s *state, query, client string) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		dataExportLocked(w, httptest.NewRequest("GET", "/api/v1/export/accounts"+query, nil), s, client, "accounts")
		return w
	}
	w := call(s, "?page_size=1", "city311-records-office")
	var page map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	first := page["items"].([]any)[0].(map[string]any)
	if w.Code != 200 || first["account_id"] != "a" || strings.Contains(w.Body.String(), "never-export-password") {
		t.Fatal(w.Code, w.Body.String())
	}
	fields := []string{"account_id", "email", "login_identifier", "display_name", "actor_type", "preferred_language", "active", "roles", "department_codes", "district_codes", "contact_category", "email_opt_out", "created_at", "updated_at"}
	if len(first) != len(fields) {
		t.Fatal("export shape", first)
	}
	for _, key := range fields {
		if _, exists := first[key]; !exists {
			t.Fatal("missing field", key)
		}
	}
	token := page["next_page_token"].(string)
	generation := page["generated_at"]
	encoded, _ := json.Marshal(s.snapshot())
	var p persistedState
	_ = json.Unmarshal(encoded, &p)
	loaded := sysTestState(t)
	loaded.restore(p)
	u := loaded.users["b"]
	u.DisplayName = "new live state"
	loaded.users["b"] = u
	w = call(loaded, "?page_size=1&page_token="+url.QueryEscape(token), "city311-records-office")
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	if w.Code != 200 || page["generated_at"] != generation || page["items"].([]any)[0].(map[string]any)["display_name"] == "new live state" {
		t.Fatal("snapshot changed", w.Code, w.Body.String())
	}
	for _, query := range []string{"?page_size=2&page_token=" + token, "?updated_since=invalid"} {
		if w = call(loaded, query, "city311-records-office"); w.Code < 400 {
			t.Fatal("invalid export accepted", query)
		}
	}
	if w = call(loaded, "?page_size=1&page_token="+token, "another-client"); w.Code != 400 {
		t.Fatal("client cursor binding", w.Code)
	}
	if w = call(loaded, "?updated_since=2020-01-01T00:00:00Z", "since-client"); w.Code != 200 {
		t.Fatal(w.Body.String())
	}
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	if len(page["items"].([]any)) != 3 {
		t.Fatal("inclusive filter", page)
	}
	loaded.data.Rates["rate-client"] = make([]time.Time, 60)
	for i := range loaded.data.Rates["rate-client"] {
		loaded.data.Rates["rate-client"][i] = time.Now()
	}
	if w = call(loaded, "", "rate-client"); w.Code != 429 || w.Header().Get("Retry-After") == "" {
		t.Fatal("rate", w.Code, w.Body.String())
	}
	if !reflect.DeepEqual(s.users["a"], loaded.users["a"]) {
		t.Fatal("export changed account")
	}
}

func TestDATARevocationNoopStillAudits(t *testing.T) {
	s := contentTestState(t)
	s.ensureDATAStateLocked()
	mux := newProductMux(s)
	registerDATAClients(s, mux)
	for _, version := range []string{`"1"`, `"2"`} {
		r := httptest.NewRequest("POST", "/api/v1/admin/integration-clients/city311-records-office/revoke", nil)
		r.Header.Set("X-Session", "admin-session")
		r.Header.Set("If-Match", version)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != 200 {
			t.Fatal(w.Code, w.Body.String())
		}
	}
	count := 0
	for _, event := range s.audit {
		if event.Action == "integration_client.revoke" {
			count++
		}
	}
	if count != 2 {
		t.Fatal("successful revocation audit count", count)
	}
}
