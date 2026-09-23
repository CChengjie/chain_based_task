package app

import (
	"context"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"net/http"
	"net/url"
	"slices"
	"strings"
	"time"

	"github.com/coreos/go-oidc/v3/oidc"
	"github.com/crewjam/saml"
	"github.com/crewjam/saml/samlsp"
	"golang.org/x/oauth2"
)

type federatedClaims struct {
	Provider        string
	Subject         string
	Email           string
	DisplayName     string
	ActorType       string
	DepartmentCodes []string
	DistrictCodes   []string
	Roles           []string
}

type oidcClaims struct {
	Subject         string   `json:"sub"`
	Email           string   `json:"email"`
	EmailVerified   bool     `json:"email_verified"`
	Name            string   `json:"name"`
	ActorType       string   `json:"actor_type"`
	DepartmentCodes []string `json:"department_codes"`
	DistrictCodes   []string `json:"district_codes"`
	Roles           []string `json:"roles"`
	Nonce           string   `json:"nonce"`
}

var staffFederatedRoles = []string{
	"service_agent",
	"supervisor",
	"department_manager",
	"workflow_designer",
	"platform_administrator",
}

func (server *service) oidcProvider(ctx context.Context) (*oidc.Provider, *oauth2.Config, error) {
	ctx = oidc.ClientContext(ctx, &http.Client{Timeout: 5 * time.Second})
	provider, err := oidc.NewProvider(ctx, server.config.OIDCIssuerURL)
	if err != nil {
		return nil, nil, err
	}
	return provider, &oauth2.Config{
		ClientID:     server.config.OIDCClientID,
		ClientSecret: server.config.OIDCClientSecret,
		Endpoint:     provider.Endpoint(),
		RedirectURL:  strings.TrimRight(server.config.APPBaseURL, "/") + "/api/v1/auth/oidc/callback",
		Scopes:       []string{oidc.ScopeOpenID, "profile", "email"},
	}, nil
}

func (server *service) federatedStart(writer http.ResponseWriter, request *http.Request) {
	provider := request.PathValue("provider")
	enabled := false
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		enabled = (provider == "oidc" && state.IdentityConfig.OIDCEnabled) || (provider == "saml" && state.IdentityConfig.SAMLEnabled)
		return nil
	})
	if !enabled && (provider == "oidc" || provider == "saml") {
		writeAuthError(writer, http.StatusForbidden)
		return
	}
	switch provider {
	case "oidc":
		server.oidcStart(writer, request)
	case "saml":
		server.samlStart(writer, request)
	default:
		server.notFound(writer, "The identity provider was not found.")
	}
}

func (server *service) oidcStart(writer http.ResponseWriter, request *http.Request) {
	_, oauthConfig, err := server.oidcProvider(request.Context())
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	stateToken := randomToken("oidc_")
	nonce := randomToken("nonce_")
	verifier := oauth2.GenerateVerifier()
	err = server.city.Update(request.Context(), func(state *CityState) error {
		state.OIDCFlows[stateToken] = OIDCFlow{
			Verifier:  verifier,
			Nonce:     nonce,
			ExpiresAt: time.Now().UTC().Add(15 * time.Minute).Format(time.RFC3339),
		}
		return nil
	})
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	http.Redirect(writer, request, oauthConfig.AuthCodeURL(
		stateToken,
		oidc.Nonce(nonce),
		oauth2.S256ChallengeOption(verifier),
	), http.StatusFound)
}

func (server *service) oidcCallback(writer http.ResponseWriter, request *http.Request) {
	stateToken := request.URL.Query().Get("state")
	var flow OIDCFlow
	found := false
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		stored, ok := state.OIDCFlows[stateToken]
		if ok {
			flow, found = stored, true
			delete(state.OIDCFlows, stateToken)
		}
		return nil
	})
	if !found || time.Now().UTC().After(parseTime(flow.ExpiresAt)) {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	provider, oauthConfig, err := server.oidcProvider(request.Context())
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	identityContext := oidc.ClientContext(request.Context(), &http.Client{Timeout: 5 * time.Second})
	token, err := oauthConfig.Exchange(identityContext, request.URL.Query().Get("code"), oauth2.VerifierOption(flow.Verifier))
	if err != nil {
		if identityDependencyFailure(err) {
			writeIdentityUnavailable(writer)
			return
		}
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	rawIDToken, ok := token.Extra("id_token").(string)
	if !ok {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	idToken, err := provider.Verifier(&oidc.Config{ClientID: server.config.OIDCClientID}).Verify(identityContext, rawIDToken)
	if err != nil {
		if identityDependencyFailure(err) {
			writeIdentityUnavailable(writer)
			return
		}
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	claims := oidcClaims{}
	rawClaims := map[string]json.RawMessage{}
	if err := idToken.Claims(&claims); err != nil || idToken.Claims(&rawClaims) != nil || !containsEveryClaim(rawClaims, []string{"sub", "email", "email_verified", "name", "actor_type", "department_codes", "district_codes", "roles"}) || claims.Nonce != flow.Nonce || !claims.EmailVerified {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	server.completeFederatedSignIn(writer, request, federatedClaims{
		Provider:        "oidc",
		Subject:         claims.Subject,
		Email:           claims.Email,
		DisplayName:     claims.Name,
		ActorType:       claims.ActorType,
		DepartmentCodes: claims.DepartmentCodes,
		DistrictCodes:   claims.DistrictCodes,
		Roles:           claims.Roles,
	})
}

func (server *service) samlServiceProvider(ctx context.Context) (*saml.ServiceProvider, error) {
	metadataURL, err := url.Parse(server.config.SAMLMetadataURL)
	if err != nil {
		return nil, err
	}
	client := &http.Client{Timeout: 5 * time.Second}
	metadata, err := samlsp.FetchMetadata(ctx, client, *metadataURL)
	if err != nil {
		return nil, err
	}
	acsURL, _ := url.Parse(strings.TrimRight(server.config.APPBaseURL, "/") + "/api/v1/auth/saml/callback")
	sp := &saml.ServiceProvider{
		EntityID:          server.config.SAMLEntityID,
		AcsURL:            *acsURL,
		MetadataURL:       *acsURL,
		IDPMetadata:       metadata,
		AuthnNameIDFormat: saml.PersistentNameIDFormat,
		AllowIDPInitiated: false,
		HTTPClient:        client,
	}
	return sp, nil
}

func (server *service) samlStart(writer http.ResponseWriter, request *http.Request) {
	sp, err := server.samlServiceProvider(request.Context())
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	authnRequest, err := sp.MakeAuthenticationRequest(sp.GetSSOBindingLocation(saml.HTTPRedirectBinding), saml.HTTPRedirectBinding, saml.HTTPPostBinding)
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	redirectURL, err := authnRequest.Redirect("", sp)
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	if err := server.city.Update(request.Context(), func(state *CityState) error {
		if state.SAMLFlows == nil {
			state.SAMLFlows = map[string]string{}
		}
		state.SAMLFlows[authnRequest.ID] = time.Now().UTC().Add(15 * time.Minute).Format(time.RFC3339)
		return nil
	}); err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	http.Redirect(writer, request, redirectURL.String(), http.StatusFound)
}

func samlAttributeValues(assertion *saml.Assertion, name string) []string {
	values := []string{}
	for _, statement := range assertion.AttributeStatements {
		for _, attribute := range statement.Attributes {
			if attribute.Name != name && attribute.FriendlyName != name {
				continue
			}
			for _, value := range attribute.Values {
				if strings.TrimSpace(value.Value) != "" {
					values = append(values, value.Value)
				}
			}
		}
	}
	return values
}

func hasSAMLAttribute(assertion *saml.Assertion, name string) bool {
	for _, statement := range assertion.AttributeStatements {
		for _, attribute := range statement.Attributes {
			if attribute.Name == name || attribute.FriendlyName == name {
				return true
			}
		}
	}
	return false
}

func firstValue(values []string) string {
	if len(values) == 0 {
		return ""
	}
	return values[0]
}

func (server *service) samlCallback(writer http.ResponseWriter, request *http.Request) {
	sp, err := server.samlServiceProvider(request.Context())
	if err != nil {
		writeIdentityUnavailable(writer)
		return
	}
	if err := request.ParseForm(); err != nil {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	requestIDs := []string{}
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		now := time.Now().UTC()
		for id, expiry := range state.SAMLFlows {
			if now.Before(parseTime(expiry)) {
				requestIDs = append(requestIDs, id)
			}
		}
		return nil
	})
	if len(requestIDs) == 0 {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	assertion, err := sp.ParseResponse(request, requestIDs)
	if err != nil || assertion.Subject == nil || assertion.Subject.NameID == nil || assertion.Subject.NameID.Format != string(saml.PersistentNameIDFormat) {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	matchedRequestID := ""
	for _, confirmation := range assertion.Subject.SubjectConfirmations {
		if confirmation.SubjectConfirmationData != nil && confirmation.SubjectConfirmationData.InResponseTo != "" {
			matchedRequestID = confirmation.SubjectConfirmationData.InResponseTo
			break
		}
	}
	if matchedRequestID == "" {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		delete(state.SAMLFlows, matchedRequestID)
		return nil
	})
	for _, name := range []string{"email", "displayName", "actorType", "departmentCodes", "districtCodes", "roles"} {
		if !hasSAMLAttribute(assertion, name) {
			writeAuthError(writer, http.StatusUnauthorized)
			return
		}
	}
	server.completeFederatedSignIn(writer, request, federatedClaims{
		Provider:        "saml",
		Subject:         assertion.Subject.NameID.Value,
		Email:           firstValue(samlAttributeValues(assertion, "email")),
		DisplayName:     firstValue(samlAttributeValues(assertion, "displayName")),
		ActorType:       firstValue(samlAttributeValues(assertion, "actorType")),
		DepartmentCodes: samlAttributeValues(assertion, "departmentCodes"),
		DistrictCodes:   samlAttributeValues(assertion, "districtCodes"),
		Roles:           samlAttributeValues(assertion, "roles"),
	})
}

func normaliseFederatedClaims(claims *federatedClaims) bool {
	claims.Email = strings.ToLower(strings.TrimSpace(claims.Email))
	claims.Subject = strings.TrimSpace(claims.Subject)
	claims.DisplayName = strings.TrimSpace(claims.DisplayName)
	if claims.Subject == "" || claims.DisplayName == "" || !validEmail(claims.Email) {
		return false
	}
	if claims.ActorType == "constituent" {
		if len(claims.Roles) != 1 || claims.Roles[0] != "constituent" {
			return false
		}
		claims.DepartmentCodes = nil
		claims.DistrictCodes = nil
		return true
	}
	if claims.ActorType != "staff" || len(claims.DepartmentCodes) == 0 || len(claims.Roles) == 0 {
		return false
	}
	for _, role := range claims.Roles {
		if !slices.Contains(staffFederatedRoles, role) {
			return false
		}
	}
	return true
}

func federationKey(provider, subject string) string {
	digest := sha256.Sum256([]byte(provider + "\x00" + subject))
	return provider + ":" + base64.RawURLEncoding.EncodeToString(digest[:])
}

func (server *service) completeFederatedSignIn(writer http.ResponseWriter, request *http.Request, claims federatedClaims) {
	if !normaliseFederatedClaims(&claims) {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	var account *Account
	var linkToken string
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		if (claims.Provider == "oidc" && !state.IdentityConfig.OIDCEnabled) || (claims.Provider == "saml" && !state.IdentityConfig.SAMLEnabled) {
			return nil
		}
		if claims.ActorType == "staff" {
			for _, role := range claims.Roles {
				if !slices.Contains(state.IdentityConfig.AllowedRoles, role) {
					return nil
				}
			}
		}
		key := federationKey(claims.Provider, claims.Subject)
		if accountID := state.Federated[key]; accountID != "" {
			current := state.Accounts[accountID]
			if current == nil || !current.Active {
				return nil
			}
			server.setSession(writer, state, current)
			copy := *current
			account = &copy
			return nil
		}
		if current := state.accountByEmail(claims.Email); current != nil {
			linkToken = randomToken("lnk_")
			state.LinkTokens[linkToken] = ExpiringToken{
				AccountID: current.ID,
				Provider:  claims.Provider,
				Subject:   claims.Subject,
				ExpiresAt: time.Now().UTC().Add(15 * time.Minute).Format(time.RFC3339),
			}
			copy := *current
			account = &copy
			return nil
		}
		contactCategory := ""
		if claims.ActorType == "constituent" {
			if exists, active := contactCategoryState("RESIDENT"); !exists || !active {
				return nil
			}
			contactCategory = "RESIDENT"
		}
		current := &Account{
			ID:                randomToken("acct_"),
			ActorType:         claims.ActorType,
			Email:             claims.Email,
			DisplayName:       claims.DisplayName,
			PreferredLanguage: "EN",
			Active:            true,
			CreatedAt:         nowUTC(),
			Roles:             append([]string(nil), claims.Roles...),
			DepartmentCodes:   append([]string(nil), claims.DepartmentCodes...),
			DistrictCodes:     append([]string(nil), claims.DistrictCodes...),
			ContactCategory:   contactCategory,
		}
		state.Accounts[current.ID] = current
		state.EmailIndex[current.Email] = current.ID
		state.Federated[key] = current.ID
		state.addAudit(nil, "account", current.ID, "account.created", requestIDFrom(request), map[string]any{}, map[string]any{"actor_type": current.ActorType}, nil)
		server.setSession(writer, state, current)
		copy := *current
		account = &copy
		return nil
	})
	if account == nil {
		writeAuthError(writer, http.StatusUnauthorized)
		return
	}
	if linkToken != "" {
		writeJSON(writer, http.StatusOK, map[string]any{"link_pending": true, "link_token": linkToken, "display_name": account.DisplayName})
		return
	}
	writeJSON(writer, http.StatusOK, projection(account))
}

func (server *service) accountLinkConfirm(writer http.ResponseWriter, request *http.Request) {
	server.completeAccountLink(writer, request, true)
}

func (server *service) accountLinkDecline(writer http.ResponseWriter, request *http.Request) {
	server.completeAccountLink(writer, request, false)
}

func (server *service) completeAccountLink(writer http.ResponseWriter, request *http.Request, confirm bool) {
	var input struct {
		LinkToken string `json:"link_token"`
	}
	if decodeJSON(request, &input) != nil {
		writeInvalidLinkToken(writer)
		return
	}
	var account *Account
	valid := false
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		item, ok := state.LinkTokens[input.LinkToken]
		if !ok || time.Now().UTC().After(parseTime(item.ExpiresAt)) {
			return nil
		}
		delete(state.LinkTokens, input.LinkToken)
		valid = true
		if !confirm {
			return nil
		}
		current := state.Accounts[item.AccountID]
		if current == nil || !current.Active {
			valid = false
			return nil
		}
		state.Federated[federationKey(item.Provider, item.Subject)] = current.ID
		state.addAudit(current, "account", current.ID, "account.federated_identity.bound", requestIDFrom(request), map[string]any{}, map[string]any{"provider": item.Provider}, nil)
		server.setSession(writer, state, current)
		copy := *current
		account = &copy
		return nil
	})
	if !valid {
		writeInvalidLinkToken(writer)
		return
	}
	if !confirm {
		writeJSON(writer, http.StatusOK, map[string]string{"status": "declined"})
		return
	}
	writeJSON(writer, http.StatusOK, projection(account))
}

func writeInvalidLinkToken(writer http.ResponseWriter) {
	writeValidationError(writer, fieldError{Field: "/link_token", Code: "INVALID_VALUE"})
}

func writeIdentityUnavailable(writer http.ResponseWriter) {
	writeJSON(writer, http.StatusServiceUnavailable, map[string]any{
		"error":     "TEMPORARILY_UNAVAILABLE",
		"message":   "The identity provider is temporarily unavailable.",
		"retryable": true,
	})
}

func containsEveryClaim(claims map[string]json.RawMessage, required []string) bool {
	for _, name := range required {
		if _, ok := claims[name]; !ok {
			return false
		}
	}
	return true
}

func identityDependencyFailure(err error) bool {
	var urlError *url.Error
	return errors.As(err, &urlError)
}
