# SYS Work-order Coverage

This file is a chronological item-by-item review of the SYS behavior contract
against the `ref-answer/customer-system` source. Later dated sections supersede
earlier snapshots. `PASS` means the visible implementation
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
| SYS-02.1 | 3.3.2 seeded staff login/logout | PASS | `main.go` now seeds an active staff account from `SEED_STAFF_PASSWORD` with a bcrypt password hash; `07_sys02.go` verifies credentials and removes the session on logout. `sys_seed_test.go` rejects the former hard-coded password. |
| SYS-02.2 | 7.5.1-7.5.4 OIDC/SAML, claim validation, linking, federated logout/errors | PARTIAL | OIDC discovery/token plumbing exists in `identity.go`; the external mock now provides deterministic SAML metadata/assertion, but product claim provisioning, consented linking, and callback logout are absent. |
| SYS-02.3 | 6.5.2 secure auth-cookie attributes | PASS | `sys_session.go` sets and clears the canonical `city311_session` HttpOnly, SameSite=Lax cookie; Secure is enabled for HTTPS `APP_BASE_URL`. The legacy `07_sys02.go` route remains for compatibility. |
| SYS-02.4 | 6.5.4 secret redaction | PARTIAL | Provider errors are generic and runtime secrets are not returned; complete browser/readback verification is unavailable. |
| SYS-02.5 | 10.5.1-10.5.6 password and identifier lifecycle | PARTIAL | Current-password change, 12..128/three-class strength checks, 15-minute one-time reset tokens, and session revocation are implemented; identifier collision, audit notification delivery, and public mail parity remain. |
| SYS-03.1 | 7.1 admin brand/content preview, publish, history, rollback | FAIL | Settings and labels are simple key/value adapters; no draft/version/public lifecycle. |
| SYS-03.2 | 6.7.1-6.7.3 EN/ES/VI catalog and fallback | PARTIAL | FND public help and status labels now use the complete supplied EN/ES/VI catalogue with English fallback; SYS publication lifecycle and administrator-managed catalogue versions remain absent. |
| SYS-03.3 | 10.7.1-10.7.2 stale write returns 409/VERSION_CONFLICT | PASS | `08_sys03.go` compares the optional caller version and returns 409 with `current_version` without mutating the value. |
| SYS-04.1 | 7.8.4, 9.3.6-9.3.7 reminder lifecycle and append-only follow-up | PARTIAL | Create/list, recipient/channel defaults, explicit snooze/complete/cancel, ICS UID update/cancel, and audit append are present; notification delivery and full follow-up schema remain. |
| SYS-04.2 | 9.7.1-9.7.4 scoped immutable audit and retention | PARTIAL | `actionlog` exposes append-only in-memory/persisted events; role scope, retention metadata, and export are absent. |
| SYS-04.3 | 7.4.1-7.4.4 ICS import/export | PARTIAL | `/api/v1/system/calendar/import` and `/export` implement UID update, known cancellation, unknown-cancel ignore, and calendar fields; timezone validation and full fixture round-trip remain. |
| SYS-04.4 | 10.6 and 11.5 mail retry/idempotency/template delivery | FAIL | SMTP check is a deterministic unavailable response; no mail fixture integration or retry state. |
| SYS-05.1 | 7.7.1 and 9.4 attachment validation/authorization | PARTIAL | Owner/admin authorization plus path stripping, MIME allowlist, base64 decoding and 10 MiB validation are implemented; five-file count, request association, object bytes and download scope remain. |
| SYS-05.2 | 6.5.3/11.5.7 safe HTML template preview/send | PARTIAL | A server-side sanitizer endpoint removes script tags; template persistence, complete allowlist, preview, and mail delivery remain. |
| SYS-05.3 | 7.12.1 and 9.8 report catalog/export | PARTIAL | Five required report names/field sets and UTF-8 CSV output are exposed; real records, filters, sorting, grouping and sharing scope remain. |

## Verification

The following checks pass after the repair:

```text
(cd ref-answer/customer-system && go test ./...)
(cd ref-answer/customer-system && go test -race ./cmd/app)
(cd ref-answer/customer-system && go vet ./cmd/app)
git diff --check
```

An earlier SYS smoke run reported 5/5 PASS (health, invalid login, missing
credentials, attachment create and authorized read). This turn's local smoke
could not start because Playwright was not installed in that worktree; the
Docker-based `bash ./run.sh --release` evaluations below did run to completion.
The smoke result is deliberately narrower than the contract table above.

The newly added API boundaries also compile and are covered by the Go suite:
cookie issuance/revocation, password change/reset validation, settings stale
version rejection, reminder lifecycle transitions, ICS UID import/export,
attachment filename/MIME/size validation, report catalogue/CSV output, and
template script rejection.

The later release evaluation reached 74.91/100 (current 10/13 active
contracts, inherited 18/37) but remained `RELEASE_FAIL`. The active SYS
delivery contracts were missing a root `DELIVERY-NOTES.md`; the new notes now
declare actual launch, configuration, seed and evidence fields. They explicitly
mark PostgreSQL migrations as `not_implemented`, because the current product
still stores records in JSON. No migration compliance is claimed. The seeded
staff password now uses the declared environment input. The release must be
rerun to establish the effect of these later changes.

An additional inherited FND API boundary now gives unknown `/api/` paths a
typed JSON `NOT_FOUND` response instead of Go's plain-text default 404.
`sys_api_boundary_test.go` covers the status and envelope; this is not a claim
that the other inherited FND failures are resolved.

The third SYS release evaluation, after delivery notes and configured seed
credentials, reached 79.88/100 while remaining `RELEASE_FAIL`: current active
contracts 12/13, inherited active contracts 19/37, current assertions 236/341,
and inherited assertions 212/429. The only failing current active contract is
`SYS-DELIVERY-MIGRATION-MODE`, accurately reflecting the missing PostgreSQL
migration. The typed unknown-route change was committed after this run and
requires its own release verification.

Request correlation now preserves a valid caller `X-Request-Id` and replaces
missing or invalid values with independent random identifiers. The targeted
`TestRequestIDSelection` covers reuse and replacement. Completion-log
correlation and the other FND observability provisions still need separate
implementation and evaluation.

The fourth SYS release evaluation, including the typed unknown-route repair,
reached 81.99/100 and remained `RELEASE_FAIL`: current active contracts 12/13,
inherited active contracts 21/37, current assertions 245/341, and inherited
assertions 251/429. The request-correlation change followed this snapshot;
its release result is recorded separately after the next run.

The fifth SYS release evaluation, with request correlation included, reached
83.04/100 and remained `RELEASE_FAIL`: current active contracts 12/13,
inherited active contracts 22/37, current assertions 245/341, and inherited
assertions 254/429. `SYS-DELIVERY-MIGRATION-MODE` remains the only failed
current active contract. The evaluator does not close the many partial/deferred
SYS requirements or the 15 failed inherited active contracts.

## Cumulative repair verification, 2026-09-23

SYS ref-answer retains every file path in its own B. However, SYS B is not the
same tree as FND ref-answer (8 missing, 1,034 extra, 8 changed paths), so the
FND -> SYS cumulative condition still fails. See
`../../CHAIN-LINEAGE-REPORT.md` for all stage boundaries.

The FND 12.1-12.18 help and vocabulary behavior was restored in SYS. The
embedded catalogue has the same SHA-256 as FND's file. Go tests cover all
eight help keys, language selection, query-over-cookie precedence, the exact
vocabulary inventory, and missing VI translation fallback. SYS's pre-existing
12.19-12.23 preference endpoint remains in `11_sys_accounts.go`. After this
repair, the SYS release result increased from 83.04 to 87.25/100, while
remaining `RELEASE_FAIL`.

FND 2.1-2.5 build identity was then restored: Docker accepts `BUILD_VERSION`,
embeds it at link time, and the executable prints it with a newline from the
`version` subcommand before runtime configuration is read. The default and an
explicit override both passed local execution. After this second repair, SYS
release reached 87.78/100, inherited 27/37 active contracts and current 12/13.
`FND-VERSION-OUTPUT` and the embedded identity check pass. The release still
fails because `SYS-DELIVERY-MIGRATION-MODE` is not implemented; JSON state
persistence is not a PostgreSQL migration. Ten inherited active contracts and
many partial/deferred requirements remain open. No complete SYS compliance or
next-B lineage is claimed.

## Baseline lineage repair, 2026-09-23

The SYS B tree is now an exact copy of FND ref-answer by relative path and
SHA-256 content (0 missing, 0 extra, 0 changed; `.DS_Store` excluded). Its
`go test ./...` passes. SYS ref-answer retains every new B file path and
keeps the SYS-specific handlers. The ref-answer runtime now also carries FND
PostgreSQL readiness and sentinel operations, initial help schema, request
completion logging, authenticated route-bounded metrics, and the FND language
catalogue. `go test ./...`, `go test -race ./cmd/app`, and `go vet ./cmd/app`
pass for the integrated answer.

The subsequent `evaluation/run.sh --release` reports B 68.48/100 and SYS
ref-answer 93.57/100, but still `RELEASE_FAIL`. Ref inherited assertions are
419/429 and current assertions are 245/341; current active contracts remain
12/13. SYS product state is still persisted to JSON, not the required
PostgreSQL migrations, so `SYS-DELIVERY-MIGRATION-MODE` is not claimed as
fixed. FND and SYS work-orders require mutually different exact YAML key sets
in one `DELIVERY-NOTES.md` block; both cannot pass literal exact-key checks
without a contract/evaluator resolution. The shutdown timeline shows an
orderly exit within one second, but both B and ref were scored FAIL by
assertions expecting fields not present in the recorded timeline. These
failures are documented rather than hidden. SYS ref-answer is also not yet
the DATA B tree; that successor boundary remains for a separate repair.

## PostgreSQL state migration, 2026-09-23

The previous `not_implemented` migration declaration and JSON-only persistence
described above were repaired in commit `1057b5d`. Startup now creates the
`sys_state` PostgreSQL table and schema-migration record before readiness.
On an empty table, it imports a prior `/data/state.json` once; all subsequent
SYS state saves use PostgreSQL. The JSONB row remains a compact state adapter,
not a claim that every SYS domain record has a normalized model or that
remaining provisioning obligations are complete.

An isolated PostgreSQL integration test passed: it imported legacy JSON,
saved a new value to the database, restarted the application state, read the
new value, and confirmed that the old file was not rewritten. The temporary
test container was stopped and automatically removed. `go test ./...`,
`go test -race ./cmd/app`, and `go vet ./cmd/app` also pass.

The new `evaluation/run.sh --release` result is ref-answer **96.32/100**, still
`RELEASE_FAIL`. SYS current active contracts are **13/13 PASS**; inherited FND
active contracts are **33/37 PASS**. `SYS-DELIVERY-MIGRATION-MODE` is now PASS.
The remaining inherited failures are `FND-SHUTDOWN-REQUEST-ADMISSION`,
`FND-SHUTDOWN-EXIT-DEADLINE`, `FND-DELIVERY-NOTES-FORMAT`, and
`FND-DELIVERY-CONFIGURATION-INVENTORY`. The shutdown timeline records SIGTERM
and exit code 0 in 0 seconds, but the evaluator's assertion requires different
fields and scores both B and ref FAIL. The FND and SYS notes contracts demand
different exact YAML key sets, so this SYS delivery cannot satisfy both
literal exact-key checks in one block. The evaluator still classifies 21 SYS
contracts as PARTIAL and 140 as DEFERRED; 100/100 for the 13 active current
contracts does not close them.

## Canonical session and authority repair, 2026-09-23

| Work-order sequence | Provisions | Result | Implementation and verification |
| --- | --- | --- | --- |
| SYS-01.3 | 8.1-8.4 | PARTIAL | `main.go` no longer trusts caller-supplied `X-Actor` for `authenticatedActor`; protected and role-management routes use server-held session state. SYS-04 still has separate unauthenticated routes and audit attribution from `X-Actor`, so whole-system authorization is not claimed. |
| SYS-02.1 | 7.12-7.13, 9.2-9.4 | PARTIAL | `sys_session.go` accepts identifier or email, rejects inactive accounts and uses the same `401/UNAUTHENTICATED` response for unknown identifier or wrong password. Other account lifecycle requirements remain open. |
| SYS-02.3 | 8.6-8.10, 9.5-9.14 | PARTIAL | Canonical `GET/POST/DELETE /api/v1/session` now returns a visitor or authenticated projection, issues an opaque random `city311_session` cookie, and revokes only the calling token. `main.go` persists 30-minute idle and 8-hour absolute clocks, checked on every authenticated request. Projection roles/districts are not backed by the complete contract role model. |
| SYS-02.5 | 10.8-10.9, 10.20 | PARTIAL | Password change retains the calling session and removes the others; reset revokes all sessions and their persisted clocks. The remaining identifier lifecycle and mail requirements are not covered. |

`go test ./...`, `go test -race ./cmd/app`, `go vet ./cmd/app`, and
`git diff --check` passed. `TestCanonicalSessionLifecycleAndExpiry` covers
unknown/wrong credentials, projection keys, HTTPS cookie attributes, independent
logout, idle and absolute expiry after state reload. An additional spoofed
`X-Actor` test verifies the direct role-management boundary.

The SYS release evaluation after these changes is **96.32/100,
RELEASE_FAIL**. Current active contracts remain **13/13 PASS** with current
assertions **255/341** (up from 245/341); inherited FND active contracts
remain **33/37 PASS**, inherited assertions **419/429**. The evaluator
positively observes optional/invalid session GET, unknown-identity sign-in
denial, and unauthenticated sign-out. It does not exercise a real positive
login fixture or the expiration clock; those are covered by the Go tests only.
The four inherited active failures and the 21 PARTIAL / 140 DEFERRED SYS
contracts remain open. Evaluation evidence stays untracked and is not part of
this commit.

## SYS-04 authorization and account profile repair, 2026-09-23

| Work-order sequence | Provisions | Result | Implementation and verification |
| --- | --- | --- | --- |
| SYS-01.3 | 8.1-8.4 | PARTIAL | `09_sys04.go` now requires a valid server-held session and a route-specific permission (or platform-administrator authority) before queue, reminder, calendar, audit-log, and SMTP-check access. Unauthenticated callers receive 401; authenticated callers without authority receive 403, with no queue/reminder/audit mutation. Full record-level scope remains open. |
| SYS-04.1 | 7.1, 8.1-8.4 | PARTIAL | Reminder reads and writes now use server-side checks and record the authenticated actor rather than `X-Actor`. Recipient defaults to that actor. Full reminder schema and delivery are still missing. |
| SYS-04.2 | 5.3-5.4, 15.4-15.9 | PARTIAL | Action-log access is gated; queue audit no longer includes its payload, and SYS-04 events cannot claim an actor from a request header. Contract-shaped audit records, scope, filters, export, and retention remain absent. |
| SYS-04.3 | 7.1, 8.1-8.4 | PARTIAL | Calendar import/export require server-side permissions; import events use the authenticated actor. ICS validation and exact round-trip behavior remain open. |
| SYS-02.1 | 6.10-6.13 | PARTIAL | `sys_profile.go` implements authenticated `GET/PATCH /api/v1/account/profile`; only display name, preferred language, and constituent category/opt-out are editable. Email and login identifier cannot be changed by profile updates. Other account lifecycle requirements remain open. |

`TestSYS04RequiresServerHeldAuthority` verifies spoofed `X-Actor` requests
cannot read or mutate SYS-04 state, unprivileged sessions get 403, and the
queue audit does not retain its payload. `TestSYSProfileReadAndEditableFields`
verifies 401, read projection, partial updates, invalid-field rejection,
and preservation of login identity and verified email. `go test ./...`,
`go test -race ./cmd/app`, `go vet ./cmd/app`, and `git diff --check` pass.

The new release evaluation remains **96.32/100, RELEASE_FAIL**: current
active contracts **13/13 PASS**, current assertions **263/341** (previously
255/341), inherited FND active contracts **33/37 PASS** and assertions
**419/429**. The evaluator observes the new unauthenticated profile boundary;
it does not supply a positive staff/constituent login fixture for the new
positive paths. SYS still has **21 PARTIAL** and **140 DEFERRED** contracts;
the four inherited active failures remain unchanged. Raw evaluation evidence
is retained locally but is not committed.

## Credential and attachment handoff to DATA B, 2026-09-24

| Work-order sequence | Provisions | Result | Implementation and verification |
| --- | --- | --- | --- |
| SYS-02.5 | 10.5-10.9, 10.22-10.27 | PARTIAL | `sys_credentials.go` adds canonical password and login-identifier change routes. Current-password checks, password validation, duplicate rejection, calling-session retention, other-session revocation, and identifier-change notification are tested. Delivery failure handling and complete audit semantics remain open. |
| SYS-02.5 | 10.10-10.21 | PARTIAL | `sys_password_reset.go` serves canonical and legacy reset paths with identical 202 requests, random one-time tokens stored by digest, 15-minute expiry, earlier-token invalidation, all-session revocation, and a security notice. Mail uses configured authenticated STARTTLS with connection deadlines. A real SMTP fixture transcript and durable delivery/retry accounting are not yet verified. |
| SYS-05.1 | 17.1-17.8, 17.12-17.20 | PARTIAL | `10_sys05.go` stages multipart files with type/size/name checks and random IDs, restricts downloads to current account authority, and separates 401/403/404. Legacy writes now require the owner session and reject ID overwrite. The returned stage token is not yet persisted or consumed, so 17.9-17.11 remain open. |

`go test ./...`, `go test -race ./cmd/app`, and `go vet ./cmd/app` pass for
this handoff. `sys_credentials_test.go`, `sys_password_reset_test.go`, and
`sys_attachment_test.go` cover the named success and denial paths. No SYS
release score is claimed for these later changes; the previous 96.32/100
snapshot predates them. The DATA B sync must copy this exact committed SYS
ref-answer tree, not the earlier DATA B snapshot.
