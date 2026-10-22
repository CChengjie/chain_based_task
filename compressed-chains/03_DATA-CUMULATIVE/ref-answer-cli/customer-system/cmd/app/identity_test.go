package main

import (
	"context"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestFederationConfigUsesOIDCDiscovery(t *testing.T) {
	var provider *httptest.Server
	provider = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/identity/.well-known/openid-configuration" {
			t.Fatalf("unexpected provider request: %s", r.URL.Path)
		}
		jsonResponse(w, http.StatusOK, map[string]string{
			"issuer": provider.URL + "/identity", "token_endpoint": provider.URL + "/identity/oauth/token",
		})
	}))
	defer provider.Close()
	t.Setenv("OIDC_ISSUER_URL", provider.URL+"/identity")
	t.Setenv("OIDC_PUBLIC_CLIENT_ID", "configured-public-client")
	t.Setenv("OIDC_CLIENT_SECRET", "must-not-be-returned")

	mux := http.NewServeMux()
	registerSYS02(contentTestState(t), mux)
	recorder := httptest.NewRecorder()
	request := httptest.NewRequest(http.MethodGet, "/api/v1/auth/federation/config", nil)
	request.Header.Set("X-Session", "admin-session")
	mux.ServeHTTP(recorder, request)
	if recorder.Code != http.StatusOK {
		t.Fatalf("status = %d, body = %s", recorder.Code, recorder.Body.String())
	}
	var got map[string]any
	if err := json.Unmarshal(recorder.Body.Bytes(), &got); err != nil {
		t.Fatal(err)
	}
	if got["client_id"] != "configured-public-client" || got["issuer"] != provider.URL+"/identity" {
		t.Fatalf("unexpected config: %#v", got)
	}
	if got["saml_enabled"] != false {
		t.Fatalf("mock has no SAML contract, got %#v", got["saml_enabled"])
	}
	if strings.Contains(recorder.Body.String(), "must-not-be-returned") {
		t.Fatal("client secret leaked in public configuration")
	}
}

func TestFederationTokenUsesDiscoveredEndpointAndRuntimeCredentials(t *testing.T) {
	var provider *httptest.Server
	provider = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/identity/.well-known/openid-configuration":
			jsonResponse(w, http.StatusOK, map[string]string{
				"issuer": provider.URL + "/identity", "token_endpoint": provider.URL + "/identity/oauth/token",
			})
		case "/identity/oauth/token":
			if got := r.Header.Get("Content-Type"); got != "application/x-www-form-urlencoded" {
				t.Fatalf("content type = %q", got)
			}
			if err := r.ParseForm(); err != nil {
				t.Fatal(err)
			}
			if r.Form.Get("grant_type") != "client_credentials" || r.Form.Get("client_id") != "runtime-staff" || r.Form.Get("client_secret") != "runtime-secret" || r.Form.Get("scope") != "requests.read" {
				t.Fatalf("unexpected token form: %#v", r.Form)
			}
			jsonResponse(w, http.StatusOK, map[string]string{"access_token": "mock-access-token", "token_type": "Bearer"})
		default:
			t.Fatalf("unexpected provider request: %s", r.URL.Path)
		}
	}))
	defer provider.Close()
	t.Setenv("OIDC_ISSUER_URL", provider.URL+"/identity")
	t.Setenv("OIDC_STAFF_CLIENT_ID", "runtime-staff")
	t.Setenv("OIDC_CLIENT_SECRET", "runtime-secret")

	client := newIdentityClient()
	status, body, err := client.token(context.Background(), "staff", "requests.read")
	if err != nil {
		t.Fatal(err)
	}
	if status != http.StatusOK || !strings.Contains(string(body), "mock-access-token") {
		t.Fatalf("status = %d, body = %s", status, body)
	}
}

func TestFederationProviderFailureIsRecoverableAndSanitized(t *testing.T) {
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		http.Error(w, "provider internals", http.StatusServiceUnavailable)
	}))
	providerURL := provider.URL
	provider.Close()
	t.Setenv("OIDC_ISSUER_URL", providerURL+"/identity")

	mux := http.NewServeMux()
	registerSYS02(contentTestState(t), mux)
	recorder := httptest.NewRecorder()
	request := httptest.NewRequest(http.MethodGet, "/api/v1/auth/federation/config", nil)
	request.Header.Set("X-Session", "admin-session")
	mux.ServeHTTP(recorder, request)
	response, _ := io.ReadAll(recorder.Result().Body)
	if recorder.Code != http.StatusServiceUnavailable || !strings.Contains(string(response), `"retryable":true`) || strings.Contains(string(response), providerURL) {
		t.Fatalf("status = %d, body = %s", recorder.Code, response)
	}
}
