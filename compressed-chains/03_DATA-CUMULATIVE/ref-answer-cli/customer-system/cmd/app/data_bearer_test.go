package main

import (
	"crypto/rand"
	"crypto/rsa"
	"encoding/base64"
	"encoding/json"
	"math/big"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDataBearerTrustAndScope(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	wrong, _ := rsa.GenerateKey(rand.Reader, 2048)
	var issuer *httptest.Server
	issuer = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/.well-known/openid-configuration" {
			jsonResponse(w, 200, object{"issuer": issuer.URL, "jwks_uri": issuer.URL + "/keys", "id_token_signing_alg_values_supported": []string{"RS256"}})
		} else {
			jsonResponse(w, 200, object{"keys": []object{{"kty": "RSA", "kid": "city-test", "alg": "RS256", "use": "sig", "n": base64.RawURLEncoding.EncodeToString(key.PublicKey.N.Bytes()), "e": base64.RawURLEncoding.EncodeToString(big.NewInt(int64(key.PublicKey.E)).Bytes())}}})
		}
	}))
	defer issuer.Close()
	t.Setenv("OIDC_ISSUER_URL", issuer.URL)
	t.Setenv("OAUTH_AUDIENCE", "city-audience")
	for _, tc := range []struct {
		name string
		want int
		code string
	}{{"valid", 200, ""}, {"issuer", 401, "INVALID_TOKEN"}, {"audience", 401, "INVALID_TOKEN"}, {"expiry", 401, "INVALID_TOKEN"}, {"signature", 401, "INVALID_TOKEN"}, {"scope", 403, "INSUFFICIENT_SCOPE"}, {"unknown", 401, "INVALID_CLIENT"}, {"revoked", 401, "INVALID_CLIENT"}, {"expired_revoked", 401, "INVALID_TOKEN"}, {"register_scope", 403, "INSUFFICIENT_SCOPE"}} {
		t.Run(tc.name, func(t *testing.T) {
			s := dataTestState()
			claims := object{"iss": issuer.URL, "aud": "city-audience", "exp": time.Now().Add(time.Minute).Unix(), "iat": time.Now().Unix(), "sub": "service-account", "azp": "city311-records-office", "scope": "crm.export"}
			signer := key
			switch tc.name {
			case "issuer":
				claims["iss"] = "https://other.example"
			case "audience":
				claims["aud"] = "other"
			case "expiry", "expired_revoked":
				claims["exp"] = time.Now().Add(-time.Second).Unix()
			case "signature":
				signer = wrong
			case "scope":
				claims["scope"] = "workflow.execute"
			case "unknown":
				claims["azp"] = "unknown"
			case "register_scope":
				s.data.Clients["city311-records-office"]["scopes"] = []string{}
			}
			if tc.name == "revoked" || tc.name == "expired_revoked" {
				s.data.Clients["city311-records-office"]["active"] = false
			}
			token := signedTestIDToken(t, signer, claims)
			r := httptest.NewRequest("GET", "/api/v1/export/accounts", nil)
			r.Header.Set("Authorization", "Bearer "+token)
			w := httptest.NewRecorder()
			_, ok := s.bearer(w, r)
			if ok {
				w.WriteHeader(200)
			}
			if w.Code != tc.want {
				t.Fatalf("status %d", w.Code)
			}
			if !ok {
				var body object
				_ = json.Unmarshal(w.Body.Bytes(), &body)
				if body["error"] != tc.code {
					t.Fatalf("code %v", body["error"])
				}
			}
		})
	}
}
