package main

import (
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"math/big"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

func signedTestIDToken(t *testing.T, key *rsa.PrivateKey, claims map[string]any) string {
	t.Helper()
	header, _ := json.Marshal(map[string]string{"alg": "RS256", "kid": "city-test", "typ": "JWT"})
	payload, _ := json.Marshal(claims)
	body := base64.RawURLEncoding.EncodeToString(header) + "." + base64.RawURLEncoding.EncodeToString(payload)
	hash := sha256.Sum256([]byte(body))
	signature, e := rsa.SignPKCS1v15(rand.Reader, key, crypto.SHA256, hash[:])
	if e != nil {
		t.Fatal(e)
	}
	return body + "." + base64.RawURLEncoding.EncodeToString(signature)
}
func TestSYSOIDCProtocolValidatesClaimsStateNonceAndPKCE(t *testing.T) {
	for _, suffix := range []string{"", "/"} {
		t.Run("issuer_suffix="+suffix, func(t *testing.T) {
			testSYSOIDCProtocol(t, suffix)
		})
	}
}

func testSYSOIDCProtocol(t *testing.T, issuerSuffix string) {
	key, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	wrongKey, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	var provider *httptest.Server
	var nonce, challenge string
	provider = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/.well-known/openid-configuration":
			jsonResponse(w, 200, map[string]any{"issuer": provider.URL + issuerSuffix, "authorization_endpoint": provider.URL + "/authorize", "token_endpoint": provider.URL + "/token", "jwks_uri": provider.URL + "/keys", "id_token_signing_alg_values_supported": []string{"RS256"}})
		case "/keys":
			jsonResponse(w, 200, map[string]any{"keys": []any{map[string]string{"kty": "RSA", "kid": "city-test", "alg": "RS256", "use": "sig", "n": base64.RawURLEncoding.EncodeToString(key.PublicKey.N.Bytes()), "e": base64.RawURLEncoding.EncodeToString(big.NewInt(int64(key.PublicKey.E)).Bytes())}}})
		case "/token":
			if e := r.ParseForm(); e != nil {
				t.Error(e)
			}
			if r.Form.Get("grant_type") != "authorization_code" || r.Form.Get("client_id") != "city-client" || r.Form.Get("client_secret") != "private-client-secret" || federationChallenge(r.Form.Get("code_verifier")) != challenge {
				t.Error("invalid authorization-code/PKCE exchange")
				http.Error(w, "invalid grant", 400)
				return
			}
			claims := map[string]any{"iss": provider.URL + issuerSuffix, "aud": "city-client", "exp": time.Now().Add(time.Minute).Unix(), "iat": time.Now().Unix(), "sub": "immutable-subject", "nonce": nonce, "email": "federated@example.test", "email_verified": true, "name": "Federated", "actor_type": "constituent", "department_codes": []string{}, "district_codes": []string{}, "roles": []string{"constituent"}}
			signer := key
			switch r.Form.Get("code") {
			case "issuer":
				claims["iss"] = "https://other.example"
			case "audience":
				claims["aud"] = "other-client"
			case "expiry":
				claims["exp"] = time.Now().Add(-time.Hour).Unix()
			case "nonce":
				claims["nonce"] = "wrong"
			case "signature":
				signer = wrongKey
			case "unverified":
				claims["email_verified"] = false
			case "missing":
				delete(claims, "district_codes")
			case "actor":
				claims["actor_type"] = "administrator"
			case "relogin":
				claims["email"] = "changed@example.test"
			}
			jsonResponse(w, 200, map[string]any{"access_token": "opaque-token", "token_type": "Bearer", "id_token": signedTestIDToken(t, signer, claims)})
		default:
			http.NotFound(w, r)
		}
	}))
	defer provider.Close()
	t.Setenv("OIDC_ISSUER_URL", provider.URL+issuerSuffix)
	t.Setenv("OIDC_CLIENT_ID", "city-client")
	t.Setenv("OIDC_CLIENT_SECRET", "private-client-secret")
	t.Setenv("SAML_METADATA_URL", provider.URL+"/metadata")
	t.Setenv("APP_BASE_URL", "http://app.example.test")
	s := sysTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentity(s, mux)
	start := func() (string, *http.Cookie) {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("GET", "/api/v1/auth/oidc/start", nil))
		if w.Code != 302 {
			t.Fatalf("start: %d %s", w.Code, w.Body.String())
		}
		u, e := url.Parse(w.Header().Get("Location"))
		if e != nil {
			t.Fatal(e)
		}
		nonce = u.Query().Get("nonce")
		challenge = u.Query().Get("code_challenge")
		if nonce == "" || challenge == "" || u.Query().Get("code_challenge_method") != "S256" || u.Query().Get("scope") != "openid profile email" {
			t.Fatal(u.String())
		}
		return u.Query().Get("state"), w.Result().Cookies()[0]
	}
	callback := func(code, state string, cookie *http.Cookie) *httptest.ResponseRecorder {
		r := httptest.NewRequest("GET", "/api/v1/auth/oidc/callback?"+url.Values{"code": {code}, "state": {state}}.Encode(), nil)
		r.AddCookie(cookie)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, code := range []string{"issuer", "audience", "expiry", "nonce", "signature", "unverified", "missing", "actor"} {
		t.Run(code, func(t *testing.T) {
			state, cookie := start()
			accounts, sessions := len(s.users), len(s.sessions)
			w := callback(code, state, cookie)
			if w.Code != 401 || len(s.users) != accounts || len(s.sessions) != sessions {
				t.Fatalf("invalid identity mutated state: %d %s", w.Code, w.Body.String())
			}
		})
	}
	state, cookie := start()
	if w := callback("valid", "wrong-state", cookie); w.Code != 401 {
		t.Fatal("state mismatch accepted")
	}
	w := callback("valid", state, cookie)
	if w.Code != 200 || strings.Contains(w.Body.String(), "link_pending") {
		t.Fatalf("valid callback: %d %s", w.Code, w.Body.String())
	}
	if len(s.users) != 1 || len(s.sessions) != 1 {
		t.Fatal("valid identity missing")
	}
	id := s.users["federated@example.test"].ID
	if w := callback("valid", state, cookie); w.Code != 401 {
		t.Fatal("flow replay accepted")
	}
	state, cookie = start()
	w = callback("relogin", state, cookie)
	if w.Code != 200 || len(s.users) != 1 || s.users["federated@example.test"].ID != id {
		t.Fatal("provider subject identity not preserved")
	}
}
