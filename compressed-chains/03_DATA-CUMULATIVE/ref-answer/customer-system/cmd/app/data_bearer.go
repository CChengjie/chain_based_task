package main

import (
	"context"
	"crypto/rsa"
	"encoding/base64"
	"encoding/json"
	"errors"
	"io"
	"math/big"
	"net/http"
	"net/url"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

// integrationClientLookup is consulted on every request, so revocation and
// changed grants take effect without waiting for the bearer token to expire.
type integrationClientLookup func(clientID string) (active bool, grantedScopes []string)

type integrationBearerVerifier struct {
	issuer   string
	audience string
	client   *http.Client
	now      func() time.Time
}

func newIntegrationBearerVerifier(issuer, audience string, client *http.Client) *integrationBearerVerifier {
	if client == nil {
		client = sysIdentityHTTPClient(sysIdentityConfiguration{OIDC: sysOIDCConfiguration{IssuerURL: issuer}})
	}
	return &integrationBearerVerifier{issuer: issuer, audience: audience, client: client, now: time.Now}
}

// verify returns a stable DATA error code on failure; callers own HTTP status
// mapping and must not run their operation unless the client ID is non-empty.
func (v *integrationBearerVerifier) verify(r *http.Request, requiredScope string, lookup integrationClientLookup) (string, string) {
	parts := strings.Fields(r.Header.Get("Authorization"))
	if len(parts) == 0 {
		return "", "UNAUTHENTICATED"
	}
	if len(parts) != 2 || parts[0] != "Bearer" || parts[1] == "" {
		return "", "INVALID_TOKEN"
	}
	claims, err := v.verifyJWT(r.Context(), parts[1])
	if err != nil {
		return "", "INVALID_TOKEN"
	}
	if lookup == nil {
		return "", "INVALID_CLIENT"
	}
	active, grants := lookup(claims.AuthorizedParty)
	if !active {
		return "", "INVALID_CLIENT"
	}
	if requiredScope != "" && (!stringsContains(strings.Fields(claims.Scope), requiredScope) || !stringsContains(grants, requiredScope)) {
		return "", "INSUFFICIENT_SCOPE"
	}
	return claims.AuthorizedParty, ""
}

func stringsContains(values []string, wanted string) bool {
	for _, value := range values {
		if value == wanted {
			return true
		}
	}
	return false
}

type integrationClaims struct {
	jwt.RegisteredClaims
	AuthorizedParty string `json:"azp"`
	Scope           string `json:"scope"`
}

func (v *integrationBearerVerifier) verifyJWT(ctx context.Context, token string) (integrationClaims, error) {
	var claims integrationClaims
	if v.issuer == "" || v.audience == "" || len(token) > 16<<10 {
		return claims, errors.New("invalid verifier configuration or token size")
	}
	parsed, err := jwt.ParseWithClaims(token, &claims, func(parsed *jwt.Token) (any, error) {
		keyID, ok := parsed.Header["kid"].(string)
		if !ok || keyID == "" {
			return nil, errors.New("JWT signing key missing")
		}
		return v.signingKey(ctx, keyID)
	}, jwt.WithValidMethods([]string{jwt.SigningMethodRS256.Alg()}), jwt.WithIssuer(v.issuer), jwt.WithAudience(v.audience), jwt.WithExpirationRequired(), jwt.WithTimeFunc(v.now))
	if err != nil || parsed == nil || !parsed.Valid || claims.AuthorizedParty == "" {
		return claims, errors.New("JWT verification failed")
	}
	if claims.ExpiresAt == nil || !claims.ExpiresAt.After(v.now()) {
		return claims, errors.New("JWT expired")
	}
	return claims, nil
}

func (v *integrationBearerVerifier) signingKey(ctx context.Context, keyID string) (*rsa.PublicKey, error) {
	discoveryURL := strings.TrimRight(v.issuer, "/") + "/.well-known/openid-configuration"
	request, err := http.NewRequestWithContext(ctx, http.MethodGet, discoveryURL, nil)
	if err != nil {
		return nil, err
	}
	response, err := v.client.Do(request)
	if err != nil {
		return nil, err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return nil, errors.New("identity discovery unavailable")
	}
	var discovery struct {
		Issuer  string `json:"issuer"`
		JWKSURI string `json:"jwks_uri"`
	}
	if json.NewDecoder(io.LimitReader(response.Body, 1<<20)).Decode(&discovery) != nil || discovery.Issuer != v.issuer {
		return nil, errors.New("identity discovery mismatch")
	}
	issuerURL, issuerErr := url.Parse(v.issuer)
	keyURL, keyErr := url.Parse(discovery.JWKSURI)
	if issuerErr != nil || keyErr != nil || issuerURL.Scheme != keyURL.Scheme || issuerURL.Host != keyURL.Host || (keyURL.Scheme != "http" && keyURL.Scheme != "https") {
		return nil, errors.New("invalid JWKS origin")
	}
	request, err = http.NewRequestWithContext(ctx, http.MethodGet, discovery.JWKSURI, nil)
	if err != nil {
		return nil, err
	}
	response, err = v.client.Do(request)
	if err != nil {
		return nil, err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return nil, errors.New("JWKS unavailable")
	}
	var keys struct {
		Keys []struct {
			KeyID   string `json:"kid"`
			KeyType string `json:"kty"`
			Use     string `json:"use"`
			Modulus string `json:"n"`
			Power   string `json:"e"`
		} `json:"keys"`
	}
	if json.NewDecoder(io.LimitReader(response.Body, 1<<20)).Decode(&keys) != nil {
		return nil, errors.New("invalid JWKS")
	}
	for _, item := range keys.Keys {
		if item.KeyID != keyID || item.KeyType != "RSA" || (item.Use != "" && item.Use != "sig") {
			continue
		}
		modulus, err := base64.RawURLEncoding.DecodeString(item.Modulus)
		if err != nil || len(modulus) < 256 || len(modulus) > 1024 {
			return nil, errors.New("invalid RSA modulus")
		}
		power, err := base64.RawURLEncoding.DecodeString(item.Power)
		if err != nil || len(power) == 0 || len(power) > 4 {
			return nil, errors.New("invalid RSA exponent")
		}
		exponent := new(big.Int).SetBytes(power)
		if !exponent.IsInt64() || exponent.Int64() < 3 || exponent.Int64()%2 == 0 || exponent.Int64() > 1<<31-1 {
			return nil, errors.New("invalid RSA exponent")
		}
		return &rsa.PublicKey{N: new(big.Int).SetBytes(modulus), E: int(exponent.Int64())}, nil
	}
	return nil, errors.New("JWT signing key unavailable")
}
