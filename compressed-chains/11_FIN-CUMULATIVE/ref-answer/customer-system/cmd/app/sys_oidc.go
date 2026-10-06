package main

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/mail"
	"net/url"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

type sysOIDCDiscovery struct {
	Issuer                string `json:"issuer"`
	AuthorizationEndpoint string `json:"authorization_endpoint"`
	TokenEndpoint         string `json:"token_endpoint"`
	JWKSURI               string `json:"jwks_uri"`
}
type sysOIDCPending struct {
	State, Browser, Nonce, Verifier, Issuer, ClientID, Secret, RedirectURI string
	Expires                                                                time.Time
}
type sysVerifiedFederatedIdentity struct {
	Provider, Subject, Email, Name, ActorType string
	Issuer, SessionID                         string
	Departments, Districts, Roles             []string
}

func sysOIDCHTTPClient() *http.Client {
	return &http.Client{Timeout: 5 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
}
func sysOIDCSameOrigin(issuer, endpoint string) bool {
	a, e := url.Parse(issuer)
	if e != nil {
		return false
	}
	b, e := url.Parse(endpoint)
	return e == nil && (a.Scheme == "http" || a.Scheme == "https") && a.Scheme == b.Scheme && a.Host != "" && a.Host == b.Host && b.User == nil && b.Fragment == ""
}
func sysOIDCDiscover(ctx context.Context, issuer string, client *http.Client) (sysOIDCDiscovery, error) {
	var out sysOIDCDiscovery
	req, e := http.NewRequestWithContext(ctx, "GET", issuer+"/.well-known/openid-configuration", nil)
	if e != nil {
		return out, e
	}
	response, e := client.Do(req)
	if e != nil {
		return out, e
	}
	defer response.Body.Close()
	if response.StatusCode != 200 {
		return out, errors.New("provider discovery unavailable")
	}
	decoder := json.NewDecoder(io.LimitReader(response.Body, 1<<20))
	if decoder.Decode(&out) != nil {
		return out, errors.New("invalid provider discovery")
	}
	if out.Issuer != issuer || !sysOIDCSameOrigin(issuer, out.AuthorizationEndpoint) || !sysOIDCSameOrigin(issuer, out.TokenEndpoint) || !sysOIDCSameOrigin(issuer, out.JWKSURI) {
		return out, errors.New("untrusted provider discovery")
	}
	return out, nil
}
func sysFederationUnavailable(w http.ResponseWriter) {
	apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identity provider is unavailable", true)
}
func sysFederationDenied(w http.ResponseWriter) {
	apiError(w, 401, "UNAUTHENTICATED", "invalid federated identity", false)
}
func sysOIDCRandom() (string, error) {
	b := make([]byte, 32)
	if _, e := rand.Read(b); e != nil {
		return "", e
	}
	return base64.RawURLEncoding.EncodeToString(b), nil
}
func sysOIDCEqual(a, b string) bool {
	return len(a) == len(b) && subtle.ConstantTimeCompare([]byte(a), []byte(b)) == 1
}
func init() { registrations = append(registrations, registerSYSOIDC) }
func registerSYSOIDC(s *state, mux *http.ServeMux) {
	registerSYSOIDCBackchannelLogout(s, mux)
	pending := map[string]sysOIDCPending{}
	var lock sync.Mutex
	mux.HandleFunc("/api/v1/auth/oidc/start", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		identity, enabled := sysEffectiveIdentityClient(s)
		if !enabled {
			sysFederationDenied(w)
			return
		}
		client := sysOIDCHTTPClient()
		discovery, e := sysOIDCDiscover(r.Context(), identity.issuer, client)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		state, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		browser, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		nonce, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		verifier, e := sysOIDCRandom()
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		redirect := strings.TrimRight(os.Getenv("APP_BASE_URL"), "/") + "/api/v1/auth/oidc/callback"
		if _, e = validateHTTPURL(redirect); e != nil {
			sysFederationUnavailable(w)
			return
		}
		flow := sysOIDCPending{State: state, Browser: browser, Nonce: nonce, Verifier: verifier, Issuer: identity.issuer, ClientID: identity.staffID, Secret: identity.clientSecret, RedirectURI: redirect, Expires: time.Now().Add(10 * time.Minute)}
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
		pending[state] = flow
		lock.Unlock()
		challenge := sha256.Sum256([]byte(verifier))
		parameters := url.Values{"response_type": {"code"}, "client_id": {flow.ClientID}, "redirect_uri": {redirect}, "scope": {"openid profile email"}, "state": {state}, "nonce": {nonce}, "code_challenge_method": {"S256"}, "code_challenge": {base64.RawURLEncoding.EncodeToString(challenge[:])}}
		endpoint, _ := url.Parse(discovery.AuthorizationEndpoint)
		query := endpoint.Query()
		for key, values := range parameters {
			query[key] = values
		}
		endpoint.RawQuery = query.Encode()
		http.SetCookie(w, &http.Cookie{Name: "city311_oidc_flow", Value: browser, Path: "/api/v1/auth/oidc/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie(), MaxAge: 600})
		w.Header().Set("Cache-Control", "no-store")
		http.Redirect(w, r, endpoint.String(), 302)
	})
	mux.HandleFunc("/api/v1/auth/oidc/callback", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		state := r.URL.Query().Get("state")
		code := r.URL.Query().Get("code")
		cookie, e := r.Cookie("city311_oidc_flow")
		lock.Lock()
		flow, exists := pending[state]
		valid := exists && e == nil && sysOIDCEqual(flow.Browser, cookie.Value) && time.Now().Before(flow.Expires) && state != "" && code != "" && len(r.URL.Query()["state"]) == 1 && len(r.URL.Query()["code"]) == 1
		if valid {
			delete(pending, state)
		}
		lock.Unlock()
		if !valid {
			sysFederationDenied(w)
			return
		}
		http.SetCookie(w, &http.Cookie{Name: "city311_oidc_flow", Value: "", Path: "/api/v1/auth/oidc/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie(), MaxAge: -1})
		identity, enabled := sysEffectiveIdentityClient(s)
		if !enabled || identity.issuer != flow.Issuer || identity.staffID != flow.ClientID {
			sysFederationDenied(w)
			return
		}
		client := sysOIDCHTTPClient()
		discovery, e := sysOIDCDiscover(r.Context(), flow.Issuer, client)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		form := url.Values{"grant_type": {"authorization_code"}, "client_id": {flow.ClientID}, "code": {code}, "redirect_uri": {flow.RedirectURI}, "code_verifier": {flow.Verifier}}
		if flow.Secret != "" {
			form.Set("client_secret", flow.Secret)
		}
		req, e := http.NewRequestWithContext(r.Context(), "POST", discovery.TokenEndpoint, strings.NewReader(form.Encode()))
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
		response, e := client.Do(req)
		if e != nil {
			sysFederationUnavailable(w)
			return
		}
		defer response.Body.Close()
		if response.StatusCode >= 500 {
			sysFederationUnavailable(w)
			return
		}
		if response.StatusCode != 200 {
			sysFederationDenied(w)
			return
		}
		var tokens struct {
			IDToken string `json:"id_token"`
		}
		if json.NewDecoder(io.LimitReader(response.Body, 1<<20)).Decode(&tokens) != nil || tokens.IDToken == "" {
			sysFederationDenied(w)
			return
		}
		claims := jwt.MapClaims{}
		verifier := newIntegrationBearerVerifier(flow.Issuer, flow.ClientID, client)
		keyUnavailable := false
		parsed, e := jwt.ParseWithClaims(tokens.IDToken, claims, func(token *jwt.Token) (any, error) {
			kid, ok := token.Header["kid"].(string)
			if !ok || kid == "" {
				return nil, errors.New("missing signing key identifier")
			}
			key, e := verifier.signingKey(r.Context(), kid)
			var transportError *url.Error
			if e != nil && (errors.As(e, &transportError) || strings.Contains(e.Error(), "JWKS unavailable") || strings.Contains(e.Error(), "identity discovery unavailable")) {
				keyUnavailable = true
			}
			return key, e
		}, jwt.WithValidMethods([]string{"RS256"}), jwt.WithIssuer(flow.Issuer), jwt.WithAudience(flow.ClientID), jwt.WithExpirationRequired(), jwt.WithIssuedAt(), jwt.WithJSONNumber())
		if e != nil || parsed == nil || !parsed.Valid {
			if keyUnavailable {
				sysFederationUnavailable(w)
			} else {
				sysFederationDenied(w)
			}
			return
		}
		nonce, _ := claims["nonce"].(string)
		if !sysOIDCEqual(nonce, flow.Nonce) {
			sysFederationDenied(w)
			return
		}
		identityClaims, e := sysOIDCIdentityClaims(claims)
		if e != nil {
			sysFederationDenied(w)
			return
		}
		identityClaims.Provider = "oidc"
		identityClaims.Issuer = flow.Issuer
		if raw, present := claims["sid"]; present {
			sid, ok := raw.(string)
			if !ok || strings.TrimSpace(sid) == "" || len(sid) > 1024 {
				sysFederationDenied(w)
				return
			}
			identityClaims.SessionID = sid
		}
		s.establishVerifiedSYSFederation(w, r, identityClaims)
	})
}
func sysOIDCIdentityClaims(claims jwt.MapClaims) (sysVerifiedFederatedIdentity, error) {
	var out sysVerifiedFederatedIdentity
	for key, target := range map[string]*string{"sub": &out.Subject, "email": &out.Email, "name": &out.Name, "actor_type": &out.ActorType} {
		value, ok := claims[key].(string)
		if !ok || strings.TrimSpace(value) == "" {
			return out, errors.New("required identity claim absent")
		}
		*target = value
	}
	verified, ok := claims["email_verified"].(bool)
	if !ok || !verified {
		return out, errors.New("email not verified")
	}
	address, e := mail.ParseAddress(out.Email)
	if e != nil || address.Address != out.Email {
		return out, errors.New("invalid identity email")
	}
	out.Email = strings.ToLower(out.Email)
	for key, target := range map[string]*[]string{"department_codes": &out.Departments, "district_codes": &out.Districts, "roles": &out.Roles} {
		array, ok := claims[key].([]any)
		if !ok {
			return out, errors.New("required identity list absent")
		}
		for _, entry := range array {
			value, ok := entry.(string)
			if !ok || value == "" {
				return out, errors.New("invalid identity list")
			}
			*target = append(*target, value)
		}
	}
	if out.ActorType != "staff" && out.ActorType != "constituent" {
		return out, errors.New("invalid actor type")
	}
	if out.ActorType == "staff" {
		if len(out.Roles) == 0 {
			return out, errors.New("staff role missing")
		}
		for _, role := range out.Roles {
			if !sysIdentityRoleName(role) || role == "constituent" {
				return out, errors.New("invalid staff role")
			}
		}
	}
	return out, nil
}

// Only the verified callback enters this boundary; no account is located or
// created before signature, issuer, audience, expiry, nonce and state succeed.
func (s *state) establishVerifiedSYSFederation(w http.ResponseWriter, r *http.Request, identity sysVerifiedFederatedIdentity) {
	token, e := newSessionToken()
	if e != nil {
		sysFederationUnavailable(w)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	now, clockValid := s.sysFederationLifetimeNowLocked()
	if !clockValid {
		sysFederationUnavailable(w)
		return
	}
	mappedRoles := map[string]bool{}
	if identity.ActorType == "staff" {
		mappings := sysIdentityConfigLocked(s)["role_mappings"].(map[string]any)
		for _, role := range identity.Roles {
			mapped, _ := mappings[role].(string)
			if !sysIdentityRoleName(mapped) || mapped == "constituent" {
				sysFederationDenied(w)
				return
			}
			mappedRoles[mapped] = true
		}
	}
	bindingKey := "sys.federated_identity." + dataEventIdentityKey(identity.Provider, identity.Subject)
	actor := s.values[bindingKey]
	if actor != "" && (!s.users[actor].Active || s.users[actor].ActorType != identity.ActorType) {
		sysFederationDenied(w)
		return
	}
	if actor == "" {
		matches := []string{}
		for key, account := range s.users {
			if strings.EqualFold(account.Email, identity.Email) {
				matches = append(matches, key)
			}
		}
		if len(matches) > 1 {
			sysFederationDenied(w)
			return
		}
		if len(matches) == 1 {
			if s.users[matches[0]].ActorType != identity.ActorType {
				sysFederationDenied(w)
				return
			}
			link, e := s.issueVerifiedSYSAccountLinkLocked(matches[0], identity.Provider, identity.Subject, identity)
			if e != nil {
				sysFederationUnavailable(w)
				return
			}
			w.Header().Set("Cache-Control", "no-store")
			jsonResponse(w, 200, map[string]any{"link_pending": true, "link_token": link, "display_name": s.users[matches[0]].DisplayName})
			return
		}
		idBytes := make([]byte, 16)
		if _, e := rand.Read(idBytes); e != nil {
			sysFederationUnavailable(w)
			return
		}
		// A deleted identity keeps its internal actor key and provider bindings.
		// A newly verified subject must not overwrite that reserved tombstone
		// just because its claimed email equals the old internal key.
		if _, deleted := rptDeletionRead(s, identity.Email); deleted {
			sysFederationDenied(w)
			return
		}
		actor = identity.Email
		s.users[actor] = user{ID: hex.EncodeToString(idBytes), Email: identity.Email, DisplayName: identity.Name, PreferredLanguage: "EN", ActorType: identity.ActorType, ContactCategory: "RESIDENT", Active: true, CreatedAt: autNow().UTC().Format(time.RFC3339Nano)}
		s.values[bindingKey] = actor
	}
	account := s.users[actor]
	// A verified provider subject selects the existing immutable local actor.
	// Changing the provider email must never re-key that actor or silently merge
	// it with another local account, even when the email is verified.
	for otherActor, otherAccount := range s.users {
		if otherActor != actor && strings.EqualFold(otherAccount.Email, identity.Email) {
			sysFederationDenied(w)
			return
		}
	}
	account.Email = identity.Email
	account.DisplayName = identity.Name
	account.UpdatedAt = autNow().UTC().Format(time.RFC3339Nano)
	// Existing linked local authority is preserved by explicit confirmation;
	// provider-controlled staff claims never grant authority to a constituent.
	if account.ActorType == "constituent" {
		account.DepartmentCodes = []string{}
		account.DistrictCodes = []string{}
		account.Department = ""
		s.roles[actor] = map[string]bool{"constituent": true}
	}
	if account.ActorType == "staff" && s.values["sys.federated_local."+dataEventIdentityKey(identity.Provider, identity.Subject)] != "true" {
		account.DepartmentCodes = append([]string{}, identity.Departments...)
		account.DistrictCodes = append([]string{}, identity.Districts...)
		s.roles[actor] = mappedRoles
	}
	s.users[actor] = account
	sysRecordFederatedProjectionLocked(s, actor, identity)
	s.sysRememberFederationClockLocked(token, now)
	s.sessions[token] = actor
	s.sessionTimes[token] = sysFederatedSessionLifetime(now, identity)
	s.recordLocked(actor, account.ID, "federation.session.created", sysRequestAuditMetadata(w, r, map[string]string{"provider": identity.Provider}))
	if s.dbErr != nil {
		sysFederationUnavailable(w)
		return
	}
	http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: token, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
	projection := s.sessionProjection(actor)
	projection["csrf_token"] = sessionCSRF(token)
	w.Header().Set("Cache-Control", "no-store")
	jsonResponse(w, 200, projection)
}

func sysRecordFederatedProjectionLocked(s *state, actor string, identity sysVerifiedFederatedIdentity) {
	s.values[actor+".sub"] = identity.Subject
	s.values[actor+".name"] = s.users[actor].DisplayName
	s.values[actor+".actor_type"] = s.users[actor].ActorType
	s.values[actor+".department_codes"] = strings.Join(s.users[actor].DepartmentCodes, ",")
	s.values[actor+".district_codes"] = strings.Join(s.users[actor].DistrictCodes, ",")
	roles := []string{}
	for _, role := range []string{"constituent", "service_agent", "supervisor", "department_manager", "workflow_designer", "platform_administrator"} {
		if s.roles[actor][role] {
			roles = append(roles, role)
		}
	}
	s.values[actor+".roles"] = strings.Join(roles, ",")
}
