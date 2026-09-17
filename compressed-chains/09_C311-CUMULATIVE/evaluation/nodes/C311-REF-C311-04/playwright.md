# C311-04 Playwright plan

**C31104-ID-01:** Use supplied OIDC/SAML fixtures for new staff/member login, existing local account with matching verified email, explicit account-link confirmation, invalid/missing claims and provider logout. Assert account/profile identity, role-visible landing behavior, account count unchanged on invalid claim and local session invalid after logout.

**C31104-ID-02:** As a member, change password/forgot/reset through named views. Verify same public forgot response for eligible/ineligible email, one captured reset email for eligible account, token one-use/expiry under `BENCHMARK_NOW`, policy error classes, session revocation and security notification. Change identifier after reauthentication and test collision.

No SCIM UI/API. Use Playwright browser identity redirects and the public mail fixture; APIRequestContext only for fixture-specified public CRM operations, not guessed identity routes.
