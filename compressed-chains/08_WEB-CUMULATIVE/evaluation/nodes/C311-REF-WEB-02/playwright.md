# WEB-02 Playwright plan

**WEB02-UI-01:** Sign in as platform administrator using supplied credentials; edit one branding field and one named content object. Preview without publishing and verify public visitor still sees prior published version; publish, verify public change; roll back and verify prior version restored. Verify logo alternative text/contrast and admin-only access.

**WEB02-UI-02:** Use the supplied OIDC staff/member and SAML staff providers for valid sign-in, verified-email account-link confirmation, invalid claims and logout. Observe account/session behavior, not provider internals. Any identity-provider configuration screen not specified by the source is not scored. Use actual app navigation, not invented routes. APIRequestContext only for public source-defined auth/service APIs; no auth-admin endpoint is named in the spec.
