package main

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"math/big"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"

	"github.com/beevik/etree"
	"github.com/crewjam/saml"
	dsig "github.com/russellhaering/goxmldsig"
)

func TestSYSSAMLSignatureAudienceClaimsAndReplay(t *testing.T) {
	key, e := rsa.GenerateKey(rand.Reader, 2048)
	if e != nil {
		t.Fatal(e)
	}
	certificate := &x509.Certificate{SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "City test identity"}, NotBefore: time.Now().Add(-time.Hour), NotAfter: time.Now().Add(time.Hour), KeyUsage: x509.KeyUsageDigitalSignature}
	der, e := x509.CreateCertificate(rand.Reader, certificate, certificate, &key.PublicKey, key)
	if e != nil {
		t.Fatal(e)
	}
	var provider *httptest.Server
	provider = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/metadata" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/samlmetadata+xml")
		fmt.Fprintf(w, `<EntityDescriptor xmlns="urn:oasis:names:tc:SAML:2.0:metadata" entityID="%s"><IDPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol"><KeyDescriptor use="signing"><KeyInfo xmlns="http://www.w3.org/2000/09/xmldsig#"><X509Data><X509Certificate>%s</X509Certificate></X509Data></KeyInfo></KeyDescriptor><SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect" Location="%s/sso"/></IDPSSODescriptor></EntityDescriptor>`, provider.URL, base64.StdEncoding.EncodeToString(der), provider.URL)
	}))
	defer provider.Close()
	t.Setenv("OIDC_ISSUER_URL", provider.URL)
	t.Setenv("SAML_METADATA_URL", provider.URL+"/metadata")
	t.Setenv("SAML_ENTITY_ID", "city-sp")
	t.Setenv("APP_BASE_URL", "http://app.example.test")
	s := sysTestState(t)
	mux := http.NewServeMux()
	registerSYSIdentity(s, mux)
	start := func() (string, string) {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("GET", "/api/v1/auth/saml/start", nil))
		if w.Code != 302 {
			t.Fatalf("start: %d %s", w.Code, w.Body.String())
		}
		u, e := url.Parse(w.Header().Get("Location"))
		if e != nil {
			t.Fatal(e)
		}
		relay := u.Query().Get("RelayState")
		var flow federationFlow
		if json.Unmarshal([]byte(s.values[identityKey("flow", relay)]), &flow) != nil || flow.RequestID == "" {
			t.Fatal("request state missing")
		}
		return relay, flow.RequestID
	}
	signed := func(requestID, scenario string) string {
		now := time.Now().UTC()
		callback := "http://app.example.test/api/v1/auth/saml/callback"
		attributes := []saml.Attribute{}
		for _, pair := range [][2]string{{"email", "saml@example.test"}, {"displayName", "SAML Person"}, {"actorType", "staff"}, {"departmentCodes", "STREETS"}, {"districtCodes", "NORTH"}, {"roles", "service_agent"}} {
			if scenario == "missing" && pair[0] == "roles" {
				continue
			}
			attributes = append(attributes, saml.Attribute{Name: pair[0], Values: []saml.AttributeValue{{Type: "xs:string", Value: pair[1]}}})
		}
		a := saml.Assertion{ID: "assertion-" + requestID, IssueInstant: now, Version: "2.0", Issuer: saml.Issuer{Value: provider.URL}, Subject: &saml.Subject{NameID: &saml.NameID{Format: string(saml.PersistentNameIDFormat), Value: "immutable-saml-subject"}, SubjectConfirmations: []saml.SubjectConfirmation{{Method: "urn:oasis:names:tc:SAML:2.0:cm:bearer", SubjectConfirmationData: &saml.SubjectConfirmationData{Recipient: callback, InResponseTo: requestID, NotOnOrAfter: now.Add(time.Minute)}}}}, Conditions: &saml.Conditions{NotBefore: now.Add(-time.Minute), NotOnOrAfter: now.Add(time.Minute), AudienceRestrictions: []saml.AudienceRestriction{{Audience: saml.Audience{Value: "city-sp"}}}}, AuthnStatements: []saml.AuthnStatement{{AuthnInstant: now, SessionIndex: "session-" + requestID, AuthnContext: saml.AuthnContext{AuthnContextClassRef: &saml.AuthnContextClassRef{Value: "urn:oasis:names:tc:SAML:2.0:ac:classes:PasswordProtectedTransport"}}}}, AttributeStatements: []saml.AttributeStatement{{Attributes: attributes}}}
		switch scenario {
		case "audience":
			a.Conditions.AudienceRestrictions[0].Audience.Value = "other-sp"
		case "issuer":
			a.Issuer.Value = "https://other.example"
		case "expiry":
			a.Conditions.NotOnOrAfter = now.Add(-time.Hour)
		case "just-expired":
			a.Conditions.NotOnOrAfter = now.Add(-time.Millisecond)
		case "subject":
			a.Subject.NameID.Format = "transient"
		}
		signing := dsig.NewDefaultSigningContext(dsig.TLSCertKeyStore(tls.Certificate{Certificate: [][]byte{der}, PrivateKey: key}))
		signing.IdAttribute = "ID"
		signing.Canonicalizer = dsig.MakeC14N10ExclusiveCanonicalizerWithPrefixList("")
		signedAssertion, e := signing.SignEnveloped(a.Element())
		if e != nil {
			t.Fatal(e)
		}
		response := saml.Response{ID: "response-" + requestID, InResponseTo: requestID, Version: "2.0", IssueInstant: now, Destination: callback, Issuer: &saml.Issuer{Value: provider.URL}, Status: saml.Status{StatusCode: saml.StatusCode{Value: saml.StatusSuccess}}}
		root := response.Element()
		root.AddChild(signedAssertion)
		document := etree.NewDocument()
		document.SetRoot(root)
		data, e := document.WriteToBytes()
		if e != nil {
			t.Fatal(e)
		}
		if scenario == "tampered" {
			data = []byte(strings.Replace(string(data), "SAML Person", "Forged Person", 1))
		}
		return base64.StdEncoding.EncodeToString(data)
	}
	callback := func(relay, encoded string) *httptest.ResponseRecorder {
		form := url.Values{"RelayState": {relay}, "SAMLResponse": {encoded}}
		r := httptest.NewRequest("POST", "/api/v1/auth/saml/callback", strings.NewReader(form.Encode()))
		r.Header.Set("Content-Type", "application/x-www-form-urlencoded")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, scenario := range []string{"tampered", "audience", "issuer", "expiry", "just-expired", "missing", "subject"} {
		t.Run(scenario, func(t *testing.T) {
			relay, requestID := start()
			w := callback(relay, signed(requestID, scenario))
			if w.Code != 401 || len(s.users) != 0 || len(s.sessions) != 0 {
				t.Fatalf("invalid SAML mutated state: %d %s", w.Code, w.Body.String())
			}
		})
	}
	relay, requestID := start()
	response := signed(requestID, "valid")
	w := callback(relay, response)
	if w.Code != 200 || len(s.users) != 1 || len(s.sessions) != 1 {
		t.Fatalf("signed SAML rejected: %d %s", w.Code, w.Body.String())
	}
	if w := callback(relay, response); w.Code != 401 {
		t.Fatal("SAML response replay accepted")
	}
}
