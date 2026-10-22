package main

import (
	"context"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/mail"
	"net/url"
	"os"
	"strings"
	"time"

	"github.com/coreos/go-oidc/v3/oidc"
	"github.com/crewjam/saml"
	"github.com/crewjam/saml/samlsp"
	"golang.org/x/oauth2"
)

type sysOIDCConfiguration struct {
	IssuerURL    string `json:"issuer_url"`
	ClientID     string `json:"client_id"`
	Enabled      bool   `json:"enabled"`
	ClientSecret string `json:"client_secret,omitempty"`
}
type sysSAMLConfiguration struct {
	MetadataURL string `json:"metadata_url"`
	EntityID    string `json:"entity_id"`
	Enabled     bool   `json:"enabled"`
}
type sysIdentityConfiguration struct {
	OIDC         sysOIDCConfiguration `json:"oidc"`
	SAML         sysSAMLConfiguration `json:"saml"`
	RoleMappings map[string]string    `json:"role_mappings"`
	Version      int                  `json:"version"`
}
type federationFlow struct {
	Provider             string    `json:"provider"`
	Nonce                string    `json:"nonce"`
	Verifier             string    `json:"verifier"`
	RequestID            string    `json:"request_id"`
	ExpiresAt            time.Time `json:"expires_at"`
	ConfigurationVersion int       `json:"configuration_version"`
}
type federatedIdentity struct {
	Provider    string   `json:"provider"`
	Subject     string   `json:"subject"`
	Email       string   `json:"email"`
	Name        string   `json:"name"`
	ActorType   string   `json:"actor_type"`
	Departments []string `json:"department_codes"`
	Districts   []string `json:"district_codes"`
	Roles       []string `json:"roles"`
}
type pendingIdentityLink struct {
	Identity     federatedIdentity `json:"identity"`
	AccountID    string            `json:"account_id"`
	AccountEmail string            `json:"account_email"`
	ExpiresAt    time.Time         `json:"expires_at"`
}

func init() { registrations = append(registrations, registerSYSIdentity) }
func saveIdentityValueLocked(s *state, key string, value any) {
	if s.values == nil {
		s.values = map[string]string{}
	}
	b, err := json.Marshal(value)
	if err != nil {
		s.transactionError = err
		return
	}
	s.values[key] = string(b)
	s.saveLocked()
}
func identityKey(kind, value string) string {
	h := sha256.Sum256([]byte(value))
	return "identity/" + kind + "/" + hex.EncodeToString(h[:])
}
func identityLinkKey(token string) string { return identityKey("link", token) }
func identityBindingKey(provider, subject string) string {
	return identityKey("binding", provider+"\x00"+subject)
}
func (s *state) identityConfigurationLocked() sysIdentityConfiguration {
	var c sysIdentityConfiguration
	if json.Unmarshal([]byte(s.values["identity/configuration"]), &c) == nil && c.Version > 0 {
		return c
	}
	c = sysIdentityConfiguration{Version: 1, OIDC: sysOIDCConfiguration{IssuerURL: os.Getenv("OIDC_ISSUER_URL"), ClientID: os.Getenv("OIDC_CLIENT_ID"), ClientSecret: os.Getenv("OIDC_CLIENT_SECRET"), Enabled: true}, SAML: sysSAMLConfiguration{MetadataURL: os.Getenv("SAML_METADATA_URL"), EntityID: os.Getenv("SAML_ENTITY_ID"), Enabled: true}, RoleMappings: map[string]string{}}
	for _, role := range []string{"service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer"} {
		c.RoleMappings[role] = role
	}
	return c
}
func identityPublicConfiguration(c sysIdentityConfiguration) map[string]any {
	metadataURL := c.SAML.MetadataURL
	credentialsConfigured := false
	if parsed, err := url.Parse(metadataURL); err == nil && parsed.User != nil {
		credentialsConfigured = true
		parsed.User = nil
		metadataURL = parsed.String()
	}
	return map[string]any{"version": c.Version, "oidc": map[string]any{"issuer_url": c.OIDC.IssuerURL, "client_id": c.OIDC.ClientID, "enabled": c.OIDC.Enabled, "client_secret_configured": c.OIDC.ClientSecret != ""}, "saml": map[string]any{"metadata_url": metadataURL, "entity_id": c.SAML.EntityID, "enabled": c.SAML.Enabled, "metadata_credentials_configured": credentialsConfigured}, "role_mappings": c.RoleMappings}
}
func sameOrigin(a, b string) bool {
	u, e := url.Parse(a)
	v, f := url.Parse(b)
	return e == nil && f == nil && u.Host != "" && strings.EqualFold(u.Scheme, v.Scheme) && strings.EqualFold(u.Host, v.Host)
}
func allowedIdentityURL(raw string) bool {
	return sameOrigin(raw, os.Getenv("OIDC_ISSUER_URL")) || sameOrigin(raw, os.Getenv("SAML_METADATA_URL"))
}

type identityTransport struct {
	base    http.RoundTripper
	origins []string
}

func (t identityTransport) RoundTrip(r *http.Request) (*http.Response, error) {
	permitted := false
	for _, origin := range t.origins {
		permitted = permitted || sameOrigin(r.URL.String(), origin)
	}
	if !permitted {
		return nil, errors.New("identity endpoint is outside the configured City origin")
	}
	return t.base.RoundTrip(r)
}
func sysIdentityHTTPClient(c sysIdentityConfiguration) *http.Client {
	transport := http.DefaultTransport.(*http.Transport).Clone()
	transport.Proxy = nil
	return &http.Client{Timeout: identityTimeout, Transport: identityTransport{base: transport, origins: []string{c.OIDC.IssuerURL, c.SAML.MetadataURL}}, CheckRedirect: func(req *http.Request, via []*http.Request) error {
		if len(via) > 5 {
			return errors.New("identity redirect limit")
		}
		if !sameOrigin(req.URL.String(), c.OIDC.IssuerURL) && !sameOrigin(req.URL.String(), c.SAML.MetadataURL) {
			return errors.New("identity redirect outside City origin")
		}
		return nil
	}}
}
func identityRejected(w http.ResponseWriter) {
	apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "identity assertion is invalid", false)
}
func identityFlowCookie(w http.ResponseWriter, token string) {
	http.SetCookie(w, &http.Cookie{Name: "city311_auth_flow", Value: token, Path: "/api/v1/auth/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
}

func registerSYSIdentity(s *state, mux *http.ServeMux) {
	for _, provider := range []string{"oidc", "saml"} {
		provider := provider
		mux.HandleFunc("/api/v1/auth/"+provider+"/start", func(w http.ResponseWriter, r *http.Request) { s.startFederation(w, r, provider) })
	}
	mux.HandleFunc("/api/v1/auth/oidc/callback", s.oidcCallback)
	mux.HandleFunc("/api/v1/auth/saml/callback", s.samlCallback)
	mux.HandleFunc("/api/v1/auth/account-link/confirm", func(w http.ResponseWriter, r *http.Request) { s.handleAccountLink(w, r, false) })
	mux.HandleFunc("/api/v1/auth/account-link/decline", func(w http.ResponseWriter, r *http.Request) { s.handleAccountLink(w, r, true) })
	mux.HandleFunc("/api/v1/admin/identity", s.handleIdentityConfiguration)
	mux.HandleFunc("/api/v1/admin/integrations", s.handleIntegrations)
	mux.HandleFunc("/api/v1/admin/integrations/", s.handleIntegrations)
}
func (s *state) startFederation(w http.ResponseWriter, r *http.Request, provider string) {
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	s.mu.Lock()
	c := s.identityConfigurationLocked()
	s.mu.Unlock()
	if (provider == "oidc" && !c.OIDC.Enabled) || (provider == "saml" && !c.SAML.Enabled) {
		identityUnavailable(w)
		return
	}
	stateToken, e := newSessionToken()
	if e != nil {
		identityUnavailable(w)
		return
	}
	nonce, e := newSessionToken()
	if e != nil {
		identityUnavailable(w)
		return
	}
	flow := federationFlow{Provider: provider, Nonce: nonce, ExpiresAt: time.Now().Add(10 * time.Minute), ConfigurationVersion: c.Version}
	var redirect string
	if provider == "oidc" {
		ctx := oidc.ClientContext(r.Context(), sysIdentityHTTPClient(c))
		p, err := oidc.NewProvider(ctx, c.OIDC.IssuerURL)
		if err != nil {
			identityUnavailable(w)
			return
		}
		endpoint := p.Endpoint()
		if !sameOrigin(endpoint.AuthURL, c.OIDC.IssuerURL) || !sameOrigin(endpoint.TokenURL, c.OIDC.IssuerURL) {
			identityUnavailable(w)
			return
		}
		flow.Verifier = oauth2.GenerateVerifier()
		conf := oauth2.Config{ClientID: c.OIDC.ClientID, ClientSecret: c.OIDC.ClientSecret, RedirectURL: strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/api/v1/auth/oidc/callback", Endpoint: endpoint, Scopes: []string{oidc.ScopeOpenID, "profile", "email"}}
		redirect = conf.AuthCodeURL(stateToken, oidc.Nonce(nonce), oauth2.S256ChallengeOption(flow.Verifier))
	} else {
		sp, err := newSYSServiceProvider(r.Context(), c)
		if err != nil {
			identityUnavailable(w)
			return
		}
		req, err := sp.MakeAuthenticationRequest(sp.GetSSOBindingLocation(saml.HTTPRedirectBinding), saml.HTTPRedirectBinding, saml.HTTPPostBinding)
		if err != nil {
			identityUnavailable(w)
			return
		}
		flow.RequestID = req.ID
		target, err := req.Redirect(stateToken, sp)
		if err != nil {
			identityUnavailable(w)
			return
		}
		redirect = target.String()
	}
	s.mu.Lock()
	saveIdentityValueLocked(s, identityKey("flow", stateToken), flow)
	s.mu.Unlock()
	identityFlowCookie(w, stateToken)
	http.Redirect(w, r, redirect, http.StatusFound)
}
func (s *state) identityFlowLocked(token, provider string) (federationFlow, bool) {
	var flow federationFlow
	if token == "" || json.Unmarshal([]byte(s.values[identityKey("flow", token)]), &flow) != nil || flow.Provider != provider || !time.Now().Before(flow.ExpiresAt) {
		return flow, false
	}
	return flow, flow.ConfigurationVersion == s.identityConfigurationLocked().Version
}
func (s *state) oidcCallback(w http.ResponseWriter, r *http.Request) {
	if !requireMethod(w, r, http.MethodGet) {
		return
	}
	stateToken := r.URL.Query().Get("state")
	cookie, e := r.Cookie("city311_auth_flow")
	if e != nil || cookie.Value != stateToken || stateToken == "" {
		identityRejected(w)
		return
	}
	s.mu.Lock()
	flow, ok := s.identityFlowLocked(stateToken, "oidc")
	c := s.identityConfigurationLocked()
	s.mu.Unlock()
	if !ok || !c.OIDC.Enabled || r.URL.Query().Get("code") == "" || r.URL.Query().Get("error") != "" {
		identityRejected(w)
		return
	}
	ctx := oidc.ClientContext(r.Context(), sysIdentityHTTPClient(c))
	p, err := oidc.NewProvider(ctx, c.OIDC.IssuerURL)
	if err != nil {
		identityUnavailable(w)
		return
	}
	endpoint := p.Endpoint()
	if !sameOrigin(endpoint.TokenURL, c.OIDC.IssuerURL) {
		identityUnavailable(w)
		return
	}
	endpoint.AuthStyle = oauth2.AuthStyleInParams
	conf := oauth2.Config{ClientID: c.OIDC.ClientID, ClientSecret: c.OIDC.ClientSecret, RedirectURL: strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/api/v1/auth/oidc/callback", Endpoint: endpoint}
	token, err := conf.Exchange(ctx, r.URL.Query().Get("code"), oauth2.VerifierOption(flow.Verifier))
	if err != nil {
		identityUnavailable(w)
		return
	}
	raw, ok := token.Extra("id_token").(string)
	if !ok {
		identityRejected(w)
		return
	}
	verified, err := p.Verifier(&oidc.Config{ClientID: c.OIDC.ClientID}).Verify(ctx, raw)
	if err != nil || verified.Nonce != flow.Nonce {
		identityRejected(w)
		return
	}
	var claims map[string]json.RawMessage
	if verified.Claims(&claims) != nil {
		identityRejected(w)
		return
	}
	for _, required := range []string{"sub", "email", "email_verified", "name", "actor_type", "department_codes", "district_codes", "roles"} {
		if _, present := claims[required]; !present {
			identityRejected(w)
			return
		}
	}
	var emailVerified bool
	if json.Unmarshal(claims["email_verified"], &emailVerified) != nil || !emailVerified {
		identityRejected(w)
		return
	}
	v := federatedIdentity{Provider: "oidc"}
	fields := map[string]*string{"sub": &v.Subject, "email": &v.Email, "name": &v.Name, "actor_type": &v.ActorType}
	for key, out := range fields {
		if json.Unmarshal(claims[key], out) != nil {
			identityRejected(w)
			return
		}
	}
	for key, out := range map[string]*[]string{"department_codes": &v.Departments, "district_codes": &v.Districts, "roles": &v.Roles} {
		if json.Unmarshal(claims[key], out) != nil || *out == nil {
			identityRejected(w)
			return
		}
	}
	if validateFederatedIdentity(v) != nil {
		identityRejected(w)
		return
	}
	s.mu.Lock()
	_, ok = s.identityFlowLocked(stateToken, "oidc")
	if ok {
		delete(s.values, identityKey("flow", stateToken))
		s.saveLocked()
	}
	s.mu.Unlock()
	if !ok {
		identityRejected(w)
		return
	}
	s.completeFederatedIdentity(w, r, v)
}
func newSYSServiceProvider(ctx context.Context, c sysIdentityConfiguration) (*saml.ServiceProvider, error) {
	client := sysIdentityHTTPClient(c)
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, c.SAML.MetadataURL, nil)
	if err != nil {
		return nil, err
	}
	resp, err := client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return nil, errors.New("identity metadata unavailable")
	}
	body, err := io.ReadAll(io.LimitReader(resp.Body, 2<<20))
	if err != nil {
		return nil, err
	}
	metadata, err := samlsp.ParseMetadata(body)
	if err != nil {
		return nil, err
	}
	callback, err := url.Parse(strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/api/v1/auth/saml/callback")
	if err != nil {
		return nil, err
	}
	sp := &saml.ServiceProvider{EntityID: c.SAML.EntityID, AcsURL: *callback, MetadataURL: *callback, IDPMetadata: metadata, HTTPClient: client, AuthnNameIDFormat: saml.PersistentNameIDFormat, AllowIDPInitiated: false}
	if !sameOrigin(sp.GetSSOBindingLocation(saml.HTTPRedirectBinding), c.SAML.MetadataURL) {
		return nil, errors.New("SAML destination outside City origin")
	}
	return sp, nil
}
func (s *state) samlCallback(w http.ResponseWriter, r *http.Request) {
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	r.Body = http.MaxBytesReader(w, r.Body, 2<<20)
	if r.ParseForm() != nil {
		identityRejected(w)
		return
	}
	token := r.Form.Get("RelayState")
	s.mu.Lock()
	flow, ok := s.identityFlowLocked(token, "saml")
	c := s.identityConfigurationLocked()
	s.mu.Unlock()
	if !ok || !c.SAML.Enabled {
		identityRejected(w)
		return
	}
	sp, err := newSYSServiceProvider(r.Context(), c)
	if err != nil {
		identityUnavailable(w)
		return
	}
	assertion, err := sp.ParseResponse(r, []string{flow.RequestID})
	if err != nil {
		identityRejected(w)
		return
	}
	v, err := samlIdentity(assertion)
	if err != nil {
		identityRejected(w)
		return
	}
	s.mu.Lock()
	_, ok = s.identityFlowLocked(token, "saml")
	if ok {
		delete(s.values, identityKey("flow", token))
		s.saveLocked()
	}
	s.mu.Unlock()
	if !ok {
		identityRejected(w)
		return
	}
	s.completeFederatedIdentity(w, r, v)
}
func samlIdentity(assertion *saml.Assertion) (federatedIdentity, error) {
	v := federatedIdentity{Provider: "saml"}
	// The protocol library verifies signatures and SAML conditions. Apply the
	// delivery's actual expiry boundary as well, rather than relying on clock skew.
	if assertion.Conditions == nil || assertion.Conditions.NotOnOrAfter.IsZero() || !time.Now().Before(assertion.Conditions.NotOnOrAfter) {
		return v, errors.New("expired identity assertion")
	}
	if assertion.Subject == nil || assertion.Subject.NameID == nil || assertion.Subject.NameID.Format != string(saml.PersistentNameIDFormat) {
		return v, errors.New("persistent subject is required")
	}
	v.Subject = assertion.Subject.NameID.Value
	attributes := map[string][]string{}
	for _, statement := range assertion.AttributeStatements {
		for _, a := range statement.Attributes {
			if _, exists := attributes[a.Name]; !exists {
				attributes[a.Name] = []string{}
			}
			for _, value := range a.Values {
				attributes[a.Name] = append(attributes[a.Name], value.Value)
			}
		}
	}
	for _, name := range []string{"email", "displayName", "actorType", "departmentCodes", "districtCodes", "roles"} {
		if _, ok := attributes[name]; !ok {
			return v, errors.New("missing required identity attribute")
		}
	}
	for key, out := range map[string]*string{"email": &v.Email, "displayName": &v.Name, "actorType": &v.ActorType} {
		if len(attributes[key]) != 1 {
			return v, errors.New("ambiguous identity attribute")
		}
		*out = attributes[key][0]
	}
	v.Departments = attributes["departmentCodes"]
	v.Districts = attributes["districtCodes"]
	v.Roles = attributes["roles"]
	// Keycloak exports a multi-value user attribute either as multiple AttributeValue
	// elements or one comma-separated value, depending on the mapper configuration.
	flatten := func(values []string) []string {
		out := []string{}
		for _, value := range values {
			for _, part := range strings.Split(value, ",") {
				if part = strings.TrimSpace(part); part != "" {
					out = append(out, part)
				}
			}
		}
		return out
	}
	v.Departments = flatten(v.Departments)
	v.Districts = flatten(v.Districts)
	v.Roles = flatten(v.Roles)
	return v, validateFederatedIdentity(v)
}
func validateFederatedIdentity(v federatedIdentity) error {
	if v.Subject == "" || v.Name == "" || (v.ActorType != "staff" && v.ActorType != "constituent") {
		return errors.New("invalid identity")
	}
	email, e := mail.ParseAddress(v.Email)
	if e != nil || email.Address != v.Email {
		return errors.New("invalid verified email")
	}
	if v.ActorType == "staff" {
		if len(v.Roles) == 0 || len(v.Departments) == 0 {
			return errors.New("staff memberships required")
		}
		for _, role := range v.Roles {
			switch role {
			case "service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer":
			default:
				return errors.New("invalid staff role")
			}
		}
	}
	for _, department := range v.Departments {
		switch department {
		case "PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES":
		default:
			return errors.New("invalid department")
		}
	}
	for _, district := range v.Districts {
		switch district {
		case "NORTH", "CENTRAL", "SOUTH":
		default:
			return errors.New("invalid district")
		}
	}
	return nil
}
func (s *state) completeFederatedIdentity(w http.ResponseWriter, r *http.Request, v federatedIdentity) {
	if validateFederatedIdentity(v) != nil {
		identityRejected(w)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	key := identityBindingKey(v.Provider, v.Subject)
	actor := s.values[key]
	if actor != "" {
		if !s.users[actor].Active {
			identityRejected(w)
			return
		}
		s.issueFederatedSessionLocked(w, actor)
		return
	}
	matches := []user{}
	for _, account := range s.users {
		if strings.EqualFold(account.Email, v.Email) {
			matches = append(matches, account)
		}
	}
	if len(matches) > 1 {
		identityRejected(w)
		return
	}
	if len(matches) == 1 {
		account := matches[0]
		if !account.Active {
			identityRejected(w)
			return
		}
		token, e := newSessionToken()
		if e != nil {
			identityUnavailable(w)
			return
		}
		saveIdentityValueLocked(s, identityLinkKey(token), pendingIdentityLink{Identity: v, AccountID: account.ID, AccountEmail: account.Email, ExpiresAt: time.Now().Add(15 * time.Minute)})
		jsonResponse(w, 200, map[string]any{"link_pending": true, "link_token": token, "display_name": account.DisplayName})
		return
	}
	id, e := newSessionToken()
	if e != nil {
		identityUnavailable(w)
		return
	}
	actor = strings.ToLower(v.Email)
	roles := append([]string{}, v.Roles...)
	configuration := s.identityConfigurationLocked()
	if v.ActorType == "staff" {
		mapped := []string{}
		seen := map[string]bool{}
		for _, role := range roles {
			if target := configuration.RoleMappings[role]; target != "" {
				role = target
			}
			if !seen[role] {
				mapped = append(mapped, role)
				seen[role] = true
			}
		}
		roles = mapped
	}
	if v.ActorType == "constituent" {
		roles = []string{"constituent"}
	}
	account := user{ID: id, Email: actor, DisplayName: v.Name, ActorType: v.ActorType, Roles: roles, Departments: append([]string{}, v.Departments...), Districts: append([]string{}, v.Districts...), PreferredLanguage: "EN", Active: true, CreatedAt: time.Now().UTC().Format(time.RFC3339Nano)}
	if v.ActorType == "constituent" {
		account.ContactCategory = "RESIDENT"
	}
	s.users[actor] = account
	s.values[key] = actor
	s.recordLocked(actor, id, "account.created", nil)
	s.recordLocked(actor, id, "identity.bound", map[string]string{"provider": v.Provider})
	s.issueFederatedSessionLocked(w, actor)
}
func (s *state) issueFederatedSessionLocked(w http.ResponseWriter, actor string) {
	token, e := newSessionToken()
	if e != nil {
		identityUnavailable(w)
		return
	}
	now := time.Now()
	s.sessions[token] = actor
	s.sessionTimes[token] = sessionLifetime{CreatedAt: now, LastUsed: now}
	s.saveLocked()
	http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: token, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
	jsonResponse(w, 200, s.sessionProjection(actor))
}
func (s *state) handleAccountLink(w http.ResponseWriter, r *http.Request, decline bool) {
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	var input struct {
		Token string `json:"link_token"`
	}
	if json.NewDecoder(io.LimitReader(r.Body, 64<<10)).Decode(&input) != nil {
		sysValidationError(w, "link_token", "INVALID_VALUE")
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	key := identityLinkKey(input.Token)
	var pending pendingIdentityLink
	if input.Token == "" || json.Unmarshal([]byte(s.values[key]), &pending) != nil || !time.Now().Before(pending.ExpiresAt) {
		sysValidationError(w, "link_token", "INVALID_VALUE")
		return
	}
	account, ok := s.users[pending.AccountEmail]
	if !ok || account.ID != pending.AccountID || !account.Active {
		sysValidationError(w, "link_token", "INVALID_VALUE")
		return
	}
	binding := identityBindingKey(pending.Identity.Provider, pending.Identity.Subject)
	if existing := s.values[binding]; existing != "" {
		sysValidationError(w, "link_token", "INVALID_VALUE")
		return
	}
	delete(s.values, key)
	if decline {
		s.saveLocked()
		jsonResponse(w, 200, map[string]string{"status": "declined"})
		return
	}
	s.values[binding] = pending.AccountEmail
	s.recordLocked(pending.AccountEmail, pending.AccountID, "identity.bound", map[string]string{"provider": pending.Identity.Provider})
	s.issueFederatedSessionLocked(w, pending.AccountEmail)
}
func (s *state) handleIdentityConfiguration(w http.ResponseWriter, r *http.Request) {
	s.mu.Lock()
	defer s.mu.Unlock()
	actor, ok := requireRoleLocked(w, r, s, "platform_administrator")
	if !ok {
		return
	}
	c := s.identityConfigurationLocked()
	switch r.Method {
	case http.MethodGet:
		jsonResponse(w, 200, identityPublicConfiguration(c))
	case http.MethodPatch:
		if !identityExpectedVersion(w, r, c.Version) {
			return
		}
		var patch map[string]json.RawMessage
		if json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&patch) != nil {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		next := c
		for key, value := range patch {
			switch key {
			case "oidc":
				if json.Unmarshal(value, &next.OIDC) != nil {
					sysValidationError(w, key, "INVALID_VALUE")
					return
				}
			case "saml":
				if json.Unmarshal(value, &next.SAML) != nil {
					sysValidationError(w, key, "INVALID_VALUE")
					return
				}
			case "role_mappings":
				var mappings map[string]string
				if json.Unmarshal(value, &mappings) != nil || mappings == nil {
					sysValidationError(w, key, "INVALID_VALUE")
					return
				}
				next.RoleMappings = mappings
			default:
				sysValidationError(w, key, "INVALID_VALUE")
				return
			}
		}
		if next.OIDC.ClientID == "" || next.SAML.EntityID == "" || !validWebURL(next.OIDC.IssuerURL, false) || !validSAMLMetadataURL(next.SAML.MetadataURL) || !allowedIdentityURL(next.OIDC.IssuerURL) || !allowedIdentityURL(next.SAML.MetadataURL) {
			sysValidationError(w, "identity", "INVALID_VALUE")
			return
		}
		for source, target := range next.RoleMappings {
			v := federatedIdentity{Subject: "validation", Email: "validation@city.example", Name: "validation", ActorType: "staff", Departments: []string{"STREETS"}, Roles: []string{target}}
			original := v
			original.Roles = []string{source}
			if validateFederatedIdentity(original) != nil || validateFederatedIdentity(v) != nil {
				sysValidationError(w, "role_mappings", "INVALID_VALUE")
				return
			}
		}
		next.Version++
		saveIdentityValueLocked(s, "identity/configuration", next)
		s.recordLocked(actor, "identity", "identity.configuration_changed", nil)
		event := &s.audit[len(s.audit)-1]
		before, after := identityPublicConfiguration(c), identityPublicConfiguration(next)
		event.Before, event.After = map[string]any{}, map[string]any{}
		for field, value := range after {
			old, _ := json.Marshal(before[field])
			current, _ := json.Marshal(value)
			if string(old) != string(current) {
				event.Before[field], event.After[field] = before[field], value
			}
		}
		s.saveLocked()
		jsonResponse(w, 200, identityPublicConfiguration(next))
	default:
		requireMethod(w, r, http.MethodGet)
	}
}
func identityExpectedVersion(w http.ResponseWriter, r *http.Request, version int) bool {
	v := r.Header.Get("If-Match")
	if !quotedVersion.MatchString(v) {
		apiError(w, 428, "EXPECTED_VERSION_REQUIRED", "expected version is required", false)
		return false
	}
	if v != fmt.Sprintf("\"%d\"", version) {
		jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "record version changed", "retryable": false, "current_version": version})
		return false
	}
	return true
}
func (s *state) handleIntegrations(w http.ResponseWriter, r *http.Request) {
	s.mu.Lock()
	actor, ok := requireRoleLocked(w, r, s, "platform_administrator")
	c := s.identityConfigurationLocked()
	s.mu.Unlock()
	if !ok {
		return
	}
	path := strings.TrimPrefix(r.URL.Path, "/api/v1/admin/integrations")
	parts := strings.Split(strings.Trim(path, "/"), "/")
	if path == "" || path == "/" {
		if !requireMethod(w, r, "GET") {
			return
		}
		jsonResponse(w, 200, map[string]any{"items": []any{s.integrationRepresentation(r.Context(), "mail", c), s.integrationRepresentation(r.Context(), "identity", c)}})
		return
	}
	id := parts[0]
	if id != "mail" && id != "identity" {
		apiError(w, 404, "NOT_FOUND", "integration was not found", false)
		return
	}
	if len(parts) == 1 {
		if !requireMethod(w, r, "GET") {
			return
		}
		jsonResponse(w, 200, s.integrationRepresentation(r.Context(), id, c))
		return
	}
	if len(parts) != 2 || parts[1] != "rotate" {
		apiError(w, 404, "NOT_FOUND", "integration operation was not found", false)
		return
	}
	if !requireMethod(w, r, "POST") {
		return
	}
	s.mu.Lock()
	version := s.integrationVersion(id)
	if !identityExpectedVersion(w, r, version) {
		s.mu.Unlock()
		return
	}
	s.mu.Unlock()
	credential, e := newSessionToken()
	if e != nil {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "credential unavailable", true)
		return
	}
	s.mu.Lock()
	if id == "identity" {
		current := s.identityConfigurationLocked()
		current.OIDC.ClientSecret = credential
		current.Version++
		saveIdentityValueLocked(s, "identity/configuration", current)
	} else {
		s.values["mail/credential"] = credential
		s.saveLocked()
	}
	s.values["data-integration-version/"+id] = fmt.Sprint(version + 1)
	s.values["identity/integration-rotation/"+id] = time.Now().UTC().Format(time.RFC3339Nano)
	s.recordLocked(actor, id, "integration.rotated", map[string]string{"kind": strings.ToUpper(id)})
	s.mu.Unlock()
	jsonResponse(w, 200, map[string]any{"integration_id": id, "kind": strings.ToUpper(id), "credential": credential, "credential_configured": true, "version": version + 1})
}
func (s *state) integrationRepresentation(ctx context.Context, id string, c sysIdentityConfiguration) map[string]any {
	status := "UNAVAILABLE"
	configuration := map[string]any{}
	if id == "identity" {
		configuration = identityPublicConfiguration(c)
		client := sysIdentityHTTPClient(c)
		req, e := http.NewRequestWithContext(ctx, "GET", strings.TrimRight(c.OIDC.IssuerURL, "/")+"/.well-known/openid-configuration", nil)
		if e == nil {
			resp, e := client.Do(req)
			if e == nil {
				resp.Body.Close()
				if resp.StatusCode == 200 {
					status = "REACHABLE"
				}
			}
		}
	} else {
		configuration = map[string]any{"smtp_addr": os.Getenv("MAIL_SMTP_ADDR"), "sender": os.Getenv("MAIL_SENDER"), "username_configured": os.Getenv("MAIL_SMTP_USERNAME") != "", "password_configured": true}
		dialer := net.Dialer{Timeout: time.Second}
		conn, e := dialer.DialContext(ctx, "tcp", os.Getenv("MAIL_SMTP_ADDR"))
		if e == nil {
			conn.Close()
			status = "REACHABLE"
		}
	}
	authentication := "UNVERIFIED"
	s.mu.Lock()
	rotated := s.values["identity/integration-rotation/"+id] != ""
	s.mu.Unlock()
	if rotated {
		authentication = "CITY_CONFIGURATION_REQUIRED"
	}
	return map[string]any{"integration_id": id, "kind": strings.ToUpper(id), "connection_status": status, "authentication_status": authentication, "configuration": configuration, "version": s.integrationVersion(id)}
}

// Keeping the digest helper local makes flow/token values absent from stored row
// identifiers and from all public representations except issuance responses.
func federationChallenge(verifier string) string {
	digest := sha256.Sum256([]byte(verifier))
	return base64.RawURLEncoding.EncodeToString(digest[:])
}

func (s *state) integrationVersion(id string) int {
	v := 1
	fmt.Sscan(s.values["data-integration-version/"+id], &v)
	return v
}
