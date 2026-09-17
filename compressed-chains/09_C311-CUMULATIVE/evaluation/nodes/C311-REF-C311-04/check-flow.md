# C311-04 check flow

## C31104-ID-01 — federation, linking and session
- **Source/status:** 7.5.1-7.5.4, 11.3.2-11.3.9 DELTA; authZ 4.3.3/6.5.1 inherited.
- **Actor/seed:** provider fixtures and task-supplied dummy identities; local account with verified matching email; fixed clock.
- **Actions/oracle:** OIDC member/staff and SAML staff login; confirm no account link before explicit user confirmation; test missing claims, invalid signature/audience/expired assertion/disallowed actor; logout IdP.
- **Oracle:** claims/roles map as specified; invalid identity fails and persisted account set stays unchanged; explicit link associates only after confirmation; session expires after 30m inactivity or 8h issuance, whichever first; logout invalidates immediately.
- **Negative/side effects:** use disposable identities; never log tokens/assertions/PII. Reset fixture/local users.
- **Final ref:** `Authentication and role scope`, `Authentication and role scope`.

## C31104-ACCT-01 — password and identifier lifecycle
- **Source/status:** 9.1.1-9.1.2, 10.5.1-10.5.6 DELTA.
- **Actor/seed:** test constituent with at least two sessions and verified mailbox; deterministic clock.
- **Actions/oracle:** compare forgot responses across known/unknown emails; consume reset token twice, test expired/newer token, policy boundaries; verify sessions/mail/audit; reauthenticate and change identifier, then collision.
- **Atomicity:** collision preserves identifier and sessions; reset failure does not alter credential; successful action revokes required sessions.
- **Cleanup:** revoke fixture messages/sessions and restore disposable account. Final ref `Authentication and role scope`, `Reports, exports, audit and privacy`.

## C31104-LOCALE-01
Change preference before/after sign-in; verify session/account retention and preserve valid form state per 6.7.2/8.4.1. Final ref `Browser compatibility`.
