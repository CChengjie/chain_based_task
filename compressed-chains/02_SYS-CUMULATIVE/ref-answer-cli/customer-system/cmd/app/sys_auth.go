package main

import (
	"context"
	"encoding/xml"
	"errors"
	"github.com/coreos/go-oidc/v3/oidc"
	"github.com/crewjam/saml"
	"golang.org/x/oauth2"
	"io"
	"net"
	"net/http"
	"net/url"
	"strings"
	"time"
)

type restrictedTransport struct {
	origins map[string]bool
	base    *http.Transport
}

func (t restrictedTransport) RoundTrip(r *http.Request) (*http.Response, error) {
	if !t.origins[r.URL.Scheme+"://"+r.URL.Host] {
		return nil, errors.New("destination not permitted")
	}
	return t.base.RoundTrip(r)
}
func (s *state) identityClient() *http.Client {
	origins := map[string]bool{}
	for _, k := range []string{"OIDC_ISSUER_URL", "SAML_METADATA_URL"} {
		u, _ := url.Parse(s.config.Extra[k])
		if u != nil {
			origins[u.Scheme+"://"+u.Host] = true
		}
	}
	return &http.Client{Timeout: 2 * time.Second, Transport: restrictedTransport{origins, &http.Transport{DialContext: (&net.Dialer{Timeout: 2 * time.Second}).DialContext, TLSHandshakeTimeout: 2 * time.Second}}, CheckRedirect: func(r *http.Request, via []*http.Request) error {
		if len(via) > 3 || !origins[r.URL.Scheme+"://"+r.URL.Host] {
			return errors.New("redirect not permitted")
		}
		return nil
	}}
}
func unavailable(w http.ResponseWriter) {
	apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identity provider is unavailable", true)
}
func invalidAssertion(w http.ResponseWriter) {
	apiError(w, 401, "UNAUTHENTICATED", "identity assertion is invalid", false)
}
func (s *state) samlProvider(ctx context.Context) (*saml.ServiceProvider, error) {
	client := s.identityClient()
	req, e := http.NewRequestWithContext(ctx, "GET", s.config.Extra["SAML_METADATA_URL"], nil)
	if e != nil {
		return nil, e
	}
	res, e := client.Do(req)
	if e != nil {
		return nil, e
	}
	defer res.Body.Close()
	if res.StatusCode != 200 {
		return nil, errors.New("metadata unavailable")
	}
	b, e := io.ReadAll(io.LimitReader(res.Body, 2<<20))
	if e != nil {
		return nil, e
	}
	var metadata saml.EntityDescriptor
	if e = xml.Unmarshal(b, &metadata); e != nil {
		return nil, e
	}
	acs, _ := url.Parse(s.config.BaseURL + "/api/v1/auth/saml/callback")
	return &saml.ServiceProvider{EntityID: s.config.Extra["SAML_ENTITY_ID"], AcsURL: *acs, MetadataURL: *acs, IDPMetadata: &metadata, AuthnNameIDFormat: saml.PersistentNameIDFormat, HTTPClient: client}, nil
}
func (s *state) auth(d *Data, w http.ResponseWriter, r *http.Request) {
	path := r.URL.Path
	op := r.PathValue("operation")
	if strings.Contains(path, "password-reset") {
		if !requireMethod(w, r, "POST") {
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		if op == "request" {
			a := d.findLogin(str(b, "email"))
			if a != nil && a.Active && strings.EqualFold(a.Email, str(b, "email")) {
				for k, t := range d.Tokens {
					if t.Provider == "reset" && t.Account == a.ID {
						delete(d.Tokens, k)
					}
				}
				token := randomID()
				d.Tokens[digest(token)] = Token{Account: a.ID, Provider: "reset", Expires: time.Now().Add(15 * time.Minute)}
				s.securityMail(d, r, a, "account.password_reset.request", token)
			}
			jsonResponse(w, 202, object{"accepted": true})
			return
		}
		if op != "confirm" {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		key := digest(str(b, "token"))
		t, ok := d.Tokens[key]
		if !ok || t.Provider != "reset" {
			apiError(w, 422, "INVALID_RESET_TOKEN", "invalid reset token", false)
			return
		}
		if time.Now().After(t.Expires) {
			apiError(w, 422, "EXPIRED_RESET_TOKEN", "reset token expired", false)
			return
		}
		a := d.Accounts[t.Account]
		if a == nil || !a.Active {
			apiError(w, 422, "INVALID_RESET_TOKEN", "invalid reset token", false)
			return
		}
		if code := passwordCode(str(b, "new_password")); code != "" {
			validation(w, "new_password", code)
			return
		}
		a.Password = passwordHash(str(b, "new_password"))
		delete(d.Tokens, key)
		d.revoke(a.ID, "")
		d.event(r, a, "ACCOUNT", a.ID, "PASSWORD_RESET", nil, nil, a.Departments, a.Districts)
		s.securityMail(d, r, a, "account.password_reset.completed", "")
		jsonResponse(w, 200, object{"updated": true})
		return
	}
	if strings.Contains(path, "account-link") {
		if !requireMethod(w, r, "POST") {
			return
		}
		if op != "confirm" && op != "decline" {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		key := digest(str(b, "link_token"))
		t, ok := d.Tokens[key]
		if !ok || !strings.HasPrefix(t.Provider, "link:") || time.Now().After(t.Expires) {
			validation(w, "link_token", "INVALID_VALUE")
			return
		}
		a := d.Accounts[t.Account]
		if a == nil || !a.Active {
			validation(w, "link_token", "INVALID_VALUE")
			return
		}
		delete(d.Tokens, key)
		if op == "decline" {
			jsonResponse(w, 200, object{"declined": true})
			return
		}
		binding := strings.TrimPrefix(t.Provider, "link:") + ":" + t.Subject
		if existing := d.Bindings[binding]; existing != "" && existing != a.ID {
			validation(w, "link_token", "INVALID_VALUE")
			return
		}
		d.Bindings[binding] = a.ID
		d.event(r, a, "ACCOUNT", a.ID, "FEDERATED_IDENTITY_BOUND", nil, object{"provider": strings.TrimPrefix(t.Provider, "link:")}, a.Departments, a.Districts)
		s.session(d, w, a)
		return
	}
	provider := r.PathValue("provider")
	if strings.Contains(path, "/oidc/") {
		provider = "oidc"
	}
	if strings.Contains(path, "/saml/") {
		provider = "saml"
	}
	if provider != "oidc" && provider != "saml" {
		apiError(w, 404, "NOT_FOUND", "provider not found", false)
		return
	}
	settings, _ := d.Identity[provider].(map[string]any)
	if settings["enabled"] == false {
		apiError(w, 403, "FORBIDDEN", "provider disabled", false)
		return
	}
	start := strings.HasSuffix(path, "/start")
	if provider == "oidc" {
		if !requireMethod(w, r, "GET") {
			return
		}
		ctx := oidc.ClientContext(r.Context(), s.identityClient())
		p, e := oidc.NewProvider(ctx, s.config.Extra["OIDC_ISSUER_URL"])
		if e != nil {
			unavailable(w)
			return
		}
		conf := oauth2.Config{ClientID: s.config.Extra["OIDC_CLIENT_ID"], ClientSecret: s.config.Extra["OIDC_CLIENT_SECRET"], Endpoint: p.Endpoint(), RedirectURL: s.config.BaseURL + "/api/v1/auth/oidc/callback", Scopes: []string{"openid", "profile", "email"}}
		if start {
			state, nonce, verifier := randomID(), randomID(), randomID()
			d.Tokens[digest(state)] = Token{Provider: "oidc", Nonce: nonce, Verifier: verifier, Expires: time.Now().Add(15 * time.Minute)}
			http.SetCookie(w, &http.Cookie{Name: "city311_auth_state", Value: state, Path: "/api/v1/auth", HttpOnly: true, Secure: strings.HasPrefix(s.config.BaseURL, "https:"), SameSite: http.SameSiteLaxMode, MaxAge: 900})
			http.Redirect(w, r, conf.AuthCodeURL(state, oidc.Nonce(nonce), oauth2.S256ChallengeOption(verifier)), 302)
			return
		}
		state := r.URL.Query().Get("state")
		key := digest(state)
		t, ok := d.Tokens[key]
		cookie, ce := r.Cookie("city311_auth_state")
		if !ok || t.Provider != "oidc" || time.Now().After(t.Expires) || ce != nil || cookie.Value != state {
			invalidAssertion(w)
			return
		}
		delete(d.Tokens, key)
		tok, e := conf.Exchange(ctx, r.URL.Query().Get("code"), oauth2.VerifierOption(t.Verifier))
		if e != nil {
			var oe *oauth2.RetrieveError
			if errors.As(e, &oe) && oe.Response.StatusCode < 500 {
				invalidAssertion(w)
			} else {
				unavailable(w)
			}
			return
		}
		raw, ok := tok.Extra("id_token").(string)
		if !ok {
			invalidAssertion(w)
			return
		}
		verified, e := p.Verifier(&oidc.Config{ClientID: conf.ClientID}).Verify(ctx, raw)
		if e != nil || verified.Nonce != t.Nonce {
			invalidAssertion(w)
			return
		}
		claims := object{}
		if verified.Claims(&claims) != nil {
			invalidAssertion(w)
			return
		}
		for _, k := range []string{"sub", "email", "email_verified", "name", "actor_type", "department_codes", "district_codes", "roles"} {
			if _, ok := claims[k]; !ok {
				invalidAssertion(w)
				return
			}
		}
		if claims["email_verified"] != true {
			invalidAssertion(w)
			return
		}
		s.federated(d, w, r, "oidc", str(claims, "sub"), claims)
		return
	}
	if start {
		if !requireMethod(w, r, "GET") {
			return
		}
	} else {
		if !requireMethod(w, r, "POST") {
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, 2<<20)
		if r.ParseForm() != nil {
			invalidAssertion(w)
			return
		}
	}
	sp, e := s.samlProvider(r.Context())
	if e != nil {
		unavailable(w)
		return
	}
	if start {
		destination := sp.GetSSOBindingLocation(saml.HTTPRedirectBinding)
		if destination == "" {
			unavailable(w)
			return
		}
		u, _ := url.Parse(destination)
		allowed, _ := url.Parse(s.config.Extra["SAML_METADATA_URL"])
		if u == nil || u.Host != allowed.Host || u.Scheme != allowed.Scheme {
			unavailable(w)
			return
		}
		req, e := sp.MakeAuthenticationRequest(destination, saml.HTTPRedirectBinding, saml.HTTPPostBinding)
		if e != nil {
			unavailable(w)
			return
		}
		relay := randomID()
		d.Tokens[digest(relay)] = Token{Provider: "saml", RequestID: req.ID, Expires: time.Now().Add(15 * time.Minute)}
		redirect, e := req.Redirect(relay, sp)
		if e != nil {
			unavailable(w)
			return
		}
		http.Redirect(w, r, redirect.String(), 302)
		return
	}
	key := digest(r.Form.Get("RelayState"))
	t, ok := d.Tokens[key]
	if !ok || t.Provider != "saml" || time.Now().After(t.Expires) {
		invalidAssertion(w)
		return
	}
	delete(d.Tokens, key)
	assertion, e := sp.ParseResponse(r, []string{t.RequestID})
	if e != nil || assertion.Subject == nil || assertion.Subject.NameID == nil || assertion.Subject.NameID.Format != string(saml.PersistentNameIDFormat) {
		invalidAssertion(w)
		return
	}
	claims := object{}
	mapping := map[string]string{"email": "email", "displayName": "name", "actorType": "actor_type", "departmentCodes": "department_codes", "districtCodes": "district_codes", "roles": "roles"}
	for _, statement := range assertion.AttributeStatements {
		for _, attr := range statement.Attributes {
			if k := mapping[attr.Name]; k != "" {
				values := []string{}
				for _, v := range attr.Values {
					values = append(values, v.Value)
				}
				if k == "roles" || strings.HasSuffix(k, "_codes") {
					claims[k] = values
				} else if len(values) == 1 {
					claims[k] = values[0]
				}
			}
		}
	}
	for _, k := range mapping {
		if _, ok := claims[k]; !ok {
			invalidAssertion(w)
			return
		}
	}
	s.federated(d, w, r, "saml", assertion.Subject.NameID.Value, claims)
}
func (s *state) federated(d *Data, w http.ResponseWriter, r *http.Request, provider, subject string, c object) {
	typ := str(c, "actor_type")
	roles, validRoles := claimList(c["roles"])
	deps, validDeps := claimList(c["department_codes"])
	dists, validDists := claimList(c["district_codes"])
	if !validRoles || !validDeps || !validDists {
		invalidAssertion(w)
		return
	}
	if subject == "" || !validEmail(str(c, "email")) || str(c, "name") == "" || (typ != "staff" && typ != "constituent") {
		invalidAssertion(w)
		return
	}
	if typ == "staff" {
		if len(roles) == 0 || len(deps) == 0 {
			invalidAssertion(w)
			return
		}
		for _, v := range roles {
			if !contains(sysVocabs["actor_role"], v) {
				invalidAssertion(w)
				return
			}
		}
	} else {
		if len(roles) != 1 || roles[0] != "constituent" {
			invalidAssertion(w)
			return
		}
		deps = []string{}
		dists = []string{}
	}
	for _, v := range deps {
		if !contains(sysVocabs["department_code"], v) {
			invalidAssertion(w)
			return
		}
	}
	for _, v := range dists {
		if !contains(sysVocabs["district_code"], v) {
			invalidAssertion(w)
			return
		}
	}
	if typ == "staff" {
		if mappings, ok := d.Identity["role_mappings"].(map[string]any); ok {
			for i, role := range roles {
				if mapped := str(mappings, role); mapped != "" {
					roles[i] = mapped
				}
			}
		}
	}
	binding := provider + ":" + subject
	if id := d.Bindings[binding]; id != "" {
		a := d.Accounts[id]
		if a == nil || !a.Active {
			invalidAssertion(w)
			return
		}
		s.session(d, w, a)
		return
	}
	if a := d.findLogin(str(c, "email")); a != nil {
		if !a.Active {
			invalidAssertion(w)
			return
		}
		token := randomID()
		d.Tokens[digest(token)] = Token{Account: a.ID, Provider: "link:" + provider, Subject: subject, Expires: time.Now().Add(15 * time.Minute)}
		jsonResponse(w, 200, object{"link_pending": true, "link_token": token, "display_name": a.Name})
		return
	}
	a := &Account{ID: randomID(), Type: typ, Email: strings.ToLower(str(c, "email")), Name: str(c, "name"), Language: "EN", Active: true, Created: time.Now().UTC(), Roles: roles, Departments: deps, Districts: dists, Category: "RESIDENT"}
	d.Accounts[a.ID] = a
	d.Bindings[binding] = a.ID
	d.event(r, a, "ACCOUNT", a.ID, "ACCOUNT_CREATED", nil, object{"actor_type": typ}, deps, dists)
	d.event(r, a, "ACCOUNT", a.ID, "FEDERATED_IDENTITY_BOUND", nil, object{"provider": provider}, deps, dists)
	s.session(d, w, a)
}
func (s *state) adminConnections(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	if strings.HasSuffix(r.URL.Path, "/identity") {
		if r.Method == "GET" {
			jsonResponse(w, 200, d.Identity)
			return
		}
		if !requireMethod(w, r, "PATCH") {
			return
		}
		v := integer(d.Identity["version"])
		if !etag(w, r, v) {
			return
		}
		b := readBody(w, r)
		if b == nil {
			return
		}
		before := clone(d.Identity)
		for k, value := range b {
			if k == "role_mappings" {
				mapping, ok := value.(map[string]any)
				if !ok {
					validation(w, k, "INVALID_VALUE")
					return
				}
				for from, to := range mapping {
					if !contains(sysVocabs["actor_role"], from) || !contains(sysVocabs["actor_role"], toString(to)) {
						validation(w, k, "INVALID_VALUE")
						return
					}
				}
				continue
			}
			if k != "oidc" && k != "saml" {
				validation(w, k, "INVALID_VALUE")
				return
			}
			o, ok := value.(map[string]any)
			if !ok {
				validation(w, k, "INVALID_VALUE")
				return
			}
			for field, val := range o {
				if field != "enabled" {
					validation(w, field, "INVALID_VALUE")
					return
				}
				if _, ok := val.(bool); !ok {
					validation(w, field, "INVALID_VALUE")
					return
				}
			}
		}
		for k, val := range b {
			if k == "role_mappings" {
				d.Identity[k] = val
			} else {
				for f, v := range val.(map[string]any) {
					d.Identity[k].(map[string]any)[f] = v
				}
			}
		}
		d.Identity["version"] = v + 1
		d.event(r, a, "IDENTITY", "identity", "IDENTITY_CONFIGURATION_CHANGED", before, clone(d.Identity), a.Departments, a.Districts)
		jsonResponse(w, 200, d.Identity)
		return
	}
	id := r.PathValue("id")
	if strings.HasSuffix(r.URL.Path, "/rotate") {
		if !requireMethod(w, r, "POST") {
			return
		}
		for _, item := range d.Integrations {
			if item["integration_id"] == id {
				credential := randomID()
				if d.IntegrationCredentials == nil {
					d.IntegrationCredentials = map[string]string{}
				}
				d.IntegrationCredentials[id] = digest(credential)
				item["credential_version"] = integer(item["credential_version"]) + 1
				d.event(r, a, "INTEGRATION", id, "INTEGRATION_ROTATED", nil, object{"credential_version": item["credential_version"]}, a.Departments, a.Districts)
				jsonResponse(w, 200, object{"integration_id": id, "rotated": true, "credential": credential, "credential_version": item["credential_version"]})
				return
			}
		}
		apiError(w, 404, "NOT_FOUND", "integration not found", false)
		return
	}
	if !requireMethod(w, r, "GET") {
		return
	}
	items := []object{}
	for _, item := range d.Integrations {
		if id != "" && item["integration_id"] != id {
			continue
		}
		o := clone(item)
		status := "UNAVAILABLE"
		if item["kind"] == "MAIL" {
			conn, e := net.DialTimeout("tcp", s.config.Extra["MAIL_SMTP_ADDR"], 500*time.Millisecond)
			if e == nil {
				status = "CONNECTED"
				conn.Close()
			}
		} else {
			req, _ := http.NewRequestWithContext(r.Context(), "GET", s.config.Extra["OIDC_ISSUER_URL"]+"/.well-known/openid-configuration", nil)
			res, e := s.identityClient().Do(req)
			if e == nil {
				if res.StatusCode == 200 {
					status = "CONNECTED"
				}
				res.Body.Close()
			}
		}
		o["connection_status"] = status
		items = append(items, o)
	}
	if id != "" {
		if len(items) == 0 {
			apiError(w, 404, "NOT_FOUND", "integration not found", false)
		} else {
			jsonResponse(w, 200, items[0])
		}
		return
	}
	jsonResponse(w, 200, object{"items": items})
}
func toString(v any) string { s, _ := v.(string); return s }

func claimList(value any) ([]string, bool) {
	switch v := value.(type) {
	case []string:
		return v, true
	case []any:
		result := []string{}
		for _, raw := range v {
			s, ok := raw.(string)
			if !ok {
				return nil, false
			}
			result = append(result, s)
		}
		return result, true
	default:
		return nil, false
	}
}
