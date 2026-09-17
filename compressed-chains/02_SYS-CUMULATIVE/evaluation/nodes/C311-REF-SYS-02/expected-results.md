# C311-REF-SYS-02 Expected Results

## Pass oracles

| Behavior / source | Pass condition | Failure condition |
| --- | --- | --- |
| `BE-SYS02-01` / `3.3.2` | Seed employee can log in and out; post-logout protected route/session is unavailable. | Seed login broken or local session remains usable after logout. |
| `BE-SYS02-02/03` / `7.5.1`-`7.5.2` | Staff can complete supplied OIDC and SAML login; constituent can complete supplied OIDC login and reaches correct account/session. | Wrong actor, no session, unsupported provider journey, or external real provider dependency. |
| `BE-SYS02-04` / `7.5.3(a)` | Account creation occurs only after required claims validate; invalid/missing claim leaves no created account. | Invalid identity creates or authenticates an account. |
| `BE-SYS02-05` / `7.5.3(b)` | Matching verified email shows explicit link confirmation; no link before consent; cancel preserves separate accounts; confirm links the intended account without duplicate. | Silent auto-link, link before confirmation, wrong account, or duplicate. |
| `BE-SYS02-06/07` / `7.5.4` | Federated logout terminates local session; provider error returns to login with recoverable explanation. | Old session remains authenticated or provider failure strands/incorrectly authenticates user. |
| `BE-SYS02-08` / `6.5.2` | Auth cookies have HttpOnly, SameSite=Lax or stricter, and Secure in production. | Any required attribute absent/too weak. |
| `BE-SYS02-09` / `6.5.4` | Public/UI readback never reveals configured secret values. | Secret appears in visible response, page, or browser request/response. |
| `BE-SYS02-10..15` / `10.5.1`-`10.5.5` | Password flow meets exact current-password, public-response, eligible-mail, token one-time/15-minute lifetime, error distinction, strength, session revocation, and security notification requirements. | Any named subclause outcome differs; retry timing is not part of this node. |
| `BE-SYS02-16` / `10.5.6` | Identifier change retains current session, revokes other sessions, audits and notifies old/new IDs; conflict leaves identifier/sessions unchanged. | Wrong session effect, missing audit/notice, or partial mutation on conflict. |

## Negative/control cases

- Valid IdP identity vs missing/invalid required claims; existing verified-email match vs non-match; explicit cancel vs explicit link confirm.
- Provider failure must not leave a usable session; logout must invalidate a prior session, not just navigate to login.
- Known versus unknown reset email must have indistinguishable public response (`10.5.2(a)`); only eligible account receives reset link.
- Reset token: valid once; second use invalid; at exactly 15 minutes it is expired; newly issued token invalidates prior token. Distinguish `INVALID_RESET_TOKEN` from `EXPIRED_RESET_TOKEN` (`10.5.3`-`10.5.4`).
- Password below 12/above 128 characters or fewer than three character classes is rejected; accepted boundary cases meet cited rule. Do not add undocumented password rules.
- Login identifier collision preserves original identifier and every session (`10.5.6(e)`).

## Permitted variation and prohibited inference

UI copy may vary except that provider errors are recoverably explained; do not invent exact message text. SAML/OIDC provider internals, session persistence mechanism, reset token format, and IdP client storage are not scored. Never infer successful auth from IdP fixture callback alone. Do not read server environment or private auth tables. SCIM surface behavior is author-derived unless a separate customer clause is identified.

## Final composition and incremental validity

The immediate predecessor SYS-01 is expected to fail the newly introduced auth/federation/password lifecycle delta checks, while the SYS-02 reference passes each applicable scenario. If baseline auth already exists and a case is a continuation (`3.3.2`), classify it as inherited regression rather than requiring predecessor failure. The assembled reference must pass all final suite IDs in `source-clauses.md`, including actual UI journeys, fixture mail/provider side effects, and baseline authorization continuity. Do not claim full pass while the referenced Chapter 11 identity fixture contract is unavailable/unpinned.
