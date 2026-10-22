# Final City identity flow calibration

The fixed City protocol probe ran against three valid response variants and six deliberately faulty temporary products. Every normal variant passed all 24 named checks; every fault was explicitly detected. Every calibration deployment, volume and owned network was removed.

- Probe SHA-256: `97b63d03a0ab7a8ca8495ea855231ef05ca2d5d6013c48fecd187f5272fb526a`
- `executed-matrix-probe.py` archives the probe. Per-variant `results.json` records the product module hash and cleanup; `mutation.json` records the principal fault; raw `identity-matrix.json` contains named observations.

| Variant | Outcome | Explicit core failures |
| --- | --- | --- |
| positive-matrix | PASS |  |
| positive-start-303 | PASS |  |
| positive-callback-redirect | PASS |  |
| signout-keeps-server-session | DETECTED | oidc.old-cookie-rejected, saml.old-cookie-rejected |
| oidc-start-unavailable | DETECTED | oidc.1.start |
| identity-start-wrong-origin | DETECTED | oidc.1.start, saml.1.start |
| oidc-callback-unavailable | DETECTED | oidc.1.callback |
| oidc-omits-pkce | DETECTED | oidc.1.pkce |
| oidc-omits-email-scope | DETECTED | oidc.1.scopes |

The valid variants exercise ordinary 302 starts, 303 starts, and callbacks that establish a session then return 303 with no actor JSON. Success is observed through the specified session projection. The callback redirect is not followed. Linking-pending responses remain subject to their exact prescribed fields. Failed/unverified identity outcomes are checked through session absence, without inventing a required rejection status.

Before sending City login credentials, every start URL, login form action and SAML intermediate redirect is constrained to the exact supplied City scheme/host/port. OIDC return paths must use the application origin and prescribed callback path. Wrong-origin product redirects fail before any outbound follow-up. Session revocation captures the original cookie and replays it after signout, independently of browser cookie clearing; both OIDC and SAML are checked, retaining a second independent session.

The normal reference module hash was 0c32ebf2f862fc05d525790d410cc1c9639866840a0c1e05315ba91167ca8217. During the final two variant copies, the product team landed the independent SAML URL compatibility fix, so their baseline module hash is 079a45f5960bfdf668e579751fcd7a9f0eebc9d8bf520f80b386216c1f8361dc. Per-variant hashes preserve that distinction. Final combined-reference acceptance must come from the current full runner, not this earlier standalone positive.

`tools/certify_identity.py` proposes only SYS-OIDC-FLOW and SYS-FEDERATED-SIGNOUT. It requires every current bound assertion, including new probe assertions, to PASS in the supplied current runner receipt, binds each raw observation by SHA-256, additionally checks the standalone positive inventory and the named core defect receipt. No other identity Contract is certified by these observations.
