# C311-07 check flow

## C31107-INT-01 — map fixture
- **Source/status:** 7.7.2-7.7.3, 9.5.1-9.5.3, 11.2.1-11.2.4, 15.3.1-15.3.2 DELTA.
- **Actor/seed:** resident; three recognized fixture addresses, whitespace/case variants, unknown address; local map fixture.
- **Actions/oracle:** call documented geocode contract (POST `/api/v1/geocode`); submit address, move/confirm marker; test missing auth/outage.
- **Oracle:** fixed canonical coordinate precision4/provider, normalization, unknown 404 `ADDRESS_NOT_FOUND` nonretryable, missing auth401 `MAP_UNAUTHENTICATED`, outage503 retryable; user coordinate authoritative and input retained on failure.
- **Cleanup:** reset fixture logs and disposable form. Final ref `Customer-system integrations`, `Resident request lifecycle`.

## C31107-INT-02 — mail/calendar/workflow target
- **Source/status:** 7.4, 7.3.5, 10.6, 11.4, 11.5 DELTA.
- **Actor/seed:** staff designer; local fixtures, dummy secrets, fixed time.
- **Actions/oracle:** ICS import/export/update/cancel by UID; send HTML mail and inspect captured fields/key; inject 421/451 retry and 550/553 permanent; workflow OAuth target success/error and credential rotation/masking.
- **Side effects:** exact once/retry semantics, no secret leakage; cleanup fixtures and reset saved config.
- **Final ref:** `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.

## C31107-CW-GAP-01 — CivicWorks protocol
**Status:** SOURCE GAP. Companion `civicworks-consumer-system.implementer-input.md` absent from referenced inputs. Do not invent HTTP route, signature scheme, event schema, or retry policy; hold protocol-specific score. CRM state only checked once authoritative contract supplied.

## C31107-RT-01 — runtime configuration
Test local fixture endpoints from runtime variables; one missing/malformed required config prevents readiness with diagnostic; secrets absent from public response/log. Final ref `Customer-system integrations`, `Reports, exports, audit and privacy`.
