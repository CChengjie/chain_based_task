<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-01/playwright.md -->
# C311-REF-SYS-01 Playwright Specification

## Scope and mode

This stage has no source-defined City311 admin UI or route contract. Do not fabricate browser selectors or treat the staged adapter's self-invented endpoints as product evidence. Use Playwright `APIRequestContext` only against the actual candidate's public operations for the API authorization clauses. True UI Playwright flows for employee routes are deferred to the assembled City311 reference and listed in final-suite membership. A UI `N/A` at this node is not a waiver of the final UI requirement.

## Required fixtures

Use source seed roles when the full City311 seed is installed: an unauthenticated visitor; a Constituent; employees in two distinct departments and, where applicable, districts; a Department Manager; a Platform Administrator; plus one in-scope and one out-of-scope request. Exact credentials and request IDs come only from the published fixture manifest, not this document. Freeze `BENCHMARK_NOW`; do not use resident data. If the SYS stage has no source-defined role seed, label any synthetic actor `AUTHOR-DERIVED` and do not award source coverage for that synthetic test.

## APIRequestContext scenarios

### SYS01-PW-API-01: protected operation requires authentication

Source: `4.3.2`, `6.5.1`; behavior `BE-SYS01-01`.

1. Request a source-defined protected read with no credentials.
2. Assert HTTP 401 and machine-readable error code `UNAUTHENTICATED` where the endpoint follows the common API error contract.
3. Repeat for a protected mutation using a harmless invalid/no-op payload; assert denial occurs without a state change. Do not assert a particular body schema beyond the cited error code unless defined elsewhere in the source contract.

### SYS01-PW-API-02: authenticated but ungranted actor is denied

Source: `4.1.1`, Table `4.1.1-A`, `4.3.1`, `6.5.1`; behavior `BE-SYS01-02`.

1. Authenticate as an actor with no grant for the target operation.
2. Attempt the operation through the public API.
3. Assert HTTP 403 and `FORBIDDEN`; read/list the target afterward and assert the attempted mutation did not take effect.
4. Grant exactly the capability whose meaning is established by the candidate role contract, retry, and assert only that intended action becomes available. This grant subtest is not source-scored if the capability vocabulary is implementation-defined.

### SYS01-PW-API-03: client-side visibility cannot authorize the server

Source: `4.3.3`, `6.5.1`; behavior `BE-SYS01-04`.

1. Obtain an ordinary authenticated session.
2. Call the protected operation directly, regardless of whether its UI link is hidden.
3. Assert denial and no mutation. This verifies an observable public boundary; do not inspect source code or infer authorization from a hidden button.

### SYS01-PW-API-04: record-scope boundary (deferred until real City311 records)

Source: `4.1.1`, Table `4.1.1-A`, `4.2.2`, `4.2.3`; behavior `BE-SYS01-03`.

1. As an employee scoped to Department A/district X, list/search requests and directly address a request owned by Department B/district Y.
2. Assert the out-of-scope record is absent from list/search and direct addressing yields the source-defined permission denial.
3. Attempt an update/comment and assert no effect; an actor with explicit applicable scope may perform only the allowed action.

This scenario is executable only when real seeded requests, department/district assignments, and the public request API exist. A generic adapter object does not substitute.

## True UI Playwright

**N/A for this staged node.** At final assembly, `FS-AUTH-UI-DENIAL` must exercise an actual City311 employee route: sign in as the limited employee, navigate to/list-search an out-of-scope request, directly open its URL, and confirm a readable denial without exposing protected fields. Selector, route, and denial copy are `SOURCE GAP` until verified from the pinned product UI; do not invent labels in advance.

## Final suite IDs

`FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, `FS-BASELINE-AUTH-CONTINUITY`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-02/playwright.md -->
# C311-REF-SYS-02 Playwright Specification

## Scope and modes

Federation, login, password recovery, and account linking are browser journeys and require true Playwright UI against the pinned City311 product. `APIRequestContext` is supplementary for public auth error outcomes and session invalidation; it cannot stand in for OIDC/SAML redirects, consent/link confirmation, cookie handling, or accessible recovery UI. Never call staged-adapter self-invented auth endpoints as product evidence.

## Fixtures and controls

Use isolated seeded staff and constituent identities, one existing local account with a verified email matching the IdP identity, separate IdP identities with valid and invalid/missing required claims, and a deterministic identity-provider fixture capable of success, denial, timeout/error, and logout. Use the supplied mail fixture for password notices/reset links. Freeze fixture time for 15-minute token checks. No real email, resident identity, external IdP, or public network.

## True UI Playwright scenarios

### SYS02-PW-UI-01: local staff login/logout

Source `3.3.2`, behavior `BE-SYS02-01`. Open actual staff sign-in, enter seeded staff credentials, verify authenticated landing/application identity, sign out, then open a protected route and verify it is no longer available. Exact labels/selectors are discovered from the pinned UI; do not assert unprovided copy.

### SYS02-PW-UI-02: staff federated sign-in

Source `7.5.1`, behavior `BE-SYS02-02`. From staff login choose configured OIDC; complete fixture redirect/authentication; verify correct staff identity and permitted landing. Repeat through SAML fixture. Verify no secrets are rendered in configuration/readback UI (also `BE-SYS02-09`).

### SYS02-PW-UI-03: constituent OIDC and first-login claims

Source `7.5.2`, `7.5.3(a)`, behaviors `BE-SYS02-03/04`. Login as new external constituent through OIDC with required valid claims; verify account is available after successful authentication. Repeat with missing/invalid required claim; verify no account is created and user receives a recoverable login error. Account count/state is read through supported public product operation, not SQL as primary oracle.

### SYS02-PW-UI-04: explicit account-link confirmation

Source `7.5.3(b)`, behavior `BE-SYS02-05`. Federate with verified email matching existing local account. Assert no relationship change before explicit confirmation. Decline/cancel and verify accounts remain separate; repeat and explicitly confirm, then verify the federated identity is linked to the intended account without duplicate account creation.

### SYS02-PW-UI-05: provider failure and federated logout

Source `7.5.4(a)-(b)`, behaviors `BE-SYS02-06/07`. Configure fixture provider failure; assert return to login with recoverable explanation and no authenticated local session. On successful login, invoke federated logout; revisit protected route and assert local session is terminated.

### SYS02-PW-UI-06: password lifecycle

Source `10.5.1`-`10.5.6`, behaviors `BE-SYS02-10..16`. Exercise current-password requirement, forgot-password equal public response for known/unknown emails, one-time 15-minute token, exact invalid/expired error classes, strength boundaries, session revocation, identifier change current/other sessions, conflict rollback, audit and mail-fixture notice. Use fixture clock control; no wall-clock sleeps.

## APIRequestContext and browser-context assertions

- `SYS02-PW-API-01`: after logout/password reset/identifier change, call an existing protected public operation with prior session and assert access is revoked as required. `10.5.1`, `10.5.5`, `10.5.6(b)`.
- `SYS02-PW-API-02`: request reset for known and unknown emails and compare source-defined public response; inspect only captured fixture messages for eligible account.
- `SYS02-PW-COOKIE-01`: inspect browser cookie metadata after auth; require HttpOnly, SameSite=Lax or stricter, and Secure in production (`6.5.2`). Do not expose cookie value in artifacts.
- `SYS02-PW-SECRET-01`: inspect UI/API configuration readback and browser-visible payloads for secret absence (`6.5.4`, `11.4.5(b)` where workflow OAuth secret is in scope); do not inspect server environment/files.

## Final suite IDs

`FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, `FS-BASELINE-AUTH-CONTINUITY`.

Execution note (2026-09-16): the staged evaluator calls custom `/api/v1/auth/login`, `/api/v1/auth/session`, and `/api/v1/auth/federation/config` routes. These do not establish the source provider's canonical session, password-reset, federation redirect, or UI contracts; the adapter `100/100` is not final behavior evidence.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-03/playwright.md -->
# C311-REF-SYS-03 Playwright Specification

## Scope and modes

Brand management, public content, language selection, and language-preserving journeys require true Playwright against the actual City311 public/admin applications. Use `APIRequestContext` only for source-defined concurrency/error contracts and direct authorization negatives. Generic Corteza settings endpoints or staged adapter APIs are not evidence that the customer-facing behavior exists.

## Fixture

Use public seed and synthetic platform-admin, department-manager, and constituent actors; an isolated tenant/runtime; an English/Spanish/Vietnamese catalog fixture with at least one deliberately missing translation; one published brand/content version and an older version to roll back to; and frozen version tokens for concurrent update tests. No real logo/customer brand unless present in the authorized public fixture.

## True UI Playwright scenarios

### SYS03-PW-UI-01: privileged branding edit, preview, publish and rollback

Sources `4.1.1`, Table `4.1.1-A`, `7.1.1`-`7.1.4`; behaviors `BE-SYS03-01..04`. As platform admin, open actual branding configuration; set supported organization name/logo/icon/wallpaper/header/footer/colors/font; preview and verify preview-only change is not public; explicitly publish and verify public portal reflects it; inspect version history and rollback to prior published version. Assert font options include System Sans, Inter, Source Sans 3. Repeat as unauthorized department manager; save/publish must be denied and public result unchanged.

### SYS03-PW-UI-02: public content version lifecycle

Sources `7.1.5`-`7.1.6`; behavior `BE-SYS03-05/06`. Admin creates/edits a draft for a source-defined content object (home, service catalog, help, footer, terms), previews, publishes, sees version history, and rolls back. Public portal displays selected published content only; draft/preview must not leak to ordinary visitor.

### SYS03-PW-UI-03: locale choice before/after login

Sources `6.7.1`-`6.7.3`; behaviors `BE-SYS03-07..09`. Verify English default; select Spanish before login, navigate/login, verify selection persists; repeat Vietnamese after login; reload and verify account/session retention as applicable. On a fixture key lacking translation, assert the corresponding English string appears. Do not assert untranslated implementation-specific Corteza labels.

### SYS03-PW-UI-04: changing language preserves work

Sources `8.4.1`, `6.7.2`; behavior `BE-SYS03-10`. On a supported form with valid unsaved field values and a server-saved record/draft, change language. Verify same page, valid values, and server-saved state remain while display language changes. Source says valid form values; do not require invalid/unsaved non-form state preservation beyond clause.

## APIRequestContext scenarios

- `SYS03-PW-API-01`: department manager direct-call attempt to publish a brand/content object denied; public view remains unchanged (`4.3.3`, `6.5.1`).
- `SYS03-PW-API-02`: submit two updates using same prior brand/content version; first succeeds, stale second returns HTTP 409 / `VERSION_CONFLICT`, and current published/draft value remains (`10.7.1`-`10.7.2`).
- `SYS03-PW-API-03`: fetch public page/catalog after publish and rollback and compare externally visible content/version selection. Do not inspect private settings tables.

## Final suite IDs

`FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, `FS-BASELINE-CONTINUITY`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-04/playwright.md -->
# C311-REF-SYS-04 Playwright Specification

## Scope and modes

Reminder, queue, audit, and mail journeys have real employee-facing browser surfaces in the assembled City311 app; use true Playwright there. Use `APIRequestContext` for public audit immutability, ICS/data contracts, delivery retry controls, and direct authorization attempts. Harness controls deterministic time, SMTP/calendar fixtures, and app restart. The staged adapter's self-invented actionlog/reminder/SMTP endpoints are not product evidence.

## Fixtures

Seed a department manager for Dept A, one for Dept B, a platform admin, a supervisor, ordinary employee, one request per department, one due reminder, and append-only event baseline. Configure deterministic clock and provided ICS/mail fixtures. Mail fixture can return success, transient 421/451, permanent 550/553, and uncertain response. Never use actual mail service or private SQL as primary oracle.

## True UI Playwright scenarios

### SYS04-PW-UI-01: reminder lifecycle and audit

Sources `7.8.4`, `9.3.6`-`9.3.7`; behaviors `BE-SYS04-07..09`. Authorized employee creates reminder with one recipient/channel, pauses/snoozes, completes, and separately cancels a second reminder. Verify visible status, due time/timezone/recipient/channel, and audit/follow-up evidence for each action. Unauthorized actor cannot perform these actions.

### SYS04-PW-UI-02: role-scoped audit search/export

Sources `7.10.1`, `9.7.1`-`9.7.3`, Table `4.1.1-A`; behaviors `BE-SYS04-10..13`. Generate known audit events in Dept A/B; department manager filters/exports own scope only, platform admin sees both, and neither can edit an entry. Supervisor can inspect authorized entries. UI conveys denied access without disclosing out-of-scope event payload.

### SYS04-PW-UI-03: email template preview and send

Sources `7.10.3`, `11.5.2`-`11.5.6`; behavior `BE-SYS04-17`. Authorized staff selects/creates permitted rich HTML template, previews, sends via mail fixture; verify captured recipient/body/delivery and visible terminal outcome when fixture exhausts retries. Unauthorized actor cannot send.

### SYS04-PW-UI-04: staff reminder calendar import/export

Sources `7.4.1`-`7.4.4`; behaviors `BE-SYS04-03..06`. Import fixture ICS, inspect result summary; export reminders as ICS and inspect downloaded bytes. Exercise repeated UID update, UTC Z/local America/New_York, existing UID cancellation and unknown UID summary.

### SYS04-PW-UI-05: department queue boundaries

Source Table `4.1.1-A`, `4.2.2`-`4.2.3`, and UI duties `12.2.1`-`12.2.3`; behavior `BE-SYS04-02`. A manager sees/filters its department queue; another department's request is absent and direct URL is denied. Generic queue management APIs without the City311 queue UI do not pass this scenario.

## APIRequestContext / runtime scenarios

- `SYS04-PW-API-01`: fetch audit entry, attempt app/API edit, refetch and compare unchanged (`9.7.3(a),(d)`).
- `SYS04-PW-API-02`: trigger supported audited operations and verify required public audit fields, actor, UTC time, source channel, before/after (`9.7.1`-`9.7.2`). Verify audit/event role scope and export boundaries.
- `SYS04-PW-API-03`: force mail fixture response sequence; assert immediate, +1 sec, +5 sec attempts, max 3; permanent 4xx stops, exhausted failure visible; uncertain-response retry gives one message/delivery key (`10.6`, `11.5`). Use fixture's captured API.
- `SYS04-PW-API-04`: create/import ICS via actual public operation where available and assert imported result; exact field values per `7.4.2`-`7.4.4`.
- `SYS04-PW-API-05`: compare audit state before/after app restart; retention metadata oracle per `9.7.4`.

## Final suite IDs

Use `source-clauses.md` final-suite list; retain UI, API, fixture, and runtime evidence as distinct modalities.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-05/playwright.md -->
# C311-REF-SYS-05 Playwright Specification

## Scope and modes

Attachment upload/download, email template authoring, and report workflows use true Playwright UI against the actual City311 product. `APIRequestContext` supplements attachment API contracts, report export bytes, exact status/error outcomes where specified, and direct authorization tests. Runtime harness supplies synthetic object storage and mail fixtures. Generic expression/sensitivity adapters are not customer evidence; these node-plan items are explicitly N/A for source-backed Playwright unless separately approved as author-derived checks.

## Fixtures

Use public seed with synthetic authorized/out-of-scope requests, one existing baseline attachment, a report dataset covering all Table 9.8.1-A rows and both opt-out/verified-email states, active custom fields, synthetic PNG/PDF/TXT/DOCX bytes and disallowed type/oversize inputs. Use Dept A/Dept B actors, report creator and narrower-scope recipient. Isolate object store and mail fixture; never use real PII or resident file data.

## True UI Playwright scenarios

### SYS05-PW-UI-01: attachment submission validation and persistence

Sources `7.7.1`, `9.4.1`-`9.4.3`; behaviors `BE-SYS05-01..04`. Submit a request with allowed attachment(s); test count/size/type/name boundaries. For invalid attachment, verify visible field error and request count unchanged; a valid request is created only after validation passes. Refresh/restart and verify attachment still belongs to same request (`3.4.2`, `13.3.1`).

### SYS05-PW-UI-02: attachment download authorization

Sources `9.4.4(a)`, `4.2.2`-`4.2.3`; behavior `BE-SYS05-05`. In-scope actor downloads attachment; out-of-scope actor attempts through visible list and direct download URL, receives denial/no bytes. Remove/change access after list load and retry download to ensure current authorization applies.

### SYS05-PW-UI-03: report catalog, builder, saved scope and CSV

Sources `7.12.1`, Table `9.8.1-A`, `9.8.2`-`9.8.6`, `9.6.4`; behaviors `BE-SYS05-08..15`. Open each required report; verify required row fields using table transcription; filter/date range, multi-column sort, one group, save/reopen; check creator/scope sharing; export CSV and validate bytes; verify contact email export includes only verified, non-opt-out addresses. Test custom fields in form/search/detail/report/CSV and changed/deactivated value history.

### SYS05-PW-UI-04: template preview, sanitization and send

Sources `7.10.3`, `6.5.3`, `11.5.7`; behaviors `BE-SYS05-06/07`. Authorized staff composes/selects synthetic rich HTML, previews and sends via fixture. Include allowed and disallowed tags/attributes; verify rendered/stored/public content has only allowed set and permitted attributes. Observe captured fixture message and delivery/terminal state; verify unauthorized actor cannot send.

## APIRequestContext scenarios

- `SYS05-PW-API-01`: use actual product submission contract for 5/6 attachments, size 10 MiB boundary, allowed/disallowed media, filename path stripping/length; invalid submission leaves request count unchanged (`9.4.1`-`9.4.3`).
- `SYS05-PW-API-02`: authenticated actor with request scope downloads; other department actor and unauthenticated actor cannot retrieve bytes (`9.4.4`, `4.3.1`-`4.3.2`). Retest direct URL after permission change.
- `SYS05-PW-API-03`: create actual report through product UI/API and compare downloaded CSV header, RFC 4180 quoting, CRLF, UTF-8, ISO 8601 values (`9.8.5`).
- `SYS05-PW-API-04`: compare permitted CivicWorks payload projection and assert it contains only companion-contract-required fields; attachment bytes included only when contract explicitly requires (`9.4.4(b)`, `11.1.3`).
- `SYS05-PW-API-05`: report list/export under two department scopes; verify no cross-scope rows; saved report share cannot broaden creator's scope (`9.8.3`).

## Explicit N/A: expression and sensitivity primitives

There is no customer-defined generic sensitivity-level enum or expression-evaluation endpoint. Do not invent Playwright UI/API checks. Source-backed privacy/authorization projections remain covered via attachment/report/CivicWorks cases above. Any arbitrary-code-sandbox claim is not scored under this specification absent a direct source clause.

## Final suite IDs

`FS-ATTACHMENT-CONTRACT`, `FS-ATTACHMENT-AUTHORIZATION`, `FS-ATTACHMENT-PERSISTENCE`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-HTML-SANITIZATION`, `FS-REPORT-CATALOG`, `FS-REPORT-FILTER-EXPORT`, `FS-REPORT-SCOPE`, `FS-CONTACT-EMAIL-EXPORT`, `FS-REPORT-CSV-CONTRACT`, `FS-REPORT-BUILDER`, `FS-CUSTOM-FIELD-CONSISTENCY`, `FS-INTEGRATION-DATA-MINIMIZATION`, `FS-BASELINE-ATTACHMENT-CONTINUITY`.

