package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"time"
)

type sysPendingAccountLink struct {
	Actor    string                        `json:"actor"`
	Provider string                        `json:"provider"`
	Subject  string                        `json:"subject"`
	IssuedAt time.Time                     `json:"issued_at"`
	Identity *sysVerifiedFederatedIdentity `json:"identity,omitempty"`
}

func sysAccountLinkKey(token string) string {
	sum := sha256.Sum256([]byte(token))
	return "sys.account_link." + hex.EncodeToString(sum[:])
}

// Called only after a provider callback has cryptographically verified its
// identity and matched an existing account. This does not verify a callback.
func (s *state) issueVerifiedSYSAccountLinkLocked(actor, provider, subject string, identities ...sysVerifiedFederatedIdentity) (string, error) {
	token, err := newSessionToken()
	if err != nil {
		return "", err
	}
	pending := sysPendingAccountLink{Actor: actor, Provider: provider, Subject: subject, IssuedAt: time.Now()}
	if len(identities) > 0 {
		pending.Identity = &identities[0]
	}
	value, _ := json.Marshal(pending)
	s.values[sysAccountLinkKey(token)] = string(value)
	s.saveLocked()
	if s.dbErr != nil {
		return "", s.dbErr
	}
	return token, nil
}
func init() { registrations = append(registrations, registerSYSAccountLink) }
func registerSYSAccountLink(s *state, mux *http.ServeMux) {
	for _, action := range []string{"confirm", "decline"} {
		action := action
		mux.HandleFunc("/api/v1/auth/account-link/"+action, func(w http.ResponseWriter, r *http.Request) {
			if !requireMethod(w, r, "POST") {
				return
			}
			var body struct {
				Token string `json:"link_token"`
			}
			decoder := json.NewDecoder(io.LimitReader(r.Body, 1<<20))
			validBody := decoder.Decode(&body) == nil && decoder.Decode(new(any)) == io.EOF && body.Token != ""
			s.mu.Lock()
			defer s.mu.Unlock()
			var pending sysPendingAccountLink
			valid := validBody && json.Unmarshal([]byte(s.values[sysAccountLinkKey(body.Token)]), &pending) == nil && pending.Actor != "" && pending.Provider != "" && pending.Subject != "" && !pending.IssuedAt.IsZero() && time.Since(pending.IssuedAt) >= 0 && time.Since(pending.IssuedAt) < 15*time.Minute && s.users[pending.Actor].Active
			if !valid {
				sysValidationError(w, "link_token", "INVALID_VALUE")
				return
			}
			session := ""
			if action == "confirm" {
				var err error
				session, err = newSessionToken()
				if err != nil {
					apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "session unavailable", true)
					return
				}
				now := time.Now()
				if pending.Identity != nil {
					var valid bool
					now, valid = s.sysFederationLifetimeNowLocked()
					if !valid {
						apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "federation session clock unavailable", true)
						return
					}
				}
				bindingKey := dataEventIdentityKey(pending.Provider, pending.Subject)
				s.values["sys.federated_identity."+bindingKey] = pending.Actor
				s.values["sys.federated_local."+bindingKey] = "true"
				if pending.Identity != nil {
					sysRecordFederatedProjectionLocked(s, pending.Actor, *pending.Identity)
				}
				if pending.Identity != nil {
					s.sysRememberFederationClockLocked(session, now)
				}
				s.sessions[session] = pending.Actor
				s.sessionTimes[session] = sessionLifetime{CreatedAt: now, LastUsed: now}
				if pending.Identity != nil {
					s.sessionTimes[session] = sysFederatedSessionLifetime(now, *pending.Identity)
				}
			}
			delete(s.values, sysAccountLinkKey(body.Token))
			s.recordLocked(pending.Actor, "account_link", "account.link."+action, sysRequestAuditMetadata(w, r, nil))
			if s.dbErr != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "account link persistence unavailable", true)
				return
			}
			if action == "decline" {
				jsonResponse(w, 200, map[string]string{"status": "declined"})
				return
			}
			http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: session, Path: "/", HttpOnly: true, SameSite: http.SameSiteLaxMode, Secure: secureSessionCookie()})
			projection := s.sessionProjection(pending.Actor)
			projection["csrf_token"] = sessionCSRF(session)
			jsonResponse(w, 200, projection)
		})
	}
}
