# Identity flow and server-side signout calibration

The real City Keycloak fixture was used in six isolated Docker deployments. The normal reference passed all 24 named checks; five separate product faults were detected. All calibration resources were removed. Each raw identity-matrix.json is the observed probe result; results.json is the build/cleanup index.

- Probe SHA-256: `bc7e19abc713bd65dbdfc71a5360c5383aa48490b24e09a9899dd505373f1789`
- Candidate module hashes and exact mutations are recorded in each variant directory.

| Variant | Result | Explicit failed observations |
| --- | --- | --- |
| oidc-callback-unavailable | DETECTED | oidc.1.callback |
| oidc-omits-email-scope | DETECTED | oidc.1.scopes |
| oidc-omits-pkce | DETECTED | oidc.1.pkce |
| oidc-start-unavailable | DETECTED | oidc.1.start |
| positive-matrix | PASS |  |
| signout-keeps-server-session | DETECTED | oidc.old-cookie-rejected, saml.old-cookie-rejected |

The matrix checks both anonymous provider start URLs, the public OIDC GET callback, Authorization Code response_type, PKCE S256 challenge and successful exchange against the supplied City client that requires PKCE, and all three requested scopes. Signout testing captures the original cookie, validates it before logout, then replays it unchanged after logout; both OIDC and SAML must reject it while another independent session remains valid. Clearing the browser cookie alone is explicitly detected.

Potential certification is limited to SYS-OIDC-FLOW and SYS-FEDERATED-SIGNOUT, both without DAG prerequisites. tools/certify_identity.py checks every current binding and receipt, so the current legacy OIDC assertion must also pass before certification.

Other identity Contracts remain incomplete. Existing unverified-email, unsigned-SAML and declined-token mutants establish useful defects, but do not collectively prove all OIDC issuer/audience/signature/expiry/nonce/state and each required claim, full SAML required-attribute matrix, invalid-account-set atomicity, every federated role, account/provider subject uniqueness, linkage no-mutation guarantees or real token expiry. No active promotion is justified for those complete Contracts by these receipts alone.
