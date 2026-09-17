# C311-REF-SYS-02 Source Clauses

## Node boundary

The node plan adds local authentication, sessions, password lifecycle, OIDC/SAML clients, and SCIM surfaces. Direct City311 requirements cover employee/member login and federation/password outcomes. Generic SCIM and protocol configuration CRUD are not themselves requested unless needed to expose those outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 3.3.2 | Seed employee users must remain able to log in and log out. | DELTA for local login/logout at this staged auth node; retain as final regression. | BE-SYS02-01; FS-BASELINE-LOGIN |
| 7.5.1 | Employees must be able to sign in through provided OIDC and SAML 2.0 providers. | DELTA | BE-SYS02-02; FS-STAFF-FEDERATION |
| 7.5.2 | External constituent accounts must be able to sign in through provided OIDC provider. | DELTA | BE-SYS02-03; FS-CONSTITUENT-OIDC |
| 7.5.3(a)-(b) | First federated login creates an account only after required claims are validated; matching verified email requires explicit account-link confirmation before changing account relationship. | DELTA | BE-SYS02-04, BE-SYS02-05; FS-FEDERATION-FIRST-LINK |
| 7.5.4(a)-(b) | Federated logout terminates local session; identity-provider errors return user to login with a recoverable explanation. | DELTA | BE-SYS02-06, BE-SYS02-07; FS-FEDERATION-LOGOUT-ERROR |
| 6.5.2(a)-(b) | Session cookies are HttpOnly and SameSite=Lax or stricter, and Secure in production. | DELTA, externally observable browser cookie attributes. | BE-SYS02-08; FS-SESSION-COOKIE |
| 6.5.4 | Secrets come from runtime configuration and are restricted to server-side runtime. | DELTA for non-disclosure through public/UI configuration responses; secret storage mechanism is not prescribed. | BE-SYS02-09; FS-SECRET-REDACTION |
| 10.5.1 | Password change requires current password and revokes all other sessions on success. | DELTA | BE-SYS02-10; FS-PASSWORD-LIFECYCLE |
| 10.5.2(a)-(b) | Forgot-password request returns same public response for every submitted email and sends eligible accounts one reset link through mail fixture. | DELTA | BE-SYS02-11; FS-PASSWORD-LIFECYCLE |
| 10.5.3 | Reset token is one-time; expires 15 minutes after issue; invalidated immediately after successful reset or issuance of a new token. | DELTA | BE-SYS02-12; FS-PASSWORD-LIFECYCLE |
| 10.5.4(a)-(c) | Password strength is 12-128 chars and at least three of uppercase/lowercase/digit/symbol; outcomes distinguish `INVALID_RESET_TOKEN` and `EXPIRED_RESET_TOKEN`; reset-request step uses common response. | DELTA | BE-SYS02-13, BE-SYS02-14; FS-PASSWORD-LIFECYCLE |
| 10.5.5 | Successful reset revokes all existing sessions and sends account security notification. | DELTA | BE-SYS02-15; FS-PASSWORD-LIFECYCLE |
| 10.5.6(a)-(e) | Login-identifier change retains current session, revokes other sessions, creates audit event, sends old/new identifier security notice; conflict leaves identifier and sessions unchanged. | DELTA | BE-SYS02-16; FS-ACCOUNT-MAINTENANCE |
| 3.2.2, 3.3.5 | Continue baseline auth/permission model and preserve existing API-client auth/permission behavior for unchanged endpoints. | INHERITED regression. | FS-BASELINE-AUTH-CONTINUITY |
| 4.3.1-4.3.3, 6.5.1 | Preserve explicit 403/`FORBIDDEN`, 401/`UNAUTHENTICATED`, UI/service authorization, and server-side enforcement. | INHERITED from SYS-01; rerun final suite. | FS-AUTH-HTTP-ERRORS, FS-AUTH-UI-DENIAL |

## Author-derived, deferred, and source gaps

- `AUTHOR-DERIVED`: SCIM endpoints and protocol-configuration CRUD as standalone features; exact session duration, cookie path/domain, login rate limits, MFA, lockout threshold, reset-email copy, or token transport not stated in cited provisions.
- `SOURCE GAP`: `7.5.3` references required claims under Chapter 11, but those claim details must be read from the OIDC/identity fixture contract, not inferred here. The fixture contract and reset-token mail delivery must be pinned before a deterministic run.
- No generic auth adapter endpoint or simulated IdP state is product evidence. Use the provided identity provider fixture and actual product login callbacks.

## Behavior contracts

- **BE-SYS02-01** (`3.3.2`): seeded staff can log in and log out.
- **BE-SYS02-02/03** (`7.5.1`/`7.5.2`): staff OIDC/SAML and constituent OIDC successful journeys return the right actor to an authenticated application session.
- **BE-SYS02-04/05** (`7.5.3`): invalid/missing required claims do not create an account; verified-email match cannot link until explicit confirmation.
- **BE-SYS02-06/07** (`7.5.4`): federated logout invalidates local session; provider failure is recoverable and returns to login.
- **BE-SYS02-08/09** (`6.5.2`, `6.5.4`): cookie flags meet clause and secrets never appear in user-visible/public responses.
- **BE-SYS02-10..16** (`10.5.1`-`10.5.6`): password and identifier lifecycle outcomes match each cited subclause, including exact token lifetime/error distinction, session effects, audit, and notices.

## Final suite membership

Deduplicated final suites: `FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, and inherited auth regression suites.
