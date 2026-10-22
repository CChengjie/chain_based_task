package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestSYSFederatedClaimsRejectMissingOrInvalidBeforeAccountChanges(t *testing.T) {
	valid := federatedIdentity{Provider: "oidc", Subject: "subject", Email: "one@example.test", Name: "One", ActorType: "staff", Departments: []string{"STREETS"}, Districts: []string{"NORTH"}, Roles: []string{"service_agent"}}
	if err := validateFederatedIdentity(valid); err != nil {
		t.Fatal(err)
	}
	for _, change := range []func(*federatedIdentity){func(v *federatedIdentity) { v.Subject = "" }, func(v *federatedIdentity) { v.Email = "bad" }, func(v *federatedIdentity) { v.ActorType = "admin" }, func(v *federatedIdentity) { v.Roles = []string{"root"} }, func(v *federatedIdentity) { v.Departments = nil }} {
		v := valid
		change(&v)
		if validateFederatedIdentity(v) == nil {
			t.Fatalf("invalid identity accepted: %+v", v)
		}
	}
}
func TestSYSAccountLinkSingleUseDeclineAndExpiry(t *testing.T) {
	s := contentTestState(t)
	s.users["same@example.test"] = user{ID: "immutable", Email: "same@example.test", DisplayName: "Same", Active: true, ActorType: "constituent", Roles: []string{"constituent"}, PreferredLanguage: "EN"}
	v := federatedIdentity{Provider: "oidc", Subject: "stable-subject", Email: "same@example.test", Name: "Federated name", ActorType: "constituent", Roles: []string{"constituent"}}
	call := func(decline bool, token string) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		r := httptest.NewRequest("POST", "/api/v1/auth/account-link/confirm", strings.NewReader(`{"link_token":"`+token+`"}`))
		s.handleAccountLink(w, r, decline)
		return w
	}
	issue := func() string {
		w := httptest.NewRecorder()
		s.completeFederatedIdentity(w, httptest.NewRequest("GET", "/", nil), v)
		if w.Code != 200 {
			t.Fatal(w.Body.String())
		}
		var b map[string]any
		json.Unmarshal(w.Body.Bytes(), &b)
		if b["link_pending"] != true {
			t.Fatal(b)
		}
		if len(w.Result().Cookies()) != 0 {
			t.Fatal("pending link established session")
		}
		return b["link_token"].(string)
	}
	token := issue()
	if w := call(true, token); w.Code != 200 {
		t.Fatal(w.Body.String())
	}
	if w := call(false, token); w.Code != 422 {
		t.Fatal("declined token reused")
	}
	token = issue()
	s.mu.Lock()
	var pending pendingIdentityLink
	key := identityLinkKey(token)
	json.Unmarshal([]byte(s.values[key]), &pending)
	pending.ExpiresAt = time.Now().Add(-time.Second)
	saveIdentityValueLocked(s, key, pending)
	s.mu.Unlock()
	if w := call(false, token); w.Code != 422 {
		t.Fatal("expired token accepted")
	}
	token = issue()
	w := call(false, token)
	if w.Code != 200 || !strings.Contains(w.Body.String(), `"actor_id":"immutable"`) {
		t.Fatal(w.Body.String())
	}
	if w := call(false, token); w.Code != 422 {
		t.Fatal("confirmed token reused")
	}
	if len(s.users) != 2 {
		t.Fatal("link duplicated accounts")
	}
	w = httptest.NewRecorder()
	s.completeFederatedIdentity(w, httptest.NewRequest("GET", "/", nil), v)
	if strings.Contains(w.Body.String(), "link_pending") {
		t.Fatal("existing subject not located")
	}
}
func TestSYSIdentityAdministrationIsVersionedAndRedactsSecrets(t *testing.T) {
	t.Setenv("OIDC_ISSUER_URL", "https://identity.city.example/realms/city311")
	t.Setenv("OIDC_CLIENT_ID", "client")
	t.Setenv("OIDC_CLIENT_SECRET", "private-identity-secret")
	t.Setenv("SAML_METADATA_URL", "https://identity.city.example/metadata")
	t.Setenv("SAML_ENTITY_ID", "entity")
	s := contentTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentity(s, mux)
	call := func(method, path, body, version string, admin bool) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		if admin {
			r.Header.Set("X-Session", "admin-session")
		}
		if version != "" {
			r.Header.Set("If-Match", version)
		}
		mux.ServeHTTP(w, r)
		return w
	}
	if w := call("GET", "/api/v1/admin/identity", "", "", false); w.Code != 401 {
		t.Fatal(w.Code)
	}
	w := call("GET", "/api/v1/admin/identity", "", "", true)
	if w.Code != 200 || strings.Contains(w.Body.String(), "private-identity-secret") {
		t.Fatal(w.Body.String())
	}
	if w := call("PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":false}}`, "", true); w.Code != 428 {
		t.Fatal(w.Code)
	}
	if w := call("PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":false}}`, `"1"`, true); w.Code != 200 {
		t.Fatal(w.Body.String())
	}
	if w := call("PATCH", "/api/v1/admin/identity", `{"oidc":{"enabled":true}}`, `"1"`, true); w.Code != 409 {
		t.Fatal(w.Code)
	}
	if w := call("PATCH", "/api/v1/admin/identity", `{"oidc":{"issuer_url":"https://outside.example/issuer"}}`, `"2"`, true); w.Code != 422 {
		t.Fatal("identity destination escaped City boundary")
	}
	if w := call("GET", "/api/v1/auth/oidc/start", "", "", false); w.Code != 503 {
		t.Fatal("disabled identity used")
	}
}

func TestSYSIdentityLinkSurvivesRestartAndDoesNotExposeSecrets(t *testing.T) {
	s := contentTestState(t)
	s.users["resident@example.test"] = user{ID: "resident-id", Email: "resident@example.test", DisplayName: "Resident", ActorType: "constituent", Roles: []string{"constituent"}, Active: true}
	v := federatedIdentity{Provider: "oidc", Subject: "resident-subject", Email: "resident@example.test", Name: "Resident", ActorType: "constituent", Roles: []string{"constituent"}}
	w := httptest.NewRecorder()
	s.completeFederatedIdentity(w, httptest.NewRequest("GET", "/", nil), v)
	var issued map[string]any
	json.Unmarshal(w.Body.Bytes(), &issued)
	token := issued["link_token"].(string)
	restored := sysTestState(t)
	restored.dataPath = s.dataPath
	restored.load()
	w = httptest.NewRecorder()
	restored.handleAccountLink(w, httptest.NewRequest("POST", "/api/v1/auth/account-link/confirm", strings.NewReader(`{"link_token":"`+token+`"}`)), false)
	if w.Code != 200 || strings.Contains(w.Body.String(), token) {
		t.Fatal(w.Body.String())
	}
	data, _ := json.Marshal(restored.audit)
	if strings.Contains(string(data), token) || strings.Contains(string(data), "resident-subject") {
		t.Fatal("secret identity material reached audit")
	}
	if restored.values[identityBindingKey("oidc", "resident-subject")] != "resident@example.test" {
		t.Fatal("link not persisted")
	}
}
func TestSYSIdentityRoleMappingIsEffectiveAndAuditRedacted(t *testing.T) {
	s := contentTestState(t)
	c := s.identityConfigurationLocked()
	c.RoleMappings["service_agent"] = "supervisor"
	saveIdentityValueLocked(s, "identity/configuration", c)
	v := federatedIdentity{Provider: "oidc", Subject: "staff-subject", Email: "staff@example.test", Name: "Staff", ActorType: "staff", Roles: []string{"service_agent"}, Departments: []string{"STREETS"}, Districts: []string{"NORTH"}}
	w := httptest.NewRecorder()
	s.completeFederatedIdentity(w, httptest.NewRequest("GET", "/", nil), v)
	if w.Code != 200 || len(s.users[v.Email].Roles) != 1 || s.users[v.Email].Roles[0] != "supervisor" {
		t.Fatal(w.Body.String())
	}
	v.Subject = "constituent-subject"
	v.Email = "constituent@example.test"
	v.ActorType = "constituent"
	v.Roles = []string{"platform_administrator"}
	w = httptest.NewRecorder()
	s.completeFederatedIdentity(w, httptest.NewRequest("GET", "/", nil), v)
	if strings.Contains(w.Body.String(), "platform_administrator") {
		t.Fatal("federated constituent gained staff authority")
	}
}

func TestSYSIdentityHTTPClientBlocksExternalRequestsAndRedirects(t *testing.T) {
	hits := 0
	outside := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { hits++; w.WriteHeader(200) }))
	defer outside.Close()
	city := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { http.Redirect(w, r, outside.URL, http.StatusFound) }))
	defer city.Close()
	client := sysIdentityHTTPClient(sysIdentityConfiguration{OIDC: sysOIDCConfiguration{IssuerURL: city.URL}})
	if response, err := client.Get(outside.URL); err == nil {
		response.Body.Close()
		t.Fatal("direct external endpoint accepted")
	}
	if response, err := client.Get(city.URL); err == nil {
		response.Body.Close()
		t.Fatal("external redirect accepted")
	}
	if hits != 0 {
		t.Fatal("external connection attempted")
	}
}
func TestSYSIdentityIntegrationRotationIsOneTimeAndUsed(t *testing.T) {
	t.Setenv("OIDC_ISSUER_URL", "http://127.0.0.1:1/identity")
	t.Setenv("SAML_METADATA_URL", "http://127.0.0.1:1/metadata")
	t.Setenv("OIDC_CLIENT_SECRET", "old-private-value")
	s := contentTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentity(s, mux)
	call := func(method, path string) *httptest.ResponseRecorder {
		w := httptest.NewRecorder()
		r := httptest.NewRequest(method, path, nil)
		r.Header.Set("If-Match", `"1"`)
		r.Header.Set("X-Session", "admin-session")
		mux.ServeHTTP(w, r)
		return w
	}
	for _, id := range []string{"mail", "identity"} {
		w := call("POST", "/api/v1/admin/integrations/"+id+"/rotate")
		if w.Code != 200 {
			t.Fatal(w.Body.String())
		}
		var result map[string]any
		json.Unmarshal(w.Body.Bytes(), &result)
		secret := result["credential"].(string)
		if secret == "" || secret == "old-private-value" {
			t.Fatal("credential not rotated")
		}
		if id == "mail" && s.values["mail/credential"] != secret {
			t.Fatal("SMTP credential not replaced")
		}
		if id == "identity" && s.identityConfigurationLocked().OIDC.ClientSecret != secret {
			t.Fatal("OIDC exchange credential not replaced")
		}
		for _, path := range []string{"/api/v1/admin/identity", "/api/v1/admin/integrations/" + id} {
			read := call("GET", path)
			if read.Code != 200 || strings.Contains(read.Body.String(), secret) {
				t.Fatal("later read disclosed secret: " + read.Body.String())
			}
		}
		audit, _ := json.Marshal(s.audit)
		if strings.Contains(string(audit), secret) {
			t.Fatal("rotated credential leaked in audit")
		}
	}
}
