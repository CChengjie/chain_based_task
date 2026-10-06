package main

import (
	"crypto/rand"
	"crypto/rsa"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/base64"
	"encoding/xml"
	"math/big"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"

	"github.com/beevik/etree"
	"github.com/crewjam/saml"
)

func TestSAMLRealSignedAssertionAndTamperBoundary(t *testing.T) {
	key, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatal(err)
	}
	template := &x509.Certificate{SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "owned-idp"}, NotBefore: time.Now().Add(-time.Hour), NotAfter: time.Now().Add(time.Hour), KeyUsage: x509.KeyUsageDigitalSignature}
	raw, err := x509.CreateCertificate(rand.Reader, template, template, &key.PublicKey, key)
	if err != nil {
		t.Fatal(err)
	}
	cert, _ := x509.ParseCertificate(raw)
	metadata, _ := url.Parse("https://owned-idp.example/metadata")
	sso, _ := url.Parse("https://owned-idp.example/sso")
	acs, _ := url.Parse("https://owned-app.example/api/v1/auth/saml/callback")
	idp := &saml.IdentityProvider{Key: key, Certificate: cert, MetadataURL: *metadata, SSOURL: *sso}
	sp := &saml.ServiceProvider{EntityID: "owned-sp", IDPMetadata: idp.Metadata(), AcsURL: *acs, SignatureVerifier: sysSAMLStrictSignatureVerifier{}}
	for _, kind := range []string{"valid", "tamper", "audience", "issuer", "expired", "request", "missing_email", "missing_audience", "unsigned_assertion", "bad_inner_signature", "malformed"} {
		t.Run(kind, func(t *testing.T) {
			req := &saml.IdpAuthnRequest{IDP: idp, HTTPRequest: httptest.NewRequest("GET", sso.String(), nil), Now: time.Now(), Request: saml.AuthnRequest{ID: "owned-request", IssueInstant: time.Now()}, ServiceProviderMetadata: &saml.EntityDescriptor{EntityID: sp.EntityID}, SPSSODescriptor: &saml.SPSSODescriptor{}, ACSEndpoint: &saml.IndexedEndpoint{Location: acs.String()}}
			attrs := []saml.Attribute{}
			for name, value := range map[string]string{"email": "real@city.example", "displayName": "Real signed staff", "actorType": "staff", "departmentCodes": "SANITATION", "districtCodes": "SOUTH", "roles": "service_agent"} {
				if kind == "missing_email" && name == "email" {
					continue
				}
				attrs = append(attrs, saml.Attribute{Name: name, Values: []saml.AttributeValue{{Type: "xs:string", Value: value}}})
			}
			if err := (saml.DefaultAssertionMaker{}).MakeAssertion(req, &saml.Session{NameID: "stable-saml-subject", NameIDFormat: string(saml.PersistentNameIDFormat), CreateTime: time.Now(), CustomAttributes: attrs}); err != nil {
				t.Fatal(err)
			}
			switch kind {
			case "audience":
				req.Assertion.Conditions.AudienceRestrictions[0].Audience.Value = "other-sp"
			case "issuer":
				req.Assertion.Issuer.Value = "https://evil.example"
			case "expired":
				req.Assertion.Conditions.NotOnOrAfter = time.Now().Add(-time.Hour)
			case "request":
				req.Assertion.Subject.SubjectConfirmations[0].SubjectConfirmationData.InResponseTo = "other-request"
			case "missing_audience":
				req.Assertion.Conditions.AudienceRestrictions = nil
			}
			if err := req.MakeAssertionEl(); err != nil {
				t.Fatal(err)
			}
			if kind == "unsigned_assertion" || kind == "bad_inner_signature" {
				for _, child := range req.AssertionEl.ChildElements() {
					if child.Tag == "Signature" {
						if kind == "unsigned_assertion" {
							req.AssertionEl.RemoveChild(child)
						} else {
							for _, e := range child.FindElements(".//SignatureValue") {
								e.SetText("Zm9yZ2Vk")
							}
						}
					}
				}
			}
			if err := req.MakeResponse(); err != nil {
				t.Fatal(err)
			}
			doc := etree.NewDocument()
			doc.SetRoot(req.ResponseEl)
			body, err := doc.WriteToBytes()
			if err != nil {
				t.Fatal(err)
			}
			if kind == "tamper" {
				body = []byte(strings.Replace(string(body), "stable-saml-subject", "forged-administrator", 1))
			}
			if kind == "malformed" {
				body = []byte("<invalid")
			}
			form := url.Values{"SAMLResponse": {base64.StdEncoding.EncodeToString(body)}}
			request := httptest.NewRequest("POST", acs.String(), strings.NewReader(form.Encode()))
			request.Header.Set("Content-Type", "application/x-www-form-urlencoded")
			request.ParseForm()
			assertion, err := sysParseSAMLResponse(sp, request, "owned-request")
			if err == nil {
				_, err = sysSAMLIdentityClaims(assertion)
			}
			if kind == "valid" && err != nil {
				t.Fatal(err)
			}
			if kind != "valid" && err == nil {
				result, _ := xml.Marshal(assertion)
				t.Fatalf("invalid assertion accepted: %s", result)
			}
		})
	}
}
