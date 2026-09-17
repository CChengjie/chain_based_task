# WEB-02 source clauses

Node increment: One/Admin apps for system, identity, roles, settings and API-gateway administration.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 2.1.4, 7.1.1-7.1.6, 12.4.1-12.4.2 | DELTA for named configuration surfaces | Authorized City/platform administrator configures branding and public content; preview/publication/version/rollback and public visibility follow source. |
| 7.5.1-7.5.4, 11.3.2-11.3.9 | DELTA for City311 identity surfaces only | OIDC/SAML login, claim validation/mapping, explicit verified-email linking confirmation, safe failure/account preservation, session expiry/logout. Generic identity-provider administration features are not independently specified. |
| 4.1.1, 4.3.3, 6.5.1 | INHERITED | Role and scope govern both routes and service operations; server authorization is independent of UI. |
| 7.13.1-7.13.2, 15.4.1 | DELTA for admin-help surface | Help keys/content are managed/versioned/localized and addressed by stable keys. |
| Generic One/Admin apps, API-gateway settings beyond named City311 configuration surfaces | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No required Corteza application names, API gateway admin form, or generic system settings list. |

Final-ref: `Configuration and administration`, `Authentication and role scope`, `Authentication and role scope`.
