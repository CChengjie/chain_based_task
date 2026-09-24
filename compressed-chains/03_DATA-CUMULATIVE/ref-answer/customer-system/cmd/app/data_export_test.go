package main

import (
	"crypto/rand"
	"crypto/rsa"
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

func TestServiceRequestExportPagination(t *testing.T) {
	key, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatal(err)
	}
	var issuer string
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/.well-known/openid-configuration":
			jsonResponse(w, http.StatusOK, map[string]string{"issuer": issuer, "jwks_uri": issuer + "/keys"})
		case "/keys":
			jsonResponse(w, http.StatusOK, map[string]any{"keys": []map[string]string{{"kid": "city-key", "kty": "RSA", "use": "sig", "n": base64.RawURLEncoding.EncodeToString(key.PublicKey.N.Bytes()), "e": base64.RawURLEncoding.EncodeToString(big.NewInt(int64(key.PublicKey.E)).Bytes())}}})
		default:
			http.NotFound(w, r)
		}
	}))
	defer provider.Close()
	issuer = provider.URL
	t.Setenv("OIDC_ISSUER_URL", issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	validToken := signIntegrationTestJWT(t, key, map[string]any{"iss": issuer, "aud": "city-311-crm", "azp": "city311-records-office", "scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	s := &state{serviceRequests: map[string]serviceRequest{
		"SR-000002": {ID: "SR-000002"},
		"SR-000001": {ID: "SR-000001"},
	}, integrationClients: map[string]integrationClient{"city311-records-office": {ID: "city311-records-office", Active: true, Scopes: []string{"crm.export"}}}}
	mux := http.NewServeMux()
	registerDATA(s, mux)
	request := func(query string) *httptest.ResponseRecorder {
		t.Helper()
		r := httptest.NewRequest(http.MethodGet, "/api/v1/export/service-requests?"+query, nil)
		r.Header.Set("Authorization", "Bearer "+validToken)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	first := request("page_size=1")
	if first.Code != http.StatusOK {
		t.Fatalf("first page: %d %s", first.Code, first.Body.String())
	}
	var page struct {
		Items []serviceRequest `json:"items"`
		Next  string           `json:"next_page_token"`
	}
	if err := json.Unmarshal(first.Body.Bytes(), &page); err != nil || len(page.Items) != 1 || page.Items[0].ID != "SR-000001" || page.Next == "" {
		t.Fatalf("first page: %s (%v)", first.Body.String(), err)
	}
	second := request("page_size=1&page_token=" + url.QueryEscape(page.Next))
	page = struct {
		Items []serviceRequest `json:"items"`
		Next  string           `json:"next_page_token"`
	}{}
	if err := json.Unmarshal(second.Body.Bytes(), &page); second.Code != http.StatusOK || err != nil || len(page.Items) != 1 || page.Items[0].ID != "SR-000002" || page.Next != "" {
		t.Fatalf("second page: %d %s (%v)", second.Code, second.Body.String(), err)
	}
	for _, query := range []string{"page_token=garbage", "page_token=MQ", "page_size=1oops"} {
		response := request(query)
		if response.Code == http.StatusOK || !strings.Contains(response.Body.String(), "INVALID_") {
			t.Fatalf("invalid query %q: %d %s", query, response.Code, response.Body.String())
		}
	}
	for _, tc := range []struct {
		name   string
		header string
		status int
		code   string
	}{
		{"missing", "", http.StatusUnauthorized, "UNAUTHENTICATED"},
		{"arbitrary", "Bearer test", http.StatusUnauthorized, "INVALID_TOKEN"},
		{"session only", "", http.StatusUnauthorized, "UNAUTHENTICATED"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			r := httptest.NewRequest(http.MethodGet, "/api/v1/export/service-requests", nil)
			r.Header.Set("Authorization", tc.header)
			if tc.name == "session only" {
				r.Header.Set("X-Session", "admin-session")
			}
			w := httptest.NewRecorder()
			mux.ServeHTTP(w, r)
			if w.Code != tc.status || !strings.Contains(w.Body.String(), tc.code) {
				t.Fatalf("status=%d body=%s", w.Code, w.Body.String())
			}
		})
	}
	s.mu.Lock()
	client := s.integrationClients["city311-records-office"]
	client.Scopes = nil
	s.integrationClients[client.ID] = client
	s.mu.Unlock()
	if w := request(""); w.Code != http.StatusForbidden || !strings.Contains(w.Body.String(), "INSUFFICIENT_SCOPE") {
		t.Fatalf("removed grant: %d %s", w.Code, w.Body.String())
	}
	s.mu.Lock()
	client.Scopes = []string{"crm.export"}
	client.Active = false
	s.integrationClients[client.ID] = client
	s.mu.Unlock()
	if w := request(""); w.Code != http.StatusUnauthorized || !strings.Contains(w.Body.String(), "INVALID_CLIENT") {
		t.Fatalf("revoked client: %d %s", w.Code, w.Body.String())
	}
}
