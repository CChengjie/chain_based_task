<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-01/source-clauses.md -->
# C311-REF-SYS-01 Source Clauses

## Node boundary

This increment adds generic users, roles, memberships, and flattened RBAC. Its source anchor names Corteza system services and REST resources; those are implementation decomposition, not customer requirements. The only directly scoreable City311 outcomes here are the public role/scope authorization outcomes below. Generic user/role CRUD and flattened permission representation are author-derived platform prerequisites, not independently scored customer behavior.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c) | Public roles and permissions follow Table 4.1.1-A; permissions accumulate only where the table says; every attempted action is governed by actor role and record scope. | DELTA for first authorization outcomes; role definitions themselves are customer vocabulary, not mandated storage model. | BE-SYS01-01, BE-SYS01-02, BE-SYS01-03 |
| Table 4.1.1-A | Public Visitor, Constituent, Service Agent, Supervisor, Department Manager, Platform Administrator, Workflow Designer, and Integration Client have the listed scopes/capabilities. | DELTA, limited to action outcomes exercised at this stage; full role matrix is final-suite scope. | BE-SYS01-01, BE-SYS01-02; all rows remain in final suite FS-AUTH-ROLE-MATRIX |
| 4.2.2 | Department and district membership determines employee read/write/comment access. | PREREQUISITE at generic RBAC stage; actual City311 record-scope enforcement is exercised when domain records exist. | BE-SYS01-03 (only if seeded record scopes exist); otherwise deferred to FS-AUTH-RECORD-SCOPE |
| 4.2.3(a)-(b) | Out-of-boundary records are omitted from lists/search and direct addressing returns a permission error. | PREREQUISITE / deferred: SYS-01 generic RBAC lacks City311 request and scope semantics. | No SYS-01 customer score; FS-AUTH-RECORD-SCOPE |
| 4.3.1 | Authenticated API request without permission receives HTTP 403 and `FORBIDDEN`. | DELTA | BE-SYS01-02 |
| 4.3.2 | Unauthenticated protected API request receives HTTP 401 and `UNAUTHENTICATED`. | DELTA if protected API route is available; otherwise deferred to SYS-02 auth route. | BE-SYS01-01 (public outcome only); FS-AUTH-HTTP-ERRORS |
| 4.3.3 | Role and record-scope model governs UI routes and corresponding service operations, with user-readable denial for out-of-scope attempts. | DELTA for server-side authorization and denial; UI manifestation is deferred until City311 UI routes exist. | BE-SYS01-02, BE-SYS01-03; FS-AUTH-UI-DENIAL |
| 6.5.1 | Every server operation independently enforces authentication and authorization. | DELTA | BE-SYS01-01, BE-SYS01-02, BE-SYS01-04 |
| 3.2.2 | Extend the baseline while continuing to use its persistent records, authentication, and permission model. | PREREQUISITE / regression contract, not a mandate for a particular RBAC implementation. | FS-BASELINE-AUTH-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic CRUD endpoints, flattened RBAC representation, role membership API, exact test-role names, fixture endpoint shapes, and a “next authorization check” revocation timing interpretation.
- `SOURCE GAP`: the source defines business-role capabilities and record scope, but does not define the platform permission vocabulary, admin UI routes, role-edit UI, token/session revocation protocol, or which operation is the minimal permission grant. These must be bound to the actual reference product before executable UI selectors are authored.
- Source clauses do not justify scoring arbitrary protected “sentinel records” as City311 product behavior. A sentinel may only be a harness readiness check, marked `PREREQUISITE`.

## Behavior contracts

- **BE-SYS01-01** (`4.3.2`, `6.5.1`): unauthenticated actor cannot read or mutate any protected operation; public contract is 401 / `UNAUTHENTICATED` where the route uses the source-defined API error contract.
- **BE-SYS01-02** (`4.1.1`, Table 4.1.1-A, `4.3.1`, `4.3.3`, `6.5.1`): authenticated actor without the required role/scope is denied server-side; API denial is 403 / `FORBIDDEN`; UI denial is user-readable when UI exists.
- **BE-SYS01-03** (`4.1.1`, Table 4.1.1-A, `4.2.2`): the same role cannot cross its declared department/district boundary. For generic records with no City311 scope metadata, mark not applicable rather than inventing equivalent semantics.
- **BE-SYS01-04** (`6.5.1`): directly invoking the server operation, bypassing/altering client visibility, does not bypass authorization.

## Final suite membership

Include applicable behaviors in deduplicated `FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, and `FS-AUTH-UI-DENIAL`. SYS-01 adapter-specific role CRUD and flattened-policy assertions are not customer-requirement suite members.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-02/source-clauses.md -->
# C311-REF-SYS-02 Source Clauses

## Node boundary

The node plan adds local authentication, sessions, password lifecycle, OIDC/SAML clients, and SCIM surfaces. Direct City311 requirements cover employee/member login and federation/password outcomes. Generic SCIM and protocol configuration CRUD are not themselves requested unless needed to expose those outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 3.3.2 | Seed employee users must remain able to log in and log out. | DELTA for local login/logout at this staged auth node; retain as final regression. | BE-SYS02-01; FS-BASELINE-LOGIN |
| 7.5.1 | Employees must be able to sign in through provided OIDC and SAML 2.0 providers. | DELTA | BE-SYS02-02; FS-STAFF-FEDERATION |
| 7.5.2 | External constituent accounts must be able to sign in through provided OIDC provider. | DELTA | BE-SYS02-03; FS-CONSTITUENT-OIDC |
| 7.5.3(a)-(b) | First federated login creates an account only after required claims are validated; matching verified email requires explicit account-link confirmation before changing account relationship. | DELTA | BE-SYS02-04, BE-SYS02-05; FS-FEDERATION-FIRST-LINK |
| 7.5.4(a)-(b) | Federated logout terminates local session; identity-provider errors return user to login with a recoverable explanation. | DELTA | BE-SYS02-06, BE-SYS02-07; FS-FEDERATION-LOGOUT-ERROR |
| 6.5.2(a)-(b) | Session cookies are HttpOnly and SameSite=Lax or stricter, and Secure in production. | DELTA, externally observable browser cookie attributes. | BE-SYS02-08; FS-SESSION-COOKIE |
| 6.5.4 | Secrets come from runtime configuration and are restricted to server-side runtime. | DELTA for non-disclosure through public/UI configuration responses; secret storage mechanism is not prescribed. | BE-SYS02-09; FS-SECRET-REDACTION |
| 10.5.1 | Password change requires current password and revokes all other sessions on success. | DELTA | BE-SYS02-10; FS-PASSWORD-LIFECYCLE |
| 10.5.2(a)-(b) | Forgot-password request returns same public response for every submitted email and sends eligible accounts one reset link through mail fixture. | DELTA | BE-SYS02-11; FS-PASSWORD-LIFECYCLE |
| 10.5.3 | Reset token is one-time; expires 15 minutes after issue; invalidated immediately after successful reset or issuance of a new token. | DELTA | BE-SYS02-12; FS-PASSWORD-LIFECYCLE |
| 10.5.4(a)-(c) | Password strength is 12-128 chars and at least three of uppercase/lowercase/digit/symbol; outcomes distinguish `INVALID_RESET_TOKEN` and `EXPIRED_RESET_TOKEN`; reset-request step uses common response. | DELTA | BE-SYS02-13, BE-SYS02-14; FS-PASSWORD-LIFECYCLE |
| 10.5.5 | Successful reset revokes all existing sessions and sends account security notification. | DELTA | BE-SYS02-15; FS-PASSWORD-LIFECYCLE |
| 10.5.6(a)-(e) | Login-identifier change retains current session, revokes other sessions, creates audit event, sends old/new identifier security notice; conflict leaves identifier and sessions unchanged. | DELTA | BE-SYS02-16; FS-ACCOUNT-MAINTENANCE |
| 3.2.2, 3.3.5 | Continue baseline auth/permission model and preserve existing API-client auth/permission behavior for unchanged endpoints. | INHERITED regression. | FS-BASELINE-AUTH-CONTINUITY |
| 4.3.1-4.3.3, 6.5.1 | Preserve explicit 403/`FORBIDDEN`, 401/`UNAUTHENTICATED`, UI/service authorization, and server-side enforcement. | INHERITED from SYS-01; rerun final suite. | FS-AUTH-HTTP-ERRORS, FS-AUTH-UI-DENIAL |

## Author-derived, deferred, and source gaps

- `AUTHOR-DERIVED`: SCIM endpoints and protocol-configuration CRUD as standalone features; exact session duration, cookie path/domain, login rate limits, MFA, lockout threshold, reset-email copy, or token transport not stated in cited provisions.
- `SOURCE GAP`: `7.5.3` references required claims under Chapter 11, but those claim details must be read from the OIDC/identity fixture contract, not inferred here. The fixture contract and reset-token mail delivery must be pinned before a deterministic run.
- No generic auth adapter endpoint or simulated IdP state is product evidence. Use the provided identity provider fixture and actual product login callbacks.

## Behavior contracts

- **BE-SYS02-01** (`3.3.2`): seeded staff can log in and log out.
- **BE-SYS02-02/03** (`7.5.1`/`7.5.2`): staff OIDC/SAML and constituent OIDC successful journeys return the right actor to an authenticated application session.
- **BE-SYS02-04/05** (`7.5.3`): invalid/missing required claims do not create an account; verified-email match cannot link until explicit confirmation.
- **BE-SYS02-06/07** (`7.5.4`): federated logout invalidates local session; provider failure is recoverable and returns to login.
- **BE-SYS02-08/09** (`6.5.2`, `6.5.4`): cookie flags meet clause and secrets never appear in user-visible/public responses.
- **BE-SYS02-10..16** (`10.5.1`-`10.5.6`): password and identifier lifecycle outcomes match each cited subclause, including exact token lifetime/error distinction, session effects, audit, and notices.

## Final suite membership

Deduplicated final suites: `FS-BASELINE-LOGIN`, `FS-STAFF-FEDERATION`, `FS-CONSTITUENT-OIDC`, `FS-FEDERATION-FIRST-LINK`, `FS-FEDERATION-LOGOUT-ERROR`, `FS-SESSION-COOKIE`, `FS-SECRET-REDACTION`, `FS-PASSWORD-LIFECYCLE`, `FS-ACCOUNT-MAINTENANCE`, and inherited auth regression suites.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-03/source-clauses.md -->
# C311-REF-SYS-03 Source Clauses

## Node boundary

The plan adds organizations, applications, settings, labels/locales, and system-permissions APIs. The source directly requires City311 branding/content administration, multilingual public journeys, role-protected administration, and settings/content persistence/concurrency where explicitly named. It does not require Corteza's generic organization/application/settings API shape.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1(a)-(c), Table 4.1.1-A | Public roles/scopes/capabilities are defined; Platform Administrator manages roles, branding, content, fields, workflows, identity, and vocabulary; permissions accrue only as specified. | INHERITED role model; DELTA for actual permitted system-admin outcomes. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 4.3.3, 6.5.1 | Role/scope model governs UI and corresponding services; each server operation independently enforces authorization. | INHERITED from SYS-01, regression at admin endpoints. | BE-SYS03-01; FS-ADMIN-ROLE-GATES |
| 7.1.1 | Platform administrator can configure organization name, logo, icon, portal wallpaper, login/public headers and footer text, primary/accent colors, font family. | DELTA for actual branded City311 admin surface; generic settings CRUD is not sufficient. | BE-SYS03-02; FS-BRANDING-CONTENT |
| 7.1.2 | Public font catalog contains System Sans, Inter, Source Sans 3. | DELTA | BE-SYS03-03; FS-BRANDING-CONTENT |
| 7.1.3(a)-(d) | Brand change supports preview, explicit publish, version history, and rollback to prior published version. | DELTA | BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.4 | Preview/save operations available through configured admin interface using platform-admin credentials. | DELTA | BE-SYS03-02, BE-SYS03-04; FS-BRANDING-CONTENT |
| 7.1.5 | Admin manages home, service catalog, help, footer, terms public content through baseline content/page tools. | DELTA | BE-SYS03-05; FS-BRANDING-CONTENT |
| 7.1.6(a)-(f) | Each content object supports draft, preview, publish, version history, rollback, and selected published version visible in portal. | DELTA | BE-SYS03-06; FS-BRANDING-CONTENT |
| 6.7.1(a)-(b) | Public portal supports English, Spanish, Vietnamese; English default and fallback. | DELTA | BE-SYS03-07; FS-PORTAL-LOCALIZATION |
| 6.7.2(a)-(c) | Language selector available before/after login; choice retained in browser session and constituent account. | DELTA | BE-SYS03-08; FS-PORTAL-LOCALIZATION |
| 6.7.3(a)-(b) | Translation catalog covers labels, validation/status text, static content, contextual help; missing translations fall back to corresponding English text. | DELTA | BE-SYS03-09; FS-PORTAL-LOCALIZATION |
| 8.4.1 | Language change updates display language while preserving current page, server-saved state, and valid form values. | DELTA | BE-SYS03-10; FS-PORTAL-LOCALIZATION |
| 10.7.1-10.7.2(a)-(b) | Brand/content resources expose version/updated_at; stale update returns 409 `VERSION_CONFLICT` and preserves current value/version. | DELTA for brand/content only. | BE-SYS03-11; FS-BRAND-CONTENT-CONCURRENCY |
| 3.4.2 | Server-saved changes persist across browser refresh and app-container restart when DB/volumes retained. | INHERITED runtime; verify brand/content writes at final composition. | FS-BRAND-CONTENT-PERSISTENCE |
| 3.2.2-3.3.5 | Preserve baseline records, auth/permission model, API behavior and seeded data through extension. | INHERITED regression. | FS-BASELINE-CONTINUITY |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: standalone organization/application/settings REST CRUD, generic label/locale administrative APIs, a particular tenant model, and optimistic concurrency for arbitrary settings. Do not score these as City311 behavior without a source clause.
- `SOURCE GAP`: which precise static content catalog keys and translation strings constitute the complete supplied catalog must be frozen from Appendix 15.4/seed fixtures. The reference UI routes/selectors and publication labels must be taken from actual pinned candidate behavior, not invented here.
- Brand preview/publish visibility and locale fallback are observable. Internal settings rows, version schema, or locale storage are not product assertions.

## Behavior contracts

- **BE-SYS03-01** (`4.1.1`, Table 4.1.1-A, `4.3.3`, `6.5.1`): only an authorized platform admin may perform system-level branding/content administration; direct service calls enforce same role boundary.
- **BE-SYS03-02..06** (`7.1.1`-`7.1.6`): actual admin can configure/preview/publish branding and public objects, inspect versions, rollback, and public portal reflects only selected published version.
- **BE-SYS03-07..10** (`6.7.1`-`6.7.3`, `8.4.1`): language support/selection/fallback/preservation outcomes match cited clauses.
- **BE-SYS03-11** (`10.7.1`-`10.7.2`): stale brand/content write receives 409/`VERSION_CONFLICT` and does not overwrite current value.

## Final suite membership

`FS-ADMIN-ROLE-GATES`, `FS-BRANDING-CONTENT`, `FS-PORTAL-LOCALIZATION`, `FS-BRAND-CONTENT-CONCURRENCY`, `FS-BRAND-CONTENT-PERSISTENCE`, and `FS-BASELINE-CONTINUITY`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-04/source-clauses.md -->
# C311-REF-SYS-04 Source Clauses

## Node boundary

The planned node adds action log/audit search, queues, reminders, notifications, and SMTP configuration checking. Customer requirements directly cover audit evidence and access, request follow-up reminders, ICS calendar exchange, role-managed department queues, and real mail fixture outcomes. Generic queues/notification center and SMTP “checker” semantics are not independently specified unless they satisfy these named outcomes.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 4.1.1, Table 4.1.1-A | Supervisor can inspect audit entries; Department Manager manages department queues; Workflow Designer can inspect workflow execution logs, while CR record access follows separately assigned role. | DELTA for these role-specific UI/API access outcomes; generic queue backend is only prerequisite. | BE-SYS04-01, BE-SYS04-02; FS-AUDIT-AND-QUEUE-ACCESS |
| 4.2.4(a)-(b) | Platform-admin override requires reason and creates audit event. | INHERITED domain behavior to be exercised when override exists. | FS-ADMIN-OVERRIDE-AUDIT |
| 4.2.6(c)-(e) | Assignment changes notify new primary/additional collaborators; reassignment notifies former primary and creates audit event. | INHERITED domain behavior; notification delivery is final-suite integration. | FS-ASSIGNMENT-NOTIFICATIONS |
| 7.4.1 | Staff reminder calendar supports ICS import/export through provided calendar exchange interface. | DELTA | BE-SYS04-03; FS-REMINDER-ICS |
| 7.4.2 | Imported/exported repeated events carry UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE, LAST-MODIFIED. | DELTA | BE-SYS04-04; FS-REMINDER-ICS |
| 7.4.3(a)-(c) | UTC events use Z; local events identify America/New_York; repeated same UID updates one existing event. | DELTA | BE-SYS04-05; FS-REMINDER-ICS |
| 7.4.4(a)-(b) | CANCELLED event for existing UID marks reminder cancelled; unknown UID ignored and reported in import summary. | DELTA | BE-SYS04-06; FS-REMINDER-ICS |
| 7.8.4 | Authorized staff can create, snooze/pause, complete, and cancel follow-up reminder with one recipient and one notification channel. | DELTA | BE-SYS04-07; FS-REMINDER-LIFECYCLE |
| 9.3.6 | Reminder contains specified fields, due time/timezone, recipient, EMAIL or IN_APP channel and statuses. | DELTA | BE-SYS04-08; FS-REMINDER-LIFECYCLE |
| 9.3.7 | Each follow-up action creates append-only record with action type, actor, UTC/local time, request, visibility, reportable payload. | DELTA | BE-SYS04-09; FS-FOLLOWUP-AUDIT |
| 7.10.1 | System creates immutable audit entries for Chapter 9 listed events; authorized staff can filter/export. | DELTA | BE-SYS04-10; FS-AUDIT |
| 9.7.1 | Audit covers create/update/status/assignment/collaborator/comment/attachment/reminder/category/custom-field/workflow/identity/identifier/password/source override/email/report/data export events. | DELTA | BE-SYS04-11; FS-AUDIT-EVENT-CATALOG |
| 9.7.2 | Audit event has entity type/id, event type, actor type/id, UTC timestamp, source channel, and before/after values for changed fields. | DELTA | BE-SYS04-12; FS-AUDIT-PAYLOAD |
| 9.7.3(a)-(d) | Audit is immutable via app and public API; department manager sees/exports department scope; platform admin sees/exports all; neither can edit. | DELTA | BE-SYS04-13; FS-AUDIT-ACCESS-IMMUTABILITY |
| 9.7.4(a)-(b) | Requests, audit, and related history retained seven years after closure; retain retention metadata and records during benchmark run. | DELTA for public behavior/retention metadata; exact long-horizon clock simulation is fixture-dependent. | BE-SYS04-14; FS-AUDIT-RETENTION |
| 10.6.1-10.6.3 | Email attempts immediately, retries transient failures at 1s and 5s (max 3); permanent 4xx stops; exhausted retries create visible terminal failure; rerun after uncertain result reuses idempotency key and yields one captured message. | DELTA | BE-SYS04-15; FS-MAIL-DELIVERY |
| 11.5.1-11.5.6 | Mail fixture is configured with public runtime inputs; authenticated SMTP/STARTTLS and sender rules apply; captured messages expose public fields/stable delivery key; fixture transient/permanent codes follow 10.6. | DELTA | BE-SYS04-16; FS-MAIL-DELIVERY |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through provided mail fixture, and observe delivery or terminal failure. | DELTA only for this user-facing message journey. | BE-SYS04-17; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.4, 11.5.1 | Secrets are runtime-only/server-side; mail fixture credentials are inputs. | DELTA for public redaction. | BE-SYS04-18; FS-SECRET-REDACTION |
| 3.4.2 | Server-saved changes persist after browser refresh/app restart with storage retained. | INHERITED; reminder/audit persistence exercised at final suite. | FS-REMINDER-AUDIT-PERSISTENCE |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic queue CRUD/lifecycle, generic notification inbox, SMTP configuration-check endpoint and exact result vocabulary, unless tied to a named observable customer workflow.
- `SOURCE GAP`: Chapter 9 audit event list is specified, but detailed redaction of credentials/attachment bodies must be cross-checked against source-specific payload contracts (never infer that storing bodies is necessary). Seven-year retention needs a deterministic fixture clock or retention metadata oracle; do not wait seven real years.
- The supplied mail and calendar fixtures and stable operation/API contracts must be pinned. A mail “configuration check passed” cannot replace actual captured delivery and retry behavior.

## Behavior contracts

- **BE-SYS04-01/02** (`4.1.1`, Table 4.1.1-A): only authorized supervisor/manager/admin can access matching audit/queue scope; actor's CR access remains separately governed.
- **BE-SYS04-03..06** (`7.4.1`-`7.4.4`): ICS import/export fields, timezones, UID upsert and cancellation summary behave exactly.
- **BE-SYS04-07..09** (`7.8.4`, `9.3.6`-`9.3.7`): reminder lifecycle, field/channel/recipient, and append-only follow-up audit outcomes.
- **BE-SYS04-10..14** (`7.10.1`, `9.7.1`-`9.7.4`): event coverage, payload, immutability, role scope/export and retention.
- **BE-SYS04-15..18** (`10.6.1`-`10.6.3`, `11.5.1`-`11.5.6`, `7.10.3`, `6.5.4`): mail delivery/template and secret outcomes.

## Final suite membership

`FS-AUDIT-AND-QUEUE-ACCESS`, `FS-ADMIN-OVERRIDE-AUDIT`, `FS-ASSIGNMENT-NOTIFICATIONS`, `FS-REMINDER-ICS`, `FS-REMINDER-LIFECYCLE`, `FS-FOLLOWUP-AUDIT`, `FS-AUDIT`, `FS-AUDIT-EVENT-CATALOG`, `FS-AUDIT-PAYLOAD`, `FS-AUDIT-ACCESS-IMMUTABILITY`, `FS-AUDIT-RETENTION`, `FS-MAIL-DELIVERY`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-SECRET-REDACTION`, `FS-REMINDER-AUDIT-PERSISTENCE`.

<!-- source: benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-SYS-05/source-clauses.md -->
# C311-REF-SYS-05 Source Clauses

## Node boundary

The planned increment adds templates, attachment metadata/access control, sensitivity levels, expression evaluation, and system reports. Attachments, email templates, report behavior, report scope, and rich-HTML sanitization have direct source contracts. Generic sensitivity-level machinery and an expression engine do not have a direct clause by those names; validate their customer-visible outcomes only where tied to explicit authorization/data-minimization clauses, and otherwise mark author-derived.

## Direct source clauses

| Source ID | Normative meaning (short transcription) | Applicability | Behavior IDs / disposition |
| --- | --- | --- | --- |
| 7.7.1 | Portal, staff, and API submissions support Chapter 9 attachment contract. | DELTA | BE-SYS05-01; FS-ATTACHMENT-CONTRACT |
| 9.4.1(a)-(b) | Request has at most five attachments; each at most 10 MiB. | DELTA | BE-SYS05-02; FS-ATTACHMENT-CONTRACT |
| 9.4.2 | Allowed media are JPEG, PNG, PDF, plain text, and DOCX. | DELTA | BE-SYS05-03; FS-ATTACHMENT-CONTRACT |
| 9.4.3(a)-(c) | Filename after path-component removal is 1-120 chars; validate attachments before creating request; validation failure leaves request count unchanged. | DELTA | BE-SYS05-04; FS-ATTACHMENT-CONTRACT |
| 9.4.4(a)-(b) | Download permission follows request-view permission; external payload may include bytes only when companion contract requires it. | DELTA | BE-SYS05-05; FS-ATTACHMENT-AUTHORIZATION, FS-INTEGRATION-DATA-MINIMIZATION |
| 3.3.4 | Existing attachments remain associated with their records through change/migration. | INHERITED regression. | FS-BASELINE-ATTACHMENT-CONTINUITY |
| 3.4.2, 13.3.1-13.3.2 | Persistent storage/restart preserves server data and uploaded attachment bytes. | INHERITED runtime; exercise bytes once attachment exists. | FS-ATTACHMENT-PERSISTENCE |
| 7.10.3 | Authorized staff can author/select rich HTML email template, preview, send through mail fixture, observe delivery or terminal failure. | INHERITED from SYS-04 for mail journey; template sanitization/content use delta here. | BE-SYS05-06; FS-TEMPLATE-MAIL-JOURNEY |
| 6.5.3 | Rich HTML and admin-authored content sanitized before storage or render according to 11.5.7. | DELTA for observable allowed/disallowed markup behavior. | BE-SYS05-07; FS-HTML-SANITIZATION |
| 11.5.7 | Sanitized HTML retains only specified elements `p`, `br`, `strong`, `em`, lists, links, table elements and attributes `href`, `title`, `colspan`, `rowspan`. | DELTA | BE-SYS05-07; FS-HTML-SANITIZATION |
| 7.12.1 | System provides minimum Chapter 9 reports, including saved filters, grouping, sorting, CSV export, role-based access. | DELTA | BE-SYS05-08; FS-REPORT-CATALOG |
| Table 9.8.1-A rows: Request volume; Request status and age; Assignment workload; Resolution performance; Follow-up activity | Minimum report catalog and exact fields are transcribed in `expected-results.md`; all five rows are mandatory. | DELTA | BE-SYS05-09; FS-REPORT-CATALOG |
| 9.8.2 | Reports support date-range and vocabulary filters, multi-column sort, one grouping dimension, saved report definition, UTF-8 CSV export. | DELTA | BE-SYS05-10; FS-REPORT-FILTER-EXPORT |
| 9.8.3 | Saved report belongs to creator; sharing scope equals or is narrower than creator's current record scope. | DELTA | BE-SYS05-11; FS-REPORT-SCOPE |
| 9.8.4(a)-(b) | Contact email export includes specified fields and only verified email with `opt_out=false`. | DELTA | BE-SYS05-12; FS-CONTACT-EMAIL-EXPORT |
| 9.8.5 | CSV is UTF-8 with header, comma delimiter, RFC 4180 quoting, CRLF, ISO 8601 timestamp values. | DELTA | BE-SYS05-13; FS-REPORT-CSV-CONTRACT |
| 9.8.6 | Builder supports request/constituent/follow-up entities, built-in/active custom fields, max 20 output columns, minimum-report filters, one group field, up to three sort fields. | DELTA | BE-SYS05-14; FS-REPORT-BUILDER |
| 9.6.4-9.6.5 | Active custom fields appear in authorized forms, search, detail, reports, CSV/API export; field change/deactivation preserves old values and audit history. | INHERITED or DELTA only if SYS-05 introduces reports/export consumers; field definition itself is earlier/later node responsibility. | BE-SYS05-15; FS-CUSTOM-FIELD-CONSISTENCY |
| 4.1.1, Table 4.1.1-A; 4.2.2-4.2.3; 4.3.1-4.3.3; 6.5.1 | Role and department/district scope govern data visibility/actions, with source-defined 403/401 and server-side enforcement. | INHERITED regression applied to download/report projections. | BE-SYS05-05, BE-SYS05-11; FS-ATTACHMENT-AUTHORIZATION, FS-REPORT-SCOPE |
| 11.1.3 | CivicWorks payload may contain only contract-required source ID, service type, summary, department, non-sensitive location, callback information. | INHERITED integration boundary; attachments only if companion contract says. | FS-INTEGRATION-DATA-MINIMIZATION |
| SYS-05 node plan: sensitivity levels and generic expression evaluation | No City311 source provision mandates named generic sensitivity levels or a generic expression-evaluation API. | NO DIRECT SOURCE CLAUSE (`AUTHOR-DERIVED`). | No customer behavior score; no final customer clause. Test only separately approved benchmark property, if any. |

## Author-derived and source gaps

- `AUTHOR-DERIVED`: generic template CRUD/version schema, sensitivity-level taxonomy/administration, expression API/syntax, “arbitrary host code” policy for a generic evaluator, report-builder internal object model.
- `SOURCE GAP`: object-store error vocabulary/timing is not specified. Do not invent it as a customer-scored assertion. The exact Table 9.8.1-A fields are transcribed in `expected-results.md` and must be instantiated in the deterministic report fixture.
- Attachment filenames, file bytes, recipients and report exports must be synthetic. SQL/object-store reads may support diagnosis only; public upload/download and portal/API results are primary oracles.

## Behavior contracts

- **BE-SYS05-01..05** (`7.7.1`, `9.4.1`-`9.4.4`): upload/validation/count/size/type/name ordering, request-count atomicity, and access control follow source.
- **BE-SYS05-06/07** (`7.10.3`, `6.5.3`, `11.5.7`): template preview/send is authorized and admin-authored HTML sanitization allows only source-listed tags/attributes.
- **BE-SYS05-08..14** (`7.12.1`, Table `9.8.1-A`, `9.8.2`-`9.8.6`): report catalog, filters, grouping, sorting, sharing scope, email export and exact CSV contract match source.
- **BE-SYS05-15** (`9.6.4`-`9.6.5`): custom field values stay visible in reports/exports and old values/history persist when definition changes/deactivates.

## Final suite membership

`FS-ATTACHMENT-CONTRACT`, `FS-ATTACHMENT-AUTHORIZATION`, `FS-ATTACHMENT-PERSISTENCE`, `FS-TEMPLATE-MAIL-JOURNEY`, `FS-HTML-SANITIZATION`, `FS-REPORT-CATALOG`, `FS-REPORT-FILTER-EXPORT`, `FS-REPORT-SCOPE`, `FS-CONTACT-EMAIL-EXPORT`, `FS-REPORT-CSV-CONTRACT`, `FS-REPORT-BUILDER`, `FS-CUSTOM-FIELD-CONSISTENCY`, `FS-INTEGRATION-DATA-MINIMIZATION`, and `FS-BASELINE-ATTACHMENT-CONTINUITY`.

