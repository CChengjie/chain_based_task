package main

import (
	"crypto/rand"
	"crypto/rsa"
	"encoding/base64"
	"math/big"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

func signIntegrationTestJWT(t *testing.T, key *rsa.PrivateKey, claims map[string]any) string {
	t.Helper()
	token := jwt.NewWithClaims(jwt.SigningMethodRS256, jwt.MapClaims(claims))
	token.Header["kid"] = "city-key"
	signed, err := token.SignedString(key)
	if err != nil {
		t.Fatal(err)
	}
	return signed
}

type integrationTestIssuer struct {
	Server *httptest.Server
	Issuer string
	Key    *rsa.PrivateKey
}

func newIntegrationTestIssuer(t *testing.T) integrationTestIssuer {
	t.Helper()
	key, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatal(err)
	}
	var issuer string
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/realms/city311/.well-known/openid-configuration":
			jsonResponse(w, 200, map[string]string{"issuer": issuer, "jwks_uri": issuer + "/protocol/openid-connect/certs"})
		case "/realms/city311/protocol/openid-connect/certs":
			exponent := big.NewInt(int64(key.PublicKey.E)).Bytes()
			jsonResponse(w, 200, map[string]any{"keys": []map[string]string{{"kid": "city-key", "kty": "RSA", "use": "sig", "n": base64.RawURLEncoding.EncodeToString(key.PublicKey.N.Bytes()), "e": base64.RawURLEncoding.EncodeToString(exponent)}}})
		default:
			http.NotFound(w, r)
		}
	}))
	t.Cleanup(server.Close)
	issuer = server.URL + "/realms/city311"
	return integrationTestIssuer{Server: server, Issuer: issuer, Key: key}
}

func TestIntegrationBearerValidatesCityTokenAndCurrentGrant(t *testing.T) {
	fixture := newIntegrationTestIssuer(t)
	issuer, key := fixture.Issuer, fixture.Key
	verifier := newIntegrationBearerVerifier(issuer, "city-311-crm", fixture.Server.Client())
	active := true
	grants := []string{"crm.export"}
	lookup := func(id string) (bool, []string) {
		if id != "city311-records-office" {
			return false, nil
		}
		return active, grants
	}
	claims := func() map[string]any {
		return map[string]any{"iss": issuer, "aud": []string{"account", "city-311-crm"}, "azp": "city311-records-office", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()}
	}
	verify := func(token, scope string, clientLookup integrationClientLookup) (string, string) {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/export/accounts", nil)
		if token != "" {
			r.Header.Set("Authorization", "Bearer "+token)
		}
		return verifier.verify(r, scope, clientLookup)
	}
	valid := signIntegrationTestJWT(t, key, claims())
	if id, code := verify(valid, "crm.export", lookup); id != "city311-records-office" || code != "" {
		t.Fatalf("valid token: id=%q code=%q", id, code)
	}
	if _, code := verify("", "crm.export", lookup); code != "UNAUTHENTICATED" {
		t.Fatalf("missing token: %q", code)
	}
	if _, code := verify("arbitrary", "crm.export", lookup); code != "INVALID_TOKEN" {
		t.Fatalf("arbitrary bearer: %q", code)
	}
	for name, mutate := range map[string]func(map[string]any){
		"issuer":   func(c map[string]any) { c["iss"] = issuer + "-wrong" },
		"audience": func(c map[string]any) { c["aud"] = []string{"other"} },
		"expired":  func(c map[string]any) { c["exp"] = time.Now().Add(-time.Minute).Unix() },
		"not-yet":  func(c map[string]any) { c["nbf"] = time.Now().Add(time.Minute).Unix() },
	} {
		t.Run(name, func(t *testing.T) {
			c := claims()
			mutate(c)
			if _, code := verify(signIntegrationTestJWT(t, key, c), "crm.export", lookup); code != "INVALID_TOKEN" {
				t.Fatalf("invalid claim accepted: %q", code)
			}
		})
	}
	otherKey, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatal(err)
	}
	if _, code := verify(signIntegrationTestJWT(t, otherKey, claims()), "crm.export", lookup); code != "INVALID_TOKEN" {
		t.Fatalf("wrong signing key: %q", code)
	}
	if _, code := verify(valid, "service_requests.write", lookup); code != "INSUFFICIENT_SCOPE" {
		t.Fatalf("missing token scope: %q", code)
	}
	grants = nil
	if _, code := verify(valid, "crm.export", lookup); code != "INSUFFICIENT_SCOPE" {
		t.Fatalf("revoked scope: %q", code)
	}
	grants = []string{"crm.export"}
	active = false
	if _, code := verify(valid, "crm.export", lookup); code != "INVALID_CLIENT" {
		t.Fatalf("revoked client: %q", code)
	}
	if _, code := verify(valid, "crm.export", nil); code != "INVALID_CLIENT" {
		t.Fatalf("missing registry: %q", code)
	}
	bad := strings.Replace(valid, ".", "-", 1)
	if _, code := verify(bad, "crm.export", lookup); code != "INVALID_TOKEN" {
		t.Fatalf("tampered token: %q", code)
	}
}
