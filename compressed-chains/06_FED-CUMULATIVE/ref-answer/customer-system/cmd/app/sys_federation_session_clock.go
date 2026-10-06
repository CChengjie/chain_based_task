package main

import (
	"crypto/sha256"
	"encoding/hex"
	"os"
	"time"
)

type sysFederationSessionClock struct {
	Base       time.Time
	Started    time.Time
	Controlled bool
	Valid      bool
}

func sysFederationClockKey(token string) string {
	sum := sha256.Sum256([]byte(token))
	return "sys.federation_session.clock." + hex.EncodeToString(sum[:])
}

// The session clock pins the trusted launch input once per process/state and
// advances only by Go's monotonic process elapsed time. It does not call autNow
// or re-read changing workflow clock values on every authentication request.
// OIDC token/nonce/state and SAML assertion verification retain real time.Now.
func (s *state) sysFederationClockLocked() *sysFederationSessionClock {
	if s.federationClock != nil {
		return s.federationClock
	}
	clock := &sysFederationSessionClock{Base: time.Now(), Started: time.Now(), Valid: true}
	if raw := os.Getenv("BENCHMARK_NOW"); raw != "" {
		clock.Controlled = true
		var err error
		clock.Base, err = time.Parse(time.RFC3339Nano, raw)
		clock.Valid = err == nil
		// Use the process launch anchor, consistent with the owned container clock
		// observation and the existing startup rollback checks, not first login time.
		clock.Started = autProcessStarted
	}
	s.federationClock = clock
	return clock
}

func (s *state) sysFederationLifetimeNowLocked() (time.Time, bool) {
	clock := s.sysFederationClockLocked()
	if !clock.Valid {
		return time.Time{}, false
	}
	if !clock.Controlled {
		return time.Now(), true
	}
	now := clock.Base.Add(time.Since(clock.Started)).UTC()
	if previous, e := time.Parse(time.RFC3339Nano, s.values["sys.federation_session.high_water"]); e == nil && now.Before(previous) {
		return time.Time{}, false
	}
	return now, true
}
func (s *state) sysRememberFederationClockLocked(token string, now time.Time) {
	if !s.sysFederationClockLocked().Controlled {
		return
	}
	s.values["sys.federation_session.high_water"] = now.Format(time.RFC3339Nano)
	s.values[sysFederationClockKey(token)] = "controlled"
}

func (s *state) sysSessionLifetimeNowLocked(token string) (time.Time, bool) {
	if s.values[sysFederationClockKey(token)] != "controlled" {
		return time.Now(), true
	}
	clock := s.sysFederationClockLocked()
	// A controlled session cannot silently switch to host wall time after restart.
	// Fail closed rather than extend its lifetime by interpreting another epoch.
	if !clock.Valid || !clock.Controlled {
		return time.Time{}, false
	}
	now := clock.Base.Add(time.Since(clock.Started)).UTC()
	if previous, e := time.Parse(time.RFC3339Nano, s.values["sys.federation_session.high_water"]); e == nil && now.Before(previous) {
		return time.Time{}, false
	}
	s.values["sys.federation_session.high_water"] = now.Format(time.RFC3339Nano)
	return now, true
}
