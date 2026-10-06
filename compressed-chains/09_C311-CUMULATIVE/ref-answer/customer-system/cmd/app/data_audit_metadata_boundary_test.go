package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATARegistrationBodyErrorOrder(t *testing.T) {
	for _, raw := range []string{`{"email":"bad","display_name":"","login_identifier":"x","password":"x"}`, `{"display_name":"","email":"bad","password":"x","login_identifier":"x"}`} {
		var body map[string]json.RawMessage
		json.Unmarshal([]byte(raw), &body)
		issues := dataRegistrationIssues(raw, body)
		if len(issues) != 4 {
			t.Fatal(issues)
		}
		first := "/email"
		if strings.HasPrefix(raw, `{"display_name"`) {
			first = "/display_name"
		}
		if issues[0]["field"] != first {
			t.Fatal(issues)
		}
	}
}
func TestDATAAuditMetadataIntegrationAndImport(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["admin"] = user{ActorType: "platform_administrator", Active: true}
	s.sessions["session"] = "admin"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerDATAClients(s, mux)
	registerDATAImports(s, mux)
	call := func(path, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", path, strings.NewReader(body))
		r.Header.Set("X-Session", "session")
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		w.Header().Set("X-Request-Id", "request-causal")
		mux.ServeHTTP(w, r)
		return w
	}
	if w := call("/api/v1/admin/integration-clients/city311-records-office/revoke", ""); w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	e := s.audit[len(s.audit)-1]
	if e.Metadata["entity_type"] != "integration_client" || e.Metadata["correlation_id"] != "request-causal" || e.Object != "city311-records-office" {
		t.Fatal(e)
	}
	w := call("/api/v1/admin/imports", `{"model":"resident_account","records":[]}`)
	if w.Code != 202 {
		t.Fatal(w.Code, w.Body)
	}
	var op dataImportOperation
	json.Unmarshal(w.Body.Bytes(), &op)
	e = s.audit[len(s.audit)-1]
	if e.Object != op.OperationID || e.Metadata["entity_type"] != "operation" {
		t.Fatal(e)
	}
	var after map[string]any
	json.Unmarshal([]byte(e.Metadata["after_values"]), &after)
	if after["status"] != "SUCCEEDED" || after["model"] != "resident_account" || after["submitted_row_count"] != float64(0) {
		t.Fatal(after)
	}
}
func TestCMPRecordCommittedDomainEvents(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	m := cmpModule{ID: "m", NamespaceID: "n"}
	r := cmpRecord{ID: "r", ModuleID: "m", NamespaceID: "n", Version: 1, Values: map[string]any{"secret": "never-expose"}}
	s.records["m"] = map[string]cmpRecord{"r": r}
	cmpRecordDomainMetadataLocked(s, m, r, "CREATED")
	s.recordLocked("actor", "r", "record.created", nil)
	var created dataDomainEvent
	for _, e := range s.domainEvents {
		if e.ResourceID == "r" {
			created = e
		}
	}
	if created.Version != 1 || created.NamespaceID != "n" || created.ModuleID != "m" || created.ChangeKind != "CREATED" {
		t.Fatal(created)
	}
	raw, _ := json.Marshal(created)
	if strings.Contains(string(raw), "never-expose") {
		t.Fatal("record values leaked")
	}
	delete(s.records["m"], "r")
	cmpRecordDomainMetadataLocked(s, m, r, "DELETED")
	s.recordLocked("actor", "r", "record.deleted", nil)
	last := s.domainEvents[len(s.domainEvents)-1]
	if last.ResourceID != "r" || last.Version != 2 || last.ChangeKind != "DELETED" {
		t.Fatal(last)
	}
}
func TestDATAExportAuditReportsActualRowsAndFilter(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "50")
	s := sysTestState(t)
	s.ensureState()
	mux := http.NewServeMux()
	registerDATARequiredExports(s, mux)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city311-records-office", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	r := httptest.NewRequest("GET", "/api/v1/export/accounts?updated_since=2099-01-01T00:00:00Z", nil)
	r.Header.Set("Authorization", "Bearer "+token)
	w := httptest.NewRecorder()
	w.Header().Set("X-Request-Id", "export-causal")
	mux.ServeHTTP(w, r)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	e := s.audit[len(s.audit)-1]
	var after map[string]any
	json.Unmarshal([]byte(e.Metadata["after_values"]), &after)
	if e.Actor != "city311-records-office" || e.Metadata["entity_type"] != "export" || e.Metadata["correlation_id"] != "export-causal" || after["entity"] != "accounts" || after["row_count"] != float64(0) || after["updated_since"] != "2099-01-01T00:00:00Z" {
		t.Fatal(e, after)
	}
}
