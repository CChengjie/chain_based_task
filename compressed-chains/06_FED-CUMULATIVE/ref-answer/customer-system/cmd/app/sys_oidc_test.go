package main

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"github.com/golang-jwt/jwt/v5"
	"math/big"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"net/url"
	"strings"
	"sync"
	"testing"
	"time"
)

type sysOIDCTestHarness struct {
	s             *state
	app, provider *httptest.Server
	key           *rsa.PrivateKey
	mu            sync.Mutex
	codes         map[string]url.Values
	mutate        func(jwt.MapClaims)
	badSignature  bool
	tokens        int
}

func newSYSOIDCTestHarness(t *testing.T) *sysOIDCTestHarness {
	t.Helper()
	key, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	h := &sysOIDCTestHarness{s: sysTestState(t), key: key, codes: map[string]url.Values{}}
	h.provider = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/.well-known/openid-configuration":
			jsonResponse(w, 200, map[string]string{"issuer": h.provider.URL, "authorization_endpoint": h.provider.URL + "/authorize", "token_endpoint": h.provider.URL + "/token", "jwks_uri": h.provider.URL + "/jwks"})
		case "/jwks":
			jsonResponse(w, 200, map[string]any{"keys": []map[string]string{{"kid": "owned-key", "kty": "RSA", "use": "sig", "n": base64.RawURLEncoding.EncodeToString(key.PublicKey.N.Bytes()), "e": base64.RawURLEncoding.EncodeToString(big.NewInt(int64(key.PublicKey.E)).Bytes())}}})
		case "/authorize":
			params := r.URL.Query()
			if params.Get("response_type") != "code" || params.Get("code_challenge_method") != "S256" || params.Get("code_challenge") == "" || params.Get("nonce") == "" || params.Get("scope") != "openid profile email" {
				t.Error("incomplete real authorization request")
				w.WriteHeader(400)
				return
			}
			h.mu.Lock()
			code := fmt.Sprint(len(h.codes) + h.tokens + 1)
			h.codes[code] = params
			h.mu.Unlock()
			callback, _ := url.Parse(params.Get("redirect_uri"))
			callback.RawQuery = url.Values{"state": {params.Get("state")}, "code": {code}}.Encode()
			http.Redirect(w, r, callback.String(), 302)
		case "/token":
			r.ParseForm()
			h.mu.Lock()
			params, ok := h.codes[r.Form.Get("code")]
			delete(h.codes, r.Form.Get("code"))
			h.tokens++
			h.mu.Unlock()
			challenge := sha256.Sum256([]byte(r.Form.Get("code_verifier")))
			if !ok || base64.RawURLEncoding.EncodeToString(challenge[:]) != params.Get("code_challenge") || r.Form.Get("grant_type") != "authorization_code" || r.Form.Get("client_id") != "owned-client" || r.Form.Get("client_secret") != "owned-secret" || r.Form.Get("redirect_uri") != params.Get("redirect_uri") {
				t.Error("code/PKCE/client binding failed")
				w.WriteHeader(400)
				return
			}
			claims := jwt.MapClaims{"iss": h.provider.URL, "aud": "owned-client", "iat": time.Now().Unix(), "exp": time.Now().Add(5 * time.Minute).Unix(), "nonce": params.Get("nonce"), "sub": "immutable-provider-account", "email": "agent@city.example", "email_verified": true, "name": "Real signed staff", "actor_type": "staff", "department_codes": []string{"SANITATION"}, "district_codes": []string{"SOUTH"}, "roles": []string{"service_agent"}}
			if h.mutate != nil {
				h.mutate(claims)
			}
			token := jwt.NewWithClaims(jwt.SigningMethodRS256, claims)
			token.Header["kid"] = "owned-key"
			signing := key
			if h.badSignature {
				signing, _ = rsa.GenerateKey(rand.Reader, 2048)
			}
			signed, e := token.SignedString(signing)
			if e != nil {
				t.Error(e)
				w.WriteHeader(500)
				return
			}
			jsonResponse(w, 200, map[string]string{"id_token": signed, "token_type": "Bearer"})
		default:
			w.WriteHeader(404)
		}
	}))
	t.Setenv("OIDC_ISSUER_URL", h.provider.URL)
	t.Setenv("OIDC_CLIENT_ID", "owned-client")
	t.Setenv("OIDC_CLIENT_SECRET", "owned-secret")
	mux := http.NewServeMux()
	registerSYSOIDC(h.s, mux)
	registerSYSSession(h.s, mux)
	registerSYSProfile(h.s, mux)
	registerSYSAccountLink(h.s, mux)
	registerFED(h.s, mux)
	h.app = httptest.NewServer(dataRequestSecurity(h.s, requestID(mux)))
	t.Setenv("APP_BASE_URL", h.app.URL)
	t.Cleanup(h.app.Close)
	t.Cleanup(h.provider.Close)
	return h
}
func (h *sysOIDCTestHarness) browser() *http.Client {
	jar, _ := cookiejar.New(nil)
	return &http.Client{Jar: jar, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
}
func (h *sysOIDCTestHarness) login(t *testing.T, client *http.Client) (int, map[string]any, string) {
	t.Helper()
	start, e := client.Get(h.app.URL + "/api/v1/auth/oidc/start")
	if e != nil {
		t.Fatal(e)
	}
	start.Body.Close()
	if start.StatusCode != 302 {
		t.Fatalf("real start failed: %d", start.StatusCode)
	}
	auth, e := client.Get(start.Header.Get("Location"))
	if e != nil {
		t.Fatal(e)
	}
	auth.Body.Close()
	if auth.StatusCode != 302 {
		t.Fatal("real provider authorization failed", auth.StatusCode)
	}
	callback := auth.Header.Get("Location")
	response, e := client.Get(callback)
	if e != nil {
		t.Fatal(e)
	}
	defer response.Body.Close()
	var body map[string]any
	json.NewDecoder(response.Body).Decode(&body)
	return response.StatusCode, body, callback
}
func TestOIDCRealCodePKCESignedSubjectIdentityAndIndependentSessions(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	one, two := h.browser(), h.browser()
	status, first, _ := h.login(t, one)
	if status != 200 || first["actor_id"] == nil {
		t.Fatal(status, first)
	}
	status, second, callback := h.login(t, two)
	if status != 200 || second["actor_id"] != first["actor_id"] || len(h.s.users) != 1 {
		t.Fatal("provider/subject identity unstable")
	}
	response, e := two.Get(callback)
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 401 {
		t.Fatal("callback replay succeeded")
	}
	req, _ := http.NewRequest("DELETE", h.app.URL+"/api/v1/session", nil)
	req.Header.Set("X-CSRF-Token", first["csrf_token"].(string))
	response, e = one.Do(req)
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 200 {
		t.Fatal("signout failed")
	}
	response, e = one.Get(h.app.URL + "/api/v1/account/profile")
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 401 {
		t.Fatal("old session retained")
	}
	response, e = two.Get(h.app.URL + "/api/v1/account/profile")
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 200 {
		t.Fatal("independent session revoked")
	}
}
func TestOIDCInvalidSignedClaimsNeverLocateCreateOrIssueSession(t *testing.T) {
	for _, kind := range []string{"signature", "issuer", "audience", "expiry", "nonce", "unverified", "actor_type", "role", "sub", "email", "name", "department_codes", "district_codes", "roles"} {
		t.Run(kind, func(t *testing.T) {
			h := newSYSOIDCTestHarness(t)
			h.badSignature = kind == "signature"
			h.mutate = func(c jwt.MapClaims) {
				switch kind {
				case "issuer":
					c["iss"] = "http://wrong.example"
				case "audience":
					c["aud"] = "wrong-client"
				case "expiry":
					c["exp"] = time.Now().Add(-time.Minute).Unix()
				case "nonce":
					c["nonce"] = "wrong-nonce"
				case "unverified":
					c["email_verified"] = false
				case "actor_type":
					c["actor_type"] = "platform_administrator"
				case "role":
					c["roles"] = []string{"unknown-admin"}
				case "sub", "email", "name", "department_codes", "district_codes", "roles":
					delete(c, kind)
				}
			}
			client := h.browser()
			status, _, _ := h.login(t, client)
			if status != 401 || len(h.s.users) != 0 || len(h.s.sessions) != 0 {
				t.Fatal("invalid signed identity mutated account/session", status)
			}
		})
	}
}
func TestOIDCConstituentIgnoresStaffRoleAndScopes(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.mutate = func(c jwt.MapClaims) {
		c["actor_type"] = "constituent"
		c["roles"] = []string{"platform_administrator"}
	}
	status, body, _ := h.login(t, h.browser())
	if status != 200 {
		t.Fatal(status)
	}
	roles := body["application_roles"].([]any)
	if len(roles) != 1 || roles[0] != "constituent" || len(body["department_codes"].([]any)) != 0 || len(body["district_codes"].([]any)) != 0 {
		t.Fatal("constituent inherited authority")
	}
}
func TestOIDCStateAndBrowserBindingAndGenuineProviderOutage(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	client := h.browser()
	start, e := client.Get(h.app.URL + "/api/v1/auth/oidc/start")
	if e != nil {
		t.Fatal(e)
	}
	start.Body.Close()
	auth, e := client.Get(start.Header.Get("Location"))
	if e != nil {
		t.Fatal(e)
	}
	auth.Body.Close()
	callback := auth.Header.Get("Location")
	stranger := h.browser()
	response, e := stranger.Get(callback)
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 401 || h.tokens != 0 || len(h.s.users) != 0 {
		t.Fatal("unbound browser consumed authorization")
	}
	h.provider.Close()
	response, e = client.Get(h.app.URL + "/api/v1/auth/oidc/start")
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 503 || len(h.s.users) != 0 || len(h.s.sessions) != 0 {
		t.Fatal("genuine outage mutated accounts", response.StatusCode)
	}
}
func TestUnverifiedRawFederationJSONCannotGrantAdministrator(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	body := `{"sub":"attacker","email":"attacker@example.test","email_verified":true,"name":"Attacker","actor_type":"staff","department_codes":["SANITATION"],"district_codes":["SOUTH"],"roles":["platform_administrator"],"signature":"valid"}`
	req, _ := http.NewRequest("POST", h.app.URL+"/api/v1/auth/federation/login", strings.NewReader(body))
	response, e := h.browser().Do(req)
	if e != nil {
		t.Fatal(e)
	}
	response.Body.Close()
	if response.StatusCode != 401 || len(h.s.users) != 0 || len(h.s.sessions) != 0 {
		t.Fatal("raw claims granted authority")
	}
}

func TestOIDCVerifiedSameEmailRequiresExplicitSingleUseLink(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.s.users["local-authority"] = user{ID: "local-authority", Email: "agent@city.example", LoginIdentifier: "owned.local", Active: true, ActorType: "staff", DepartmentCodes: []string{"LOCAL"}, DistrictCodes: []string{"NORTH"}}
	h.s.roles["local-authority"] = map[string]bool{"supervisor": true}
	client := h.browser()
	status, body, _ := h.login(t, client)
	if status != 200 || body["link_pending"] != true || len(h.s.users) != 1 || len(h.s.sessions) != 0 {
		t.Fatal("verified email bypassed explicit link", status, body)
	}
	post := func(action, token string) int {
		req, _ := http.NewRequest("POST", h.app.URL+"/api/v1/auth/account-link/"+action, strings.NewReader(`{"link_token":"`+token+`"}`))
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Origin", h.app.URL)
		for _, cookie := range client.Jar.Cookies(req.URL) {
			if cookie.Name == "city311_session" {
				req.Header.Set("X-CSRF-Token", sessionCSRF(cookie.Value))
			}
		}
		response, e := client.Do(req)
		if e != nil {
			t.Fatal(e)
		}
		defer response.Body.Close()
		return response.StatusCode
	}
	token := body["link_token"].(string)
	if post("decline", token) != 200 || post("confirm", token) != 422 {
		t.Fatal("declined link remained reusable")
	}
	status, body, _ = h.login(t, client)
	if status != 200 || body["link_pending"] != true {
		t.Fatal("decline created binding")
	}
	token = body["link_token"].(string)
	if post("confirm", token) != 200 || post("confirm", token) != 422 {
		t.Fatal("confirmation not single-use")
	}
	status, body, _ = h.login(t, h.browser())
	if status != 200 || body["actor_id"] != "local-authority" || len(h.s.users) != 1 {
		t.Fatal("linked provider subject lost local identity", status, body)
	}
	if !h.s.roles["local-authority"]["supervisor"] || h.s.roles["local-authority"]["service_agent"] {
		t.Fatal("explicit link changed local authority")
	}
}

func TestOIDCConstituentCannotLinkToStaffAuthority(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.s.users["staff"] = user{ID: "staff", Email: "agent@city.example", Active: true, ActorType: "staff"}
	h.s.roles["staff"] = map[string]bool{"platform_administrator": true}
	h.mutate = func(claims jwt.MapClaims) { claims["actor_type"] = "constituent" }
	status, _, _ := h.login(t, h.browser())
	if status != 401 || len(h.s.users) != 1 || len(h.s.sessions) != 0 || !h.s.roles["staff"]["platform_administrator"] {
		t.Fatal("cross-actor identity changed account authority", status)
	}
	for key := range h.s.values {
		if strings.HasPrefix(key, "sys.account_link.") {
			t.Fatal("cross-actor link token issued")
		}
	}
}

func TestOIDCExistingSubjectUpdatesVerifiedProfileWithoutChangingActor(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	firstClient := h.browser()
	status, first, _ := h.login(t, firstClient)
	if status != 200 {
		t.Fatal(status)
	}
	actor := h.s.values["sys.federated_identity."+dataEventIdentityKey("oidc", "immutable-provider-account")]
	initial := h.s.users[actor]
	h.mutate = func(claims jwt.MapClaims) {
		claims["email"] = "changed@city.example"
		claims["name"] = "Updated signed display"
	}
	status, second, _ := h.login(t, h.browser())
	current := h.s.users[actor]
	if status != 200 || second["actor_id"] != first["actor_id"] || current.ID != initial.ID || len(h.s.users) != 1 || current.Email != "changed@city.example" || current.DisplayName != "Updated signed display" || current.UpdatedAt == "" {
		t.Fatal("subject update lost identity/profile", status, second, current)
	}
	response, e := firstClient.Get(h.app.URL + "/api/v1/auth/profile")
	if e != nil {
		t.Fatal(e)
	}
	defer response.Body.Close()
	var profile map[string]any
	json.NewDecoder(response.Body).Decode(&profile)
	if response.StatusCode != 200 || profile["sub"] != "immutable-provider-account" || profile["email"] != current.Email || profile["name"] != current.DisplayName {
		t.Fatal("existing session did not observe latest verified profile", profile)
	}
}
func TestOIDCExistingSubjectEmailCollisionRejectsWithoutMutation(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	status, _, _ := h.login(t, h.browser())
	if status != 200 {
		t.Fatal(status)
	}
	actor := h.s.values["sys.federated_identity."+dataEventIdentityKey("oidc", "immutable-provider-account")]
	before, _ := json.Marshal(h.s.users)
	sessions := len(h.s.sessions)
	roles, _ := json.Marshal(h.s.roles)
	h.s.users["other"] = user{ID: "other-immutable", Email: "owned@city.example", Active: true, ActorType: "staff"}
	before, _ = json.Marshal(h.s.users)
	h.mutate = func(claims jwt.MapClaims) {
		claims["email"] = "OWNED@city.example"
		claims["name"] = "Should not persist"
	}
	status, _, _ = h.login(t, h.browser())
	after, _ := json.Marshal(h.s.users)
	afterRoles, _ := json.Marshal(h.s.roles)
	if status != 401 || string(before) != string(after) || string(roles) != string(afterRoles) || len(h.s.sessions) != sessions || h.s.users[actor].Email != "agent@city.example" {
		t.Fatal("verified email collision mutated or merged accounts", status)
	}
}
func TestOIDCLinkedSubjectProfileUpdatePreservesLocalAuthority(t *testing.T) {
	h := newSYSOIDCTestHarness(t)
	h.s.users["local"] = user{ID: "local-id", Email: "agent@city.example", DisplayName: "Original", PasswordHash: "local-password-hash", LoginIdentifier: "local-login", Active: true, ActorType: "staff", DepartmentCodes: []string{"LOCAL"}, DistrictCodes: []string{"NORTH"}}
	h.s.roles["local"] = map[string]bool{"supervisor": true}
	h.s.values["sys.federated_identity."+dataEventIdentityKey("oidc", "immutable-provider-account")] = "local"
	h.s.values["sys.federated_local."+dataEventIdentityKey("oidc", "immutable-provider-account")] = "true"
	h.mutate = func(claims jwt.MapClaims) {
		claims["email"] = "updated-local@city.example"
		claims["name"] = "Updated provider name"
	}
	status, body, _ := h.login(t, h.browser())
	account := h.s.users["local"]
	if status != 200 || body["actor_id"] != "local-id" || account.ID != "local-id" || account.Email != "updated-local@city.example" || account.DisplayName != "Updated provider name" || account.PasswordHash != "local-password-hash" || account.LoginIdentifier != "local-login" || !h.s.roles["local"]["supervisor"] || h.s.roles["local"]["service_agent"] || strings.Join(account.DepartmentCodes, ",") != "LOCAL" || strings.Join(account.DistrictCodes, ",") != "NORTH" {
		t.Fatal("profile update replaced local identity or authority", status, body)
	}
}
