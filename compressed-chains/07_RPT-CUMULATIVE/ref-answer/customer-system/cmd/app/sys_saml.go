package main

import (
	"context"
	"errors"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/beevik/etree"
	"github.com/crewjam/saml"
	"github.com/crewjam/saml/samlsp"
	dsig "github.com/russellhaering/goxmldsig"
	"github.com/russellhaering/goxmldsig/etreeutils"
)

type sysSAMLPending struct {
	RequestID, Browser    string
	SP                    *saml.ServiceProvider
	MetadataURL, EntityID string
	Expires               time.Time
}

func sysSAMLServiceProvider(ctx context.Context, s *state) (*saml.ServiceProvider, error) {
	s.mu.Lock()
	config := sysIdentityConfigLocked(s)
	settings := config["saml"].(map[string]any)
	enabled, _ := settings["enabled"].(bool)
	metadataURL, _ := settings["metadata_url"].(string)
	entityID, _ := settings["entity_id"].(string)
	s.mu.Unlock()
	if !enabled || entityID == "" {
		return nil, errors.New("SAML is disabled")
	}
	metadataOrigin, e := validateHTTPURL(metadataURL)
	if e != nil {
		return nil, e
	}
	client := sysOIDCHTTPClient()
	req, e := http.NewRequestWithContext(ctx, "GET", metadataURL, nil)
	if e != nil {
		return nil, e
	}
	response, e := client.Do(req)
	if e != nil {
		return nil, e
	}
	defer response.Body.Close()
	if response.StatusCode != 200 {
		return nil, errors.New("SAML metadata unavailable")
	}
	raw, e := io.ReadAll(io.LimitReader(response.Body, (1<<20)+1))
	if e != nil || len(raw) > 1<<20 {
		return nil, errors.New("SAML metadata is oversized or unavailable")
	}
	metadata, e := samlsp.ParseMetadata(raw)
	if e != nil || metadata.EntityID == "" || len(metadata.IDPSSODescriptors) == 0 {
		return nil, errors.New("invalid SAML metadata")
	}
	acs, e := url.Parse(strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/api/v1/auth/saml/callback")
	if e != nil {
		return nil, e
	}
	sp := &saml.ServiceProvider{EntityID: entityID, IDPMetadata: metadata, AcsURL: *acs, AuthnNameIDFormat: saml.PersistentNameIDFormat, HTTPClient: client, AllowIDPInitiated: false, SignatureVerifier: sysSAMLStrictSignatureVerifier{}}
	destination := sp.GetSSOBindingLocation(saml.HTTPRedirectBinding)
	if !sysOIDCSameOrigin(metadataOrigin.String(), destination) {
		return nil, errors.New("untrusted SAML destination")
	}
	return sp, nil
}
func init() { registrations = append(registrations, registerSYSSAML) }
func registerSYSSAML(s *state, mux *http.ServeMux) {
	pending := map[string]sysSAMLPending{}
	var lock sync.Mutex
	mux.HandleFunc("/api/v1/auth/saml/start", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		sp, e := sysSAMLServiceProvider(r.Context(), s)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		authentication, e := sp.MakeAuthenticationRequest(sp.GetSSOBindingLocation(saml.HTTPRedirectBinding), saml.HTTPRedirectBinding, saml.HTTPPostBinding)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		relay, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		browser, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		redirect, e := authentication.Redirect(relay, sp)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		lock.Lock()
		for key, value := range pending {
			if time.Now().After(value.Expires) {
				delete(pending, key)
			}
		}
		if len(pending) >= 1024 {
			lock.Unlock()
			sysFederationUnavailable(w)
			return
		}
		s.mu.Lock()
		current := sysIdentityConfigLocked(s)["saml"].(map[string]any)
		metadataURL, _ := current["metadata_url"].(string)
		entityID, _ := current["entity_id"].(string)
		s.mu.Unlock()
		pending[relay] = sysSAMLPending{MetadataURL: metadataURL, EntityID: entityID, RequestID: authentication.ID, Browser: browser, SP: sp, Expires: time.Now().Add(10 * time.Minute)}
		lock.Unlock()
		mode := http.SameSiteLaxMode
		if secureSessionCookie() {
			mode = http.SameSiteNoneMode
		}
		http.SetCookie(w, &http.Cookie{Name: "city311_saml_flow", Value: browser, Path: "/api/v1/auth/saml/", HttpOnly: true, Secure: secureSessionCookie(), SameSite: mode, MaxAge: 600})
		w.Header().Set("Cache-Control", "no-store")
		http.Redirect(w, r, redirect.String(), 302)
	})
	mux.HandleFunc("/api/v1/auth/saml/callback", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, 4<<20)
		if r.ParseForm() != nil || len(r.PostForm["RelayState"]) != 1 || len(r.PostForm["SAMLResponse"]) != 1 {
			sysFederationDenied(w)
			return
		}
		relay := r.PostForm.Get("RelayState")
		cookie, e := r.Cookie("city311_saml_flow")
		lock.Lock()
		flow, exists := pending[relay]
		valid := exists && e == nil && sysOIDCEqual(flow.Browser, cookie.Value) && time.Now().Before(flow.Expires)
		if valid {
			delete(pending, relay)
		}
		lock.Unlock()
		if !valid {
			sysFederationDenied(w)
			return
		}
		http.SetCookie(w, &http.Cookie{Name: "city311_saml_flow", Value: "", Path: "/api/v1/auth/saml/", HttpOnly: true, Secure: secureSessionCookie(), MaxAge: -1})
		s.mu.Lock()
		settings := sysIdentityConfigLocked(s)["saml"].(map[string]any)
		enabled, _ := settings["enabled"].(bool)
		settingsUnchanged := enabled && settings["metadata_url"] == flow.MetadataURL && settings["entity_id"] == flow.EntityID
		s.mu.Unlock()
		if !settingsUnchanged {
			sysFederationDenied(w)
			return
		}
		assertion, e := sysParseSAMLResponse(flow.SP, r, flow.RequestID)
		if e != nil {
			sysFederationDenied(w)
			return
		}
		identity, e := sysSAMLIdentityClaims(assertion)
		if e != nil {
			sysFederationDenied(w)
			return
		}
		s.establishVerifiedSYSFederation(w, r, identity)
	})
}
func sysParseSAMLResponse(sp *saml.ServiceProvider, r *http.Request, requestID string) (assertion *saml.Assertion, err error) {
	defer func() {
		if recover() != nil {
			assertion = nil
			err = errors.New("malformed SAML assertion")
		}
	}()
	assertion, err = sp.ParseResponse(r, []string{requestID})
	if err != nil {
		return nil, err
	}
	// Enforce explicit audience, subject confirmation, bounded expiry and signed
	// assertion; do not use the library's permissive absent-audience fallback.
	if assertion.Subject == nil || assertion.Subject.NameID == nil || assertion.Conditions == nil || len(assertion.Conditions.AudienceRestrictions) == 0 || len(assertion.Subject.SubjectConfirmations) == 0 || assertion.Conditions.NotOnOrAfter.IsZero() || assertion.Signature == nil {
		return nil, errors.New("incomplete signed assertion")
	}
	return assertion, nil
}
func sysSAMLIdentityClaims(assertion *saml.Assertion) (sysVerifiedFederatedIdentity, error) {
	if assertion.Subject == nil || assertion.Subject.NameID == nil || assertion.Subject.NameID.Format != string(saml.PersistentNameIDFormat) || assertion.Subject.NameID.Value == "" {
		return sysVerifiedFederatedIdentity{}, errors.New("persistent NameID absent")
	}
	attributes := map[string][]any{}
	for _, statement := range assertion.AttributeStatements {
		for _, attribute := range statement.Attributes {
			if _, present := attributes[attribute.Name]; present {
				return sysVerifiedFederatedIdentity{}, errors.New("duplicate SAML identity attribute")
			}
			values := []any{}
			for _, value := range attribute.Values {
				values = append(values, value.Value)
			}
			attributes[attribute.Name] = values
		}
	}
	required := map[string]string{"email": "email", "displayName": "name", "actorType": "actor_type"}
	claims := map[string]any{"sub": assertion.Subject.NameID.Value, "email_verified": true}
	for attribute, key := range required {
		values, present := attributes[attribute]
		if !present || len(values) != 1 {
			return sysVerifiedFederatedIdentity{}, errors.New("required SAML identity attribute absent")
		}
		claims[key] = values[0]
	}
	for attribute, key := range map[string]string{"departmentCodes": "department_codes", "districtCodes": "district_codes", "roles": "roles"} {
		values, present := attributes[attribute]
		if !present {
			return sysVerifiedFederatedIdentity{}, errors.New("required SAML identity list absent")
		}
		claims[key] = values
	}
	identity, e := sysOIDCIdentityClaims(claims)
	identity.Provider = "saml"
	return identity, e
}

// Verify both a signed response envelope and its signed assertion. Crewjam may
// otherwise skip assertion verification after validating the outer response.
type sysSAMLStrictSignatureVerifier struct{}

func (sysSAMLStrictSignatureVerifier) VerifySignature(ctx *dsig.ValidationContext, el *etree.Element) error {
	if _, err := ctx.Validate(el); err != nil {
		return err
	}
	if el.Tag != "Response" {
		return nil
	}
	count := 0
	for _, child := range el.ChildElements() {
		if child.Tag != "Assertion" || child.NamespaceURI() != "urn:oasis:names:tc:SAML:2.0:assertion" {
			continue
		}
		count++
		ns, err := etreeutils.NSBuildParentContext(child)
		if err != nil {
			return err
		}
		ns, err = ns.SubContext(child)
		if err != nil {
			return err
		}
		detached, err := etreeutils.NSDetatch(ns, child)
		if err != nil {
			return err
		}
		if _, err = ctx.Validate(detached); err != nil {
			return err
		}
	}
	if count != 1 {
		return errors.New("exactly one signed plaintext assertion required")
	}
	return nil
}
