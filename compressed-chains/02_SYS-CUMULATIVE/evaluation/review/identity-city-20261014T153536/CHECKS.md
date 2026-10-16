# City identity integration verification

This isolated check used the supplied Keycloak and SMTP images, the supplied realm,
the current reference Dockerfile, and a fresh PostgreSQL volume. The fixture only
changed deployment origins/client configuration and added dedicated test accounts.
The driver is retained beside this record. All resources owned by
`sys-identity-check-93498` were removed after the run.

The eight groups in `results.json` passed:

| Group | Behavior observed |
| --- | --- |
| OIDC staff | Authorization Code with PKCE S256, mandatory scopes, state/nonce parameters, real signed identity, stable provider/subject account, independent sessions and sign-out |
| OIDC unverified | Unverified email rejected; no authenticated profile |
| OIDC account link | Existing email requires confirmation, pending state has no session, decline invalidates token, confirm binds the existing local account, replay rejected |
| OIDC constituent | Only constituent role; administrator and staff operations denied |
| SAML success | Real City-signed assertion creates a session, staff roles/scopes projected, stable identity, independent sessions and sign-out |
| SAML missing claim | City-signed assertion lacking required role/scope attributes rejected |
| SAML tampering | Modifying signed NameID invalidates assertion and leaves no authenticated session |
| Identity outage | Both providers return specified 503 error; health remains 200; profile remains unauthenticated; City recovery readiness observed |

The preceding run in `identity-city-20261014T153349` exposed two evaluator defects,
preserved as evidence: an unsupported requirement that constituent scope arrays be
empty, and an uncaught temporary connection close while Keycloak restarted.
`evaluation/tools/test_identity_observations.py` reproduced both failures before
the observation fixes and passes afterwards. The reference was not changed to
satisfy those mistaken expectations.

This is not full Contract certification. It does not prove account-set immutability
on every rejected assertion, every signed-claim permutation, one-time credential
secrecy across every output, or real 15-minute link expiration. Cryptographic mock
tests cover further invalid OIDC and SAML inputs; long-horizon expiry checks remain
separate. No Contract was promoted to active on the strength of this record alone.
