# C311-REF-SYS-02 Check Flow

## Deterministic setup

1. Pin candidate commit, browser versions, identity fixture version/config, mail fixture, seed revision, and isolated tenant. Reset from public seed (`3.4.1`, Appendix `15.2`) and use only synthetic identities.
2. Freeze clock at `BENCHMARK_NOW`; fixture must support advancing exactly to token issue time + 15 minutes and resetting. Set OIDC/SAML claims for valid, missing-required-claim, and verified-email-match actors.
3. Create isolated browser contexts for each actor/session. Prevent real external network, disable screenshots/traces that record secrets or redact them before retention.
4. Record initial public account/session state and baseline mail-fixture capture. Verify fixture can inject IdP failure and restore successful response.

## Ordered flow

1. Run `SYS02-PW-UI-01` for seeded staff local login/logout (`3.3.2`). Confirm protected access is unavailable after logout.
2. Run staff OIDC and SAML journeys (`SYS02-PW-UI-02`) and constituent OIDC (`SYS02-PW-UI-03`); capture final actor identity, callback outcome, and account state.
3. Test invalid/missing claims and assert no user/account side effect (`7.5.3(a)`).
4. Test verified-email collision twice: decline/cancel link and verify no relationship change; then explicitly confirm and verify one intended account linkage (`7.5.3(b)`).
5. Inject provider failure and assert recoverable login return; then perform successful login/federated logout and test old local session (`7.5.4`).
6. Inspect cookie attributes and public configuration/readback for secrets (`6.5.2`, `6.5.4`). Redact all cookie values.
7. Exercise password change, forgot-password parity, reset issuance/expiration/reuse, strength boundaries, reset session invalidation, identifier change session/audit/mail outcomes, and collision atomicity (`10.5.1`-`10.5.6`). Drive time via fixture, not sleeps.
8. Verify prior sessions against an actual protected public product operation after each required invalidation; collect mail and audit through supported fixture/product views.
9. Restore public seed and IdP/mail fixtures; remove only test identities/data created for this run through supported operations. Preserve baseline seeded actors and audit evidence required for evaluation.

## Evidence and final suite

Retain candidate SHA, seed/fixture versions, actor pseudonyms, claim class (not claim values), UI journey outcomes, public request status/error classes, cookie attribute names only, before/after account/session counts, redacted mail capture metadata, audit event metadata, and cleanup result. Final IDs: `FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, `FS-BASELINE-AUTH-CONTINUITY`.

## Isolation warning

The test must not use the staged SYS-02 adapter as identity evidence. An IdP fixture response alone does not prove the product created the correct account, linked only after consent, terminated sessions, emitted audit/notice side effects, or enforced cookie attributes.
