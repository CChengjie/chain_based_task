package main

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

func TestSYSSAMLMetadataURLUsesQueryAndCredentials(t *testing.T) {
	var city *httptest.Server
	city = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		username, password, ok := r.BasicAuth()
		if r.RequestURI != "/metadata?tenant=city" || !ok || username != "metadata-reader" || password != "private-metadata-password" {
			http.Error(w, "metadata request did not preserve its configured query and credentials", 401)
			return
		}
		w.Header().Set("Content-Type", "application/samlmetadata+xml")
		fmt.Fprintf(w, `<EntityDescriptor xmlns="urn:oasis:names:tc:SAML:2.0:metadata" entityID="%s"><IDPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol"><SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect" Location="%s/sso"/></IDPSSODescriptor></EntityDescriptor>`, city.URL, city.URL)
	}))
	defer city.Close()
	metadata, _ := url.Parse(city.URL + "/metadata?tenant=city#document")
	metadata.User = url.UserPassword("metadata-reader", "private-metadata-password")
	t.Setenv("APP_BASE_URL", "http://app.example.test/")
	configuration := sysIdentityConfiguration{SAML: sysSAMLConfiguration{MetadataURL: metadata.String(), EntityID: "city-sp"}}
	sp, err := newSYSServiceProvider(context.Background(), configuration)
	if err != nil || sp == nil || sp.IDPMetadata.EntityID != city.URL {
		t.Fatalf("valid metadata retrieval failed: %v", err)
	}
}

func TestSYSSAMLMetadataCredentialsRemainPrivateInReadsAndAudit(t *testing.T) {
	city := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(200) }))
	defer city.Close()
	metadata, _ := url.Parse(city.URL + "/metadata?tenant=city#document")
	metadata.User = url.UserPassword("metadata-reader", "initial-metadata-password")
	t.Setenv("OIDC_ISSUER_URL", city.URL+"/issuer")
	t.Setenv("OIDC_CLIENT_ID", "client")
	t.Setenv("OIDC_CLIENT_SECRET", "identity-client-secret")
	t.Setenv("SAML_METADATA_URL", metadata.String())
	t.Setenv("SAML_ENTITY_ID", "city-sp")
	s := contentTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentity(s, mux)
	call := func(method, path, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("X-Session", "admin-session")
		r.Header.Set("If-Match", `"1"`)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	assertPrivate := func(data []byte) {
		t.Helper()
		for _, secret := range []string{"metadata-reader", "initial-metadata-password", "replacement-metadata-password", "identity-client-secret"} {
			if strings.Contains(string(data), secret) {
				t.Fatalf("private metadata credential leaked: %s", secret)
			}
		}
	}
	for _, path := range []string{"/api/v1/admin/identity", "/api/v1/admin/integrations/identity"} {
		w := call("GET", path, "")
		if w.Code != 200 {
			t.Fatalf("read failed: %d", w.Code)
		}
		assertPrivate(w.Body.Bytes())
		if !strings.Contains(w.Body.String(), `"metadata_credentials_configured":true`) {
			t.Fatal("read omitted the configured credential indicator")
		}
		if !strings.Contains(w.Body.String(), "tenant=city#document") {
			t.Fatal("non-secret effective endpoint omitted")
		}
	}
	metadata.User = url.UserPassword("metadata-reader", "replacement-metadata-password")
	metadata.RawQuery = "tenant=updated"
	body, _ := json.Marshal(map[string]any{"saml": map[string]any{"metadata_url": metadata.String()}})
	w := call("PATCH", "/api/v1/admin/identity", string(body))
	if w.Code != 200 {
		t.Fatalf("valid metadata update failed: %d %s", w.Code, w.Body.String())
	}
	assertPrivate(w.Body.Bytes())
	audit, _ := json.Marshal(s.audit)
	assertPrivate(audit)
	if !strings.Contains(string(audit), "tenant=updated") {
		t.Fatal("audit omitted the non-secret endpoint change")
	}
	if s.identityConfigurationLocked().SAML.MetadataURL != metadata.String() {
		t.Fatal("redaction changed the private effective endpoint")
	}
}

func TestSYSSAMLMetadataCredentialsDoNotRelaxOriginBoundary(t *testing.T) {
	outside := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { t.Error("outside City origin was contacted") }))
	defer outside.Close()
	city := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { http.Redirect(w, r, outside.URL, 302) }))
	defer city.Close()
	metadata, _ := url.Parse(city.URL + "/metadata")
	metadata.User = url.UserPassword("reader", "private-password")
	client := sysIdentityHTTPClient(sysIdentityConfiguration{SAML: sysSAMLConfiguration{MetadataURL: metadata.String()}})
	for _, target := range []string{outside.URL, metadata.String()} {
		if response, err := client.Get(target); err == nil {
			response.Body.Close()
			t.Fatal("external endpoint or redirect was accepted")
		}
	}
}

func TestSYSIdentityConfigurationKeepsIssuerSyntax(t *testing.T) {
	t.Setenv("OIDC_ISSUER_URL", "https://identity.city.example/issuer")
	t.Setenv("OIDC_CLIENT_ID", "client")
	t.Setenv("SAML_METADATA_URL", "https://identity.city.example/metadata")
	t.Setenv("SAML_ENTITY_ID", "city-sp")
	for _, issuer := range []string{"https://identity.city.example/issuer?tenant=city", "https://identity.city.example/issuer#fragment", "https://reader:password@identity.city.example/issuer"} {
		t.Run(issuer, func(t *testing.T) {
			s := contentTestState(t)
			body, _ := json.Marshal(map[string]any{"oidc": map[string]any{"issuer_url": issuer}})
			r := httptest.NewRequest("PATCH", "/api/v1/admin/identity", strings.NewReader(string(body)))
			r.Header.Set("X-Session", "admin-session")
			r.Header.Set("If-Match", `"1"`)
			w := httptest.NewRecorder()
			s.handleIdentityConfiguration(w, r)
			if w.Code != 422 || s.identityConfigurationLocked().Version != 1 || len(s.audit) != 0 {
				t.Fatalf("invalid issuer changed configuration: %d", w.Code)
			}
		})
	}
}
