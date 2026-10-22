package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

const identityTimeout = 5 * time.Second

type identityClient struct {
	issuer       string
	staffID      string
	publicID     string
	clientSecret string
	httpClient   *http.Client
}

type oidcDiscovery struct {
	Issuer        string `json:"issuer"`
	TokenEndpoint string `json:"token_endpoint"`
}

func newIdentityClient() *identityClient {
	return &identityClient{
		issuer:       strings.TrimRight(os.Getenv("OIDC_ISSUER_URL"), "/"),
		staffID:      envOr("OIDC_STAFF_CLIENT_ID", "city311-staff"),
		publicID:     envOr("OIDC_PUBLIC_CLIENT_ID", "city311-public-client"),
		clientSecret: os.Getenv("OIDC_CLIENT_SECRET"),
		httpClient:   sysIdentityHTTPClient(sysIdentityConfiguration{OIDC: sysOIDCConfiguration{IssuerURL: strings.TrimRight(os.Getenv("OIDC_ISSUER_URL"), "/")}, SAML: sysSAMLConfiguration{MetadataURL: os.Getenv("SAML_METADATA_URL")}}),
	}
}

func envOr(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}

func (c *identityClient) discovery(ctx context.Context) (oidcDiscovery, error) {
	if c.issuer == "" {
		return oidcDiscovery{}, errors.New("OIDC_ISSUER_URL is not configured")
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, c.issuer+"/.well-known/openid-configuration", nil)
	if err != nil {
		return oidcDiscovery{}, err
	}
	resp, err := c.httpClient.Do(req)
	if err != nil {
		return oidcDiscovery{}, err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return oidcDiscovery{}, fmt.Errorf("discovery returned status %d", resp.StatusCode)
	}
	var out oidcDiscovery
	if err = json.NewDecoder(io.LimitReader(resp.Body, 1<<20)).Decode(&out); err != nil {
		return oidcDiscovery{}, err
	}
	if out.Issuer == "" || out.TokenEndpoint == "" {
		return oidcDiscovery{}, errors.New("discovery response is incomplete")
	}
	if strings.TrimRight(out.Issuer, "/") != c.issuer {
		return oidcDiscovery{}, errors.New("discovery issuer does not match configured issuer")
	}
	if _, err = validateHTTPURL(out.TokenEndpoint); err != nil {
		return oidcDiscovery{}, fmt.Errorf("invalid token endpoint: %w", err)
	}
	return out, nil
}

func validateHTTPURL(raw string) (*url.URL, error) {
	u, err := url.Parse(raw)
	if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") {
		return nil, errors.New("expected an absolute http(s) URL")
	}
	return u, nil
}

func (c *identityClient) token(ctx context.Context, audience, scope string) (int, json.RawMessage, error) {
	discovery, err := c.discovery(ctx)
	if err != nil {
		return 0, nil, err
	}
	clientID := c.publicID
	if audience == "staff" {
		clientID = c.staffID
	}
	form := url.Values{"grant_type": {"client_credentials"}, "client_id": {clientID}}
	if c.clientSecret != "" {
		form.Set("client_secret", c.clientSecret)
	}
	if scope != "" {
		form.Set("scope", scope)
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, discovery.TokenEndpoint, strings.NewReader(form.Encode()))
	if err != nil {
		return 0, nil, err
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	resp, err := c.httpClient.Do(req)
	if err != nil {
		return 0, nil, err
	}
	defer resp.Body.Close()
	body, err := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	if err != nil {
		return 0, nil, err
	}
	if !json.Valid(body) {
		return 0, nil, errors.New("token response is not JSON")
	}
	return resp.StatusCode, json.RawMessage(body), nil
}

func identityUnavailable(w http.ResponseWriter) {
	apiError(w, http.StatusServiceUnavailable, "TEMPORARILY_UNAVAILABLE", "identity service is unavailable", true)
}
