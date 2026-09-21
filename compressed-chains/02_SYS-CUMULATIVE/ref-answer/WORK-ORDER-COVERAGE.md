# SYS Work-order Coverage

This file is the item-by-item review of the SYS behavior contract against the
`ref-answer/customer-system` source. `PASS` means the visible implementation
and the available smoke check cover the item. `PARTIAL` means only the listed
subset is implemented. `FAIL` means the reference has no compliant behavior.
`BLOCKED` means the contract requires a fixture or UI surface not supplied by
this chain.

| Work-order implementation sequence | Contract provision | Result | Code / verification evidence |
| --- | --- | --- | --- |
| SYS-01.1 | 4.1.1 role and record-scope matrix | PARTIAL | `cmd/app/06_sys01.go` provides a small permission map and protected route; department/district record list and direct-scope behavior are absent. |
| SYS-01.2 | 4.3.1 authenticated denial is 403/FORBIDDEN | PASS | `06_sys01.go` calls `forbidden`; direct route uses `system.read`. |
| SYS-01.3 | 4.3.2 unauthenticated protected access is 401/UNAUTHENTICATED | PASS | `cmd/app/main.go` `authenticatedActor` and `06_sys01.go` protected route; smoke assertion `SYS-RBAC-01` passes with 401. |
| SYS-01.4 | 4.3.3 and 6.5.1 UI and service enforce the same decision | PARTIAL | Direct API gate is present; no actual City311 UI route or record operation is supplied. |
| SYS-01.5 | management writes require independent authorization | PASS | Role grant/revoke and user creation now require an authenticated platform admin or explicit write permission. |
| SYS-02.1 | 3.3.2 seeded staff login/logout | PASS | `07_sys02.go` verifies seeded credentials and removes the session on logout; local route smoke passes. |
| SYS-02.2 | 7.5.1-7.5.4 OIDC/SAML, claim validation, linking, federated logout/errors | PARTIAL | OIDC discovery/token plumbing exists in `identity.go`; SAML, claim provisioning, consented linking, and callback logout are absent. |
| SYS-02.3 | 6.5.2 secure auth-cookie attributes | FAIL | The adapter uses `X-Session`, not an HttpOnly/SameSite/Secure cookie flow. |
| SYS-02.4 | 6.5.4 secret redaction | PARTIAL | Provider errors are generic and runtime secrets are not returned; complete browser/readback verification is unavailable. |
| SYS-02.5 | 10.5.1-10.5.6 password and identifier lifecycle | FAIL | No current-password change, reset token lifetime/one-time use, strength policy, session revocation matrix, or notification flow. |
| SYS-03.1 | 7.1 admin brand/content preview, publish, history, rollback | FAIL | Settings and labels are simple key/value adapters; no draft/version/public lifecycle. |
| SYS-03.2 | 6.7.1-6.7.3 EN/ES/VI catalog and fallback | PARTIAL | Locale endpoint has an English fallback and one German sample only; required catalog and preference persistence are absent. |
| SYS-03.3 | 10.7.1-10.7.2 stale write returns 409/VERSION_CONFLICT | FAIL | Revision increments but PUT does not accept/compare a caller version. |
| SYS-04.1 | 7.8.4, 9.3.6-9.3.7 reminder lifecycle and append-only follow-up | PARTIAL | Create/list plus audit append are present; snooze, complete, cancel, recipient/channel rules, and full follow-up fields are absent. |
| SYS-04.2 | 9.7.1-9.7.4 scoped immutable audit and retention | PARTIAL | `actionlog` exposes append-only in-memory/persisted events; role scope, retention metadata, and export are absent. |
| SYS-04.3 | 7.4.1-7.4.4 ICS import/export | FAIL | No calendar exchange endpoint or UID/time-zone/cancellation behavior. |
| SYS-04.4 | 10.6 and 11.5 mail retry/idempotency/template delivery | FAIL | SMTP check is a deterministic unavailable response; no mail fixture integration or retry state. |
| SYS-05.1 | 7.7.1 and 9.4 attachment validation/authorization | PARTIAL | Metadata create/read has owner/admin authorization; size, MIME, count, path stripping, request association, and byte download are absent. |
| SYS-05.2 | 6.5.3/11.5.7 safe HTML template preview/send | FAIL | No template storage, allowlist sanitizer, preview, or send operation. |
| SYS-05.3 | 7.12.1 and 9.8 report catalog/export | PARTIAL | A role-gated placeholder report exists; the five required reports, filters, sorting, sharing, and CSV contract are absent. |

## Verification

The following checks pass after the repair:

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-unified.mjs ref-answer
git diff --check
```

The SYS smoke result is 5/5 PASS: health 200, invalid login 401, missing
credentials on protected API 401, attachment create 201, and authorized read
200. The smoke result is deliberately narrower than the contract table above.

