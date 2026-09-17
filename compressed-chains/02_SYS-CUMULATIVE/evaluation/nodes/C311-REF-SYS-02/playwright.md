# C311-REF-SYS-02 Playwright Specification

## Scope and modes

Federation, login, password recovery, and account linking are browser journeys and require true Playwright UI against the pinned City311 product. `APIRequestContext` is supplementary for public auth error outcomes and session invalidation; it cannot stand in for OIDC/SAML redirects, consent/link confirmation, cookie handling, or accessible recovery UI. Never call staged-adapter self-invented auth endpoints as product evidence.

## Fixtures and controls

Use isolated seeded staff and constituent identities, one existing local account with a verified email matching the IdP identity, separate IdP identities with valid and invalid/missing required claims, and a deterministic identity-provider fixture capable of success, denial, timeout/error, and logout. Use the supplied mail fixture for password notices/reset links. Freeze fixture time for 15-minute token checks. No real email, resident identity, external IdP, or public network.

## True UI Playwright scenarios

### SYS02-PW-UI-01: local staff login/logout

Source `3.3.2`, behavior `BE-SYS02-01`. Open actual staff sign-in, enter seeded staff credentials, verify authenticated landing/application identity, sign out, then open a protected route and verify it is no longer available. Exact labels/selectors are discovered from the pinned UI; do not assert unprovided copy.

### SYS02-PW-UI-02: staff federated sign-in

Source `7.5.1`, behavior `BE-SYS02-02`. From staff login choose configured OIDC; complete fixture redirect/authentication; verify correct staff identity and permitted landing. Repeat through SAML fixture. Verify no secrets are rendered in configuration/readback UI (also `BE-SYS02-09`).

### SYS02-PW-UI-03: constituent OIDC and first-login claims

Source `7.5.2`, `7.5.3(a)`, behaviors `BE-SYS02-03/04`. Login as new external constituent through OIDC with required valid claims; verify account is available after successful authentication. Repeat with missing/invalid required claim; verify no account is created and user receives a recoverable login error. Account count/state is read through supported public product operation, not SQL as primary oracle.

### SYS02-PW-UI-04: explicit account-link confirmation

Source `7.5.3(b)`, behavior `BE-SYS02-05`. Federate with verified email matching existing local account. Assert no relationship change before explicit confirmation. Decline/cancel and verify accounts remain separate; repeat and explicitly confirm, then verify the federated identity is linked to the intended account without duplicate account creation.

### SYS02-PW-UI-05: provider failure and federated logout

Source `7.5.4(a)-(b)`, behaviors `BE-SYS02-06/07`. Configure fixture provider failure; assert return to login with recoverable explanation and no authenticated local session. On successful login, invoke federated logout; revisit protected route and assert local session is terminated.

### SYS02-PW-UI-06: password lifecycle

Source `10.5.1`-`10.5.6`, behaviors `BE-SYS02-10..16`. Exercise current-password requirement, forgot-password equal public response for known/unknown emails, one-time 15-minute token, exact invalid/expired error classes, strength boundaries, session revocation, identifier change current/other sessions, conflict rollback, audit and mail-fixture notice. Use fixture clock control; no wall-clock sleeps.

## APIRequestContext and browser-context assertions

- `SYS02-PW-API-01`: after logout/password reset/identifier change, call an existing protected public operation with prior session and assert access is revoked as required. `10.5.1`, `10.5.5`, `10.5.6(b)`.
- `SYS02-PW-API-02`: request reset for known and unknown emails and compare source-defined public response; inspect only captured fixture messages for eligible account.
- `SYS02-PW-COOKIE-01`: inspect browser cookie metadata after auth; require HttpOnly, SameSite=Lax or stricter, and Secure in production (`6.5.2`). Do not expose cookie value in artifacts.
- `SYS02-PW-SECRET-01`: inspect UI/API configuration readback and browser-visible payloads for secret absence (`6.5.4`, `11.4.5(b)` where workflow OAuth secret is in scope); do not inspect server environment/files.

## Final suite IDs

`FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, `FS-BASELINE-AUTH-CONTINUITY`.

Execution note (2026-09-16): the staged evaluator calls custom `/api/v1/auth/login`, `/api/v1/auth/session`, and `/api/v1/auth/federation/config` routes. These do not establish the source provider's canonical session, password-reset, federation redirect, or UI contracts; the adapter `100/100` is not final behavior evidence.
