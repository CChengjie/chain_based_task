# WEB-02 check flow

## WEB02-ADMIN-01 — brand/content administration
- **Source/status:** 2.1.4, 7.1.1-7.1.6, 12.4.1-12.4.2 DELTA; 4.1/4.3 authorization INHERITED.
- **Actor/seed:** supplied platform-admin and non-admin; existing published version; disposable organization branding/content.
- **Actions:** edit values, preview at mobile/tablet/desktop, inspect public portal before publication, explicitly publish, inspect after, view history, rollback.
- **Oracle:** preview is not live; only publication updates public surface; rollback restores previous published version; required objects support draft/preview/publication/history/rollback; alt text and source contrast requirement hold.
- **Negative/side effects:** non-admin cannot configure; unpublished draft never leaks publicly. Cleanup by restoring seeded published version.
- **Final ref:** `Configuration and administration`, `Authentication and role scope`.

## WEB02-ID-01 — federated sign-in/link/logout
- **Source/status:** 7.5.1-7.5.4, 11.3.2-11.3.9 DELTA; 4.3/6.5.1 INHERITED.
- **Actor/seed:** provider fixture supplies documented claims; existing local constituent with same verified email and separate new staff fixture account.
- **Actions/oracle:** complete OIDC/SAML sign-in, explicit link confirmation, negative invalid-claim cases, then IdP logout. Invalid provider outcomes preserve account set; logout invalidates local session immediately.
- **Side effects/cleanup:** use disposable identities; reset provider fixture. Final ref: `Authentication and role scope`, `Authentication and role scope`.
