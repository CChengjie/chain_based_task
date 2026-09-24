package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATAResidentImportAtomicConvergentAndDurable(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@example.test"] = user{Email: "admin@example.test", ActorType: "platform_administrator", Active: true}
	s.sessions["admin-session"] = "admin@example.test"
	s.sessionTimes["admin-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerDATAImports(s, mux)
	call := func(method, path, token, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		if method == http.MethodPost {
			r.Header.Set("Content-Type", "application/json")
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/admin/imports"
	validRow := `{"email":"resident@example.test","login_identifier":"resident","display_name":"Resident","contact_category":"RESIDENT"}`
	if w := call(http.MethodPost, path, "", `{"model":"resident_account","records":[]}`); w.Code != http.StatusUnauthorized || len(s.imports) != 0 {
		t.Fatalf("anonymous import: %d %s", w.Code, w.Body.String())
	}
	invalid := `{"model":"resident_account","records":[` + validRow + `,{"email":"bad","login_identifier":"other","display_name":"Other","contact_category":"RESIDENT"}]}`
	w := call(http.MethodPost, path, "admin-session", invalid)
	if w.Code != http.StatusAccepted || !strings.Contains(w.Body.String(), `"status":"FAILED"`) || !strings.Contains(w.Body.String(), `/records/1/email`) || s.users["resident@example.test"].Email != "" {
		t.Fatalf("invalid import changed records: %d %s", w.Code, w.Body.String())
	}
	valid := `{"model":"resident_account","records":[` + validRow + `]}`
	w = call(http.MethodPost, path, "admin-session", valid)
	if w.Code != http.StatusAccepted || !strings.Contains(w.Body.String(), `"status":"SUCCEEDED"`) {
		t.Fatalf("valid import: %d %s", w.Code, w.Body.String())
	}
	var op dataImportOperation
	if err := json.Unmarshal(w.Body.Bytes(), &op); err != nil || op.OperationID == "" {
		t.Fatalf("operation: %s %v", w.Body.String(), err)
	}
	first := s.users["resident@example.test"]
	if first.ID == "" || first.PasswordHash != "" || first.Password != "" || first.ActorType != "constituent" || len(s.importedEmails) != 1 {
		t.Fatalf("imported account: %+v", first)
	}
	w = call(http.MethodPost, path, "admin-session", strings.Replace(valid, "Resident\",", "Updated\",", 1))
	if w.Code != http.StatusAccepted || s.users["resident@example.test"].ID != first.ID || s.users["resident@example.test"].DisplayName != "Updated" || len(s.importedEmails) != 1 {
		t.Fatalf("repeat import did not converge: %d %s", w.Code, w.Body.String())
	}
	if got := call(http.MethodGet, "/api/v1/operations/"+op.OperationID, "admin-session", ""); got.Code != http.StatusOK || !strings.Contains(got.Body.String(), `"operation_id"`) {
		t.Fatalf("operation read: %d %s", got.Code, got.Body.String())
	}
	if got := call(http.MethodGet, path, "admin-session", ""); got.Code != http.StatusOK || !strings.Contains(got.Body.String(), `"items"`) {
		t.Fatalf("import list: %d %s", got.Code, got.Body.String())
	}
	if len(s.audit) != 3 {
		t.Fatalf("expected one audit per accepted import, got %d", len(s.audit))
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	if len(reloaded.imports) != 3 || reloaded.users["resident@example.test"].ID != first.ID || !reloaded.importedEmails["resident@example.test"] {
		t.Fatalf("import state lost after reload: operations=%d user=%+v", len(reloaded.imports), reloaded.users["resident@example.test"])
	}
	reloadedMux := http.NewServeMux()
	registerDATAImports(reloaded, reloadedMux)
	r := httptest.NewRequest(http.MethodGet, "/api/v1/operations/"+op.OperationID, nil)
	r.Header.Set("X-Session", "admin-session")
	read := httptest.NewRecorder()
	reloadedMux.ServeHTTP(read, r)
	if read.Code != http.StatusOK {
		t.Fatalf("operation unreadable after reload: %d %s", read.Code, read.Body.String())
	}
}

func TestDATAResidentImportRejectsDuplicateAndWrongTypes(t *testing.T) {
	row := `{"email":"resident@example.test","login_identifier":"resident","display_name":"Resident","contact_category":"RESIDENT"}`
	rows, _, issue := decodeResidentImport([]byte(`{"model":"resident_account","records":[` + row + `,` + row + `]}`))
	if issue != nil {
		t.Fatalf("unexpected parse issue: %+v", issue)
	}
	if issue = validateImportedResidents(&state{users: map[string]user{}, importedEmails: map[string]bool{}}, rows); issue == nil || issue.Field != "/records/1/email" || issue.Code != "DUPLICATE" {
		t.Fatalf("duplicate rows: %+v", issue)
	}
	if _, _, issue = decodeResidentImport([]byte(`{"model":"resident_account","records":[{"email":"resident@example.test","login_identifier":"resident","display_name":"Resident","contact_category":"RESIDENT","email_opt_out":null}]}`)); issue == nil || issue.Field != "/records/0/email_opt_out" {
		t.Fatalf("null Boolean accepted: %+v", issue)
	}
	rows, _, issue = decodeResidentImport([]byte(`{"model":"resident_account","records":[` + row + `]}`))
	if issue != nil {
		t.Fatal(issue)
	}
	if issue = validateImportedResidents(&state{users: map[string]user{"resident@example.test": {Email: "resident@example.test"}}, importedEmails: map[string]bool{}}, rows); issue == nil || issue.Field != "/records/0/email" || issue.Code != "DUPLICATE" {
		t.Fatalf("existing non-imported account overwritten: %+v", issue)
	}
}
