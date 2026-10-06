package main

import (
	"encoding/csv"
	"encoding/json"
	"net/http"
	"strings"
	"testing"
)

func TestSYSExportsScopeOptOutCSVAndCausalAudit(t *testing.T) {
	s := sysMailTestState(t)
	s.users["resident"] = user{Active: true, ActorType: "constituent", Email: "resident@example.test", DisplayName: "Resident, name", PreferredLanguage: "VI", ContactCategory: "RESIDENT"}
	s.users["out"] = user{Active: true, ActorType: "constituent", Email: "out@example.test", EmailOptOut: true}
	s.audit = []auditEvent{{Actor: "admin", Object: "object", Action: "changed", Time: "2026-09-20T00:00:00Z", Metadata: map[string]string{"entity_type": "account"}}}
	mux := http.NewServeMux()
	registerSYSExportsAPI(s, mux)
	for _, path := range []string{"/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export"} {
		w := sysMailTestRequest(mux, "POST", path, "agent", "", `{}`)
		if w.Code != 403 {
			t.Fatal(w.Code)
		}
		w = sysMailTestRequest(mux, "POST", path, "admin", "", `{}`)
		if w.Code != 200 || !strings.HasSuffix(w.Body.String(), "\r\n") {
			t.Fatal(w.Code, w.Body.String())
		}
		rows, e := csv.NewReader(strings.NewReader(w.Body.String())).ReadAll()
		if e != nil || len(rows) != 2 {
			t.Fatal(rows, e)
		}
		s.mu.Lock()
		event := s.audit[len(s.audit)-1]
		s.mu.Unlock()
		var after map[string]any
		if json.Unmarshal([]byte(event.Metadata["after_values"]), &after) != nil || after["row_count"] != float64(1) || event.Actor != "admin" {
			t.Fatal(event)
		}
		if strings.Contains(path, "contact") && (rows[1][0] != "resident@example.test" || rows[1][1] != "Resident, name") {
			t.Fatal(rows)
		}
	}
}
func TestSYSIdentityReadsAuthorizationAndSecrets(t *testing.T) {
	t.Setenv("OIDC_CLIENT_SECRET", "not-for-read")
	t.Setenv("MAIL_SMTP_PASSWORD", "smtp-not-for-read")
	t.Setenv("MAIL_SMTP_ADDR", "127.0.0.1:1")
	t.Setenv("OIDC_ISSUER_URL", "")
	s := sysMailTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentityAdminReads(s, mux)
	for _, path := range []string{"/api/v1/admin/identity", "/api/v1/admin/integrations"} {
		w := sysMailTestRequest(mux, "GET", path, "agent", "", "")
		if w.Code != 403 {
			t.Fatal(w.Code)
		}
		w = sysMailTestRequest(mux, "GET", path, "admin", "", "")
		if w.Code != 200 || strings.Contains(w.Body.String(), "not-for-read") {
			t.Fatal(w.Code, w.Body.String())
		}
	}
}
