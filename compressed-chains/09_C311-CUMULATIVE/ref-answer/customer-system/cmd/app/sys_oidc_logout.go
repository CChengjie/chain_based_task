package main

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"mime"
	"net/http"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

func sysFederatedSessionLifetime(now time.Time, identity sysVerifiedFederatedIdentity) sessionLifetime {
	lifetime := sessionLifetime{CreatedAt: now, LastUsed: now}
	// Only a cryptographically verified OIDC identity carries an issuer. Local
	// sessions and SAML sessions cannot be selected by an OIDC logout token.
	if identity.Provider == "oidc" && identity.Issuer != "" {
		lifetime.ProviderIssuer = identity.Issuer
		lifetime.ProviderSubject = identity.Subject
		lifetime.ProviderSessionID = identity.SessionID
		lifetime.ProviderIssuedAt = time.Now()
	}
	return lifetime
}

func sysLogoutReplayKey(issuer, jti string) string {
	sum := sha256.Sum256([]byte(issuer + "\x00" + jti))
	return "sys.oidc_logout.replay." + hex.EncodeToString(sum[:])
}

func registerSYSOIDCBackchannelLogout(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/auth/oidc/backchannel-logout", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		if !requireMethod(w, r, "POST") {
			return
		}
		media, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
		if err != nil || media != "application/x-www-form-urlencoded" {
			sysFederationDenied(w)
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, 32<<10)
		if r.ParseForm() != nil || len(r.PostForm) != 1 || len(r.PostForm["logout_token"]) != 1 || r.URL.RawQuery != "" {
			sysFederationDenied(w)
			return
		}
		encoded := r.PostForm.Get("logout_token")
		if len(encoded) == 0 || len(encoded) > 16<<10 {
			sysFederationDenied(w)
			return
		}
		identity, enabled := sysEffectiveIdentityClient(s)
		if !enabled || identity.issuer == "" || identity.staffID == "" {
			sysFederationDenied(w)
			return
		}
		verifier := newIntegrationBearerVerifier(identity.issuer, identity.staffID, sysOIDCHTTPClient())
		claims := jwt.MapClaims{}
		now := time.Now()
		parsed, err := jwt.ParseWithClaims(encoded, claims, func(token *jwt.Token) (any, error) {
			kid, ok := token.Header["kid"].(string)
			if !ok || kid == "" {
				return nil, errors.New("missing signing key")
			}
			return verifier.signingKey(r.Context(), kid)
		}, jwt.WithValidMethods([]string{"RS256"}), jwt.WithIssuer(identity.issuer), jwt.WithAudience(identity.staffID), jwt.WithIssuedAt(), jwt.WithJSONNumber(), jwt.WithTimeFunc(func() time.Time { return now }))
		if err != nil || parsed == nil || !parsed.Valid {
			sysFederationDenied(w)
			return
		}
		issued, e1 := claims.GetIssuedAt()
		expiry, e2 := claims.GetExpirationTime()
		// A short bound prevents an old signed logout from selecting newly created
		// sessions. JWT validity uses the real clock, independently of test clocks.
		if e1 != nil || e2 != nil || issued == nil || issued.After(now) || now.Sub(issued.Time) > 5*time.Minute || (expiry != nil && !expiry.After(issued.Time)) {
			sysFederationDenied(w)
			return
		}
		jti, ok := claims["jti"].(string)
		if !ok || strings.TrimSpace(jti) == "" || len(jti) > 1024 {
			sysFederationDenied(w)
			return
		}
		if _, exists := claims["nonce"]; exists {
			sysFederationDenied(w)
			return
		}
		events, ok := claims["events"].(map[string]any)
		event, exists := events["http://schemas.openid.net/event/backchannel-logout"]
		payload, eventOK := event.(map[string]any)
		if !ok || !exists || !eventOK || len(payload) != 0 {
			sysFederationDenied(w)
			return
		}
		sid, sub := "", ""
		if raw, exists := claims["sid"]; exists {
			var valid bool
			sid, valid = raw.(string)
			if !valid || strings.TrimSpace(sid) == "" || len(sid) > 1024 {
				sysFederationDenied(w)
				return
			}
		}
		if raw, exists := claims["sub"]; exists {
			var valid bool
			sub, valid = raw.(string)
			if !valid || strings.TrimSpace(sub) == "" || len(sub) > 1024 {
				sysFederationDenied(w)
				return
			}
		}
		if sid == "" && sub == "" {
			sysFederationDenied(w)
			return
		}
		key := sysLogoutReplayKey(identity.issuer, jti)
		s.mu.Lock()
		defer s.mu.Unlock()
		if s.values[key] != "" {
			sysFederationDenied(w)
			return
		}
		for token, lifetime := range s.sessionTimes {
			if lifetime.ProviderIssuer != identity.issuer || lifetime.ProviderIssuedAt.IsZero() || lifetime.ProviderIssuedAt.After(issued.Time.Add(time.Second)) {
				continue
			}
			if sid != "" && lifetime.ProviderSessionID != sid {
				continue
			}
			if sub != "" && lifetime.ProviderSubject != sub {
				continue
			}
			delete(s.sessions, token)
			delete(s.sessionTimes, token)
			delete(s.fedIssued, token)
			delete(s.fedActivity, token)
			delete(s.values, sysFederationClockKey(token))
		}
		// Persist the replay marker with revocation, not in an ephemeral handler map.
		// Retention is bounded: tokens more than five minutes old are always denied.
		for old, value := range s.values {
			if strings.HasPrefix(old, "sys.oidc_logout.replay.") {
				if deadline, e := time.Parse(time.RFC3339Nano, value); e == nil && now.After(deadline) {
					delete(s.values, old)
				}
			}
		}
		s.values[key] = issued.Add(5 * time.Minute).UTC().Format(time.RFC3339Nano)
		s.saveLocked()
		if s.dbErr != nil {
			sysFederationUnavailable(w)
			return
		}
		// No provider subject, sid, token, or session credential is echoed.
		jsonResponse(w, http.StatusOK, map[string]string{"status": "logged_out"})
	})
}
