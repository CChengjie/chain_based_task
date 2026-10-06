package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestCMPVersionSyntaxBoundary(t *testing.T) {
	for _, value := range []string{"", "1", "W/\"1\"", "\"-1\"", "\"1.0\"", "\"1\",\"2\""} {
		r := httptest.NewRequest("PATCH", "/", nil)
		r.Header.Set("If-Match", value)
		w := httptest.NewRecorder()
		if cmpIfMatch(w, r, 1) || w.Code != 428 || !strings.Contains(w.Body.String(), "EXPECTED_VERSION_REQUIRED") {
			t.Fatal(value, w.Code, w.Body)
		}
	}
	for _, test := range []struct {
		value   string
		current int
		status  int
		allowed bool
	}{{`"1"`, 1, 200, true}, {`"1"`, 2, 409, false}} {
		r := httptest.NewRequest("PATCH", "/", nil)
		r.Header.Set("If-Match", test.value)
		w := httptest.NewRecorder()
		allowed := cmpIfMatch(w, r, test.current)
		if allowed != test.allowed || (!allowed && w.Code != test.status) {
			t.Fatal(test, w.Code, w.Body)
		}
	}
}
func TestCMPMalformedVersionChangesNoRecordRevisionOrEvent(t *testing.T) {
	s, h := cmpTestState(t)
	base := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	w := cmpCall(h, "POST", base, `{"values":{"summary":"unchanged"}}`, "valid", "")
	if w.Code != 201 {
		t.Fatal(w.Code, w.Body)
	}
	var record cmpRecord
	json.Unmarshal(w.Body.Bytes(), &record)
	path := base + "/" + record.ID
	beforeEvents := len(s.domainEvents)
	beforeAudit := len(s.audit)
	beforeRevisions := len(s.revisions[record.ID])
	for _, method := range []string{http.MethodPatch, http.MethodDelete} {
		w := cmpCall(h, method, path, `{"values":{"summary":"tampered"}}`, "valid", "1")
		if w.Code != 428 {
			t.Fatal(method, w.Code, w.Body)
		}
	}
	if s.records[record.ModuleID][record.ID].Values["summary"] != "unchanged" || s.records[record.ModuleID][record.ID].Version != record.Version || len(s.revisions[record.ID]) != beforeRevisions || len(s.domainEvents) != beforeEvents || len(s.audit) != beforeAudit {
		t.Fatal("malformed-version mutation changed product state")
	}
}
