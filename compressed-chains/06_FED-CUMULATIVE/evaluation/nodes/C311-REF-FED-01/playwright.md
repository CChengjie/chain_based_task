# FED-01 Playwright plan

**UI/API: N/A for the node delta.** The source specification names OIDC and SAML identity providers but does not name Corteza federation-node registration or a user-facing setup surface for it. Do not create a synthetic federation page or invent a node-registration API.

If this increment also exposes the separately required City311 sign-in behavior, test it only under stable scenarios owned by the C311 identity node: real provider redirect, returned user-visible outcome, and account/session result per 7.5/11.3. Do not award FED-01 source coverage for that adjacent feature.
