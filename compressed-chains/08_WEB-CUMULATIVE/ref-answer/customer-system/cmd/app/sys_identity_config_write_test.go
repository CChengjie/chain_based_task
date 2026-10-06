package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func identityAdminWriteState(t *testing.T) (*state, *http.ServeMux) {
	s := sysMailTestState(t)
	s.roles["admin"] = map[string]bool{"platform_administrator": true}
	s.saveLocked()
	mux := http.NewServeMux()
	registerSYSIdentityAdminReads(s, mux)
	return s, mux
}
func identityAdminWriteCall(mux *http.ServeMux, method, path, body, actor, version string) (int, map[string]any) {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	r.Header.Set("X-Session", actor)
	if version != "" {
		r.Header.Set("If-Match", version)
	}
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	var out map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &out)
	return w.Code, out
}
func TestSYSIdentityPatchVersionPersistenceAndEffectiveProvider(t *testing.T) {
	t.Setenv("OIDC_ISSUER_URL", "http://identity.example/realms/city")
	s, mux := identityAdminWriteState(t)
	_, before := identityAdminWriteCall(mux, "GET", "/api/v1/admin/identity", "", "admin", "")
	for _, version := range []string{"", `"999"`} {
		status, _ := identityAdminWriteCall(mux, "PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":false}}`, "admin", version)
		expected := 428
		if version != "" {
			expected = 409
		}
		if status != expected {
			t.Fatal(status, expected)
		}
		_, after := identityAdminWriteCall(mux, "GET", "/api/v1/admin/identity", "", "admin", "")
		a, _ := json.Marshal(after)
		b, _ := json.Marshal(before)
		if string(a) != string(b) {
			t.Fatal("invalid version mutated settings")
		}
	}
	status, after := identityAdminWriteCall(mux, "PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":false}}`, "admin", `"1"`)
	if status != 200 || after["version"] != float64(2) || after["oidc"].(map[string]any)["enabled"] != false {
		t.Fatal(status, after)
	}
	_, enabled := sysEffectiveIdentityClient(s)
	if enabled {
		t.Fatal("stored provider disable ignored")
	}
	restored := sysTestState(t)
	restored.dataPath = s.dataPath
	restored.load()
	if sysIdentityVersion(sysIdentityConfigLocked(restored)) != 2 {
		t.Fatal("identity version not durable")
	}
	if status, _ = identityAdminWriteCall(mux, "PATCH", "/api/v1/admin/identity", `{"oidc":{"client_secret":"do-not-disclose"}}`, "admin", `"2"`); status != 422 {
		t.Fatal("read-only/secret mutation accepted", status)
	}
}
func TestSYSIntegrationRotatePersistsNewCredentialRejectsOld(t *testing.T) {
	s, mux := identityAdminWriteState(t)
	for _, id := range []string{"MAIL", "IDENTITY"} {
		status, first := identityAdminWriteCall(mux, "POST", "/api/v1/admin/integrations/"+id+"/rotate", "{}", "admin", "")
		if status != 200 {
			t.Fatal(status, first)
		}
		old := first["credential"].(string)
		_, second := identityAdminWriteCall(mux, "POST", "/api/v1/admin/integrations/"+id+"/rotate", "{}", "admin", "")
		current := second["credential"].(string)
		if old == current || sysIntegrationCredentialMatchesLocked(s, id, old) || !sysIntegrationCredentialMatchesLocked(s, id, current) {
			t.Fatal("rotation failed to replace credential")
		}
		restored := sysTestState(t)
		restored.dataPath = s.dataPath
		restored.load()
		if !sysIntegrationCredentialMatchesLocked(restored, id, current) {
			t.Fatal("rotation not durable")
		}
		for _, endpoint := range []string{"/api/v1/admin/integrations", "/api/v1/admin/integrations/" + id} {
			_, projection := identityAdminWriteCall(mux, "GET", endpoint, "", "admin", "")
			raw, _ := json.Marshal(projection)
			if strings.Contains(string(raw), current) || strings.Contains(string(raw), old) || strings.Contains(string(raw), "credential_hash") {
				t.Fatal("read disclosed credential")
			}
		}
	}
	if status, _ := identityAdminWriteCall(mux, "POST", "/api/v1/admin/integrations/UNKNOWN/rotate", "{}", "admin", ""); status != 404 {
		t.Fatal(status)
	}
	for _, actor := range []string{"resident", ""} {
		expected := 403
		if actor == "" {
			expected = 401
		}
		for _, path := range []string{"/api/v1/admin/identity", "/api/v1/admin/integrations/MAIL/rotate"} {
			if status, _ := identityAdminWriteCall(mux, "POST", path, "{}", actor, ""); status != expected {
				t.Fatal(actor, path, status)
			}
		}
	}
}
func TestSYSAccountLinkUnknownUsedExpiredAndDeclined(t *testing.T) {
	s := sysMailTestState(t)
	mux := http.NewServeMux()
	registerSYSAccountLink(s, mux)
	initial := len(s.sessions)
	for _, action := range []string{"confirm", "decline"} {
		status, body := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/"+action, `{"link_token":"unknown"}`, "", "")
		if status != 422 || body["error"] != "VALIDATION_ERROR" || body["retryable"] != false {
			t.Fatal(status, body)
		}
		fields := body["errors"].([]any)
		entry := fields[0].(map[string]any)
		if entry["field"] != "/link_token" || entry["code"] != "INVALID_VALUE" {
			t.Fatal(body)
		}
	}
	token, err := s.issueVerifiedSYSAccountLinkLocked("resident", "oidc", "verified-subject")
	if err != nil {
		t.Fatal(err)
	}
	var expired sysPendingAccountLink
	_ = json.Unmarshal([]byte(s.values[sysAccountLinkKey(token)]), &expired)
	expired.IssuedAt = time.Now().Add(-15 * time.Minute)
	raw, _ := json.Marshal(expired)
	s.values[sysAccountLinkKey(token)] = string(raw)
	if status, _ := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/confirm", `{"link_token":"`+token+`"}`, "", ""); status != 422 {
		t.Fatal(status)
	}
	token, _ = s.issueVerifiedSYSAccountLinkLocked("resident", "oidc", "verified-subject")
	if status, _ := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/decline", `{"link_token":"`+token+`"}`, "", ""); status != 200 {
		t.Fatal(status)
	}
	if status, _ := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/confirm", `{"link_token":"`+token+`"}`, "", ""); status != 422 || len(s.sessions) != initial {
		t.Fatal("declined token reused", status)
	}
	token, _ = s.issueVerifiedSYSAccountLinkLocked("resident", "oidc", "verified-subject")
	status, body := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/confirm", `{"link_token":"`+token+`"}`, "", "")
	if status != 200 || body["actor_id"] == nil || len(s.sessions) != initial+1 {
		t.Fatal(status, body)
	}
	if status, _ := identityAdminWriteCall(mux, "POST", "/api/v1/auth/account-link/confirm", `{"link_token":"`+token+`"}`, "", ""); status != 422 {
		t.Fatal("used token accepted", status)
	}
}

func TestSYSIdentityAndRotationFailedCommitPreservesState(t *testing.T) {
	s, mux := identityAdminWriteState(t)
	status, first := identityAdminWriteCall(mux, "POST", "/api/v1/admin/integrations/MAIL/rotate", "{}", "admin", "")
	if status != 200 {
		t.Fatal(status)
	}
	credential := first["credential"].(string)
	blocked := filepath.Join(t.TempDir(), "file")
	if err := os.WriteFile(blocked, []byte("blocked"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = blocked
	status, _ = identityAdminWriteCall(mux, "PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":true}}`, "admin", `"1"`)
	if status != 503 || sysIdentityVersion(sysIdentityConfigLocked(s)) != 1 {
		t.Fatal("failed identity commit mutated version", status)
	}
	status, _ = identityAdminWriteCall(mux, "POST", "/api/v1/admin/integrations/MAIL/rotate", "{}", "admin", "")
	if status != 503 || !sysIntegrationCredentialMatchesLocked(s, "MAIL", credential) || sysIntegrationRotationLocked(s, "MAIL").Version != 1 {
		t.Fatal("failed rotation superseded credential", status)
	}
}
func TestSYSAccountLinkFailedCommitPreservesTokenWithoutSession(t *testing.T) {
	s := sysMailTestState(t)
	token, err := s.issueVerifiedSYSAccountLinkLocked("resident", "oidc", "verified-subject")
	if err != nil {
		t.Fatal(err)
	}
	sessions := len(s.sessions)
	blocked := filepath.Join(t.TempDir(), "file")
	if err = os.WriteFile(blocked, []byte("blocked"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = blocked
	mux := http.NewServeMux()
	registerSYSAccountLink(s, mux)
	request := httptest.NewRequest("POST", "/api/v1/auth/account-link/confirm", strings.NewReader(`{"link_token":"`+token+`"}`))
	response := httptest.NewRecorder()
	mux.ServeHTTP(response, request)
	if response.Code != 503 || len(response.Result().Cookies()) != 0 || len(s.sessions) != sessions || s.values[sysAccountLinkKey(token)] == "" {
		t.Fatal("failed confirmation consumed token or issued session", response.Code)
	}
}
