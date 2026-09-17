# C311-04 source clauses

Node increment: local/federated account lifecycle, account linking, sessions and language preference.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.5.1-7.5.4, 11.3.2-11.3.9 | DELTA | Staff OIDC/SAML and constituent OIDC sign-in; validate claims, provision/map account, require explicit matching-email link confirmation, preserve account set on invalid identity, enforce session expiry/logout and API client scopes. |
| 7.6.3, 9.1.1-9.1.2 | DELTA | Verified email/account association and profile/login identifier constraints; email replacement requires new-address verification. |
| 6.7.2(b)-(c), 8.4.1 | DELTA | Language persists in browser session and authenticated constituent account; language change preserves current page/server state/valid input. |
| 10.5.1-10.5.6 | DELTA if password/account lifecycle delivered here | Password change/forgot/reset, public-response uniformity, one-time/15-minute token, policy/session revocation/security mail and identifier collision behavior. |
| 7.11.1-7.11.3 | DELTA | Constituent can change login identifier after re-authentication; password change/forgot/reset are separate Chapter 10 flows; constituent can maintain Chapter 9 profile fields and multiplicity. |
| Generic SCIM surfaces | NO DIRECT SOURCE CLAUSE | No SCIM capability is specified by City311 spec. |

Final-ref: `Authentication and role scope`, `Browser compatibility`, `Authentication and role scope`, `Reports, exports, audit and privacy`.
