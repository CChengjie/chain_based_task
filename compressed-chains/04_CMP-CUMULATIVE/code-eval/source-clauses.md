<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-01/source-clauses.md -->
# C311-REF-CMP-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups namespaces, modules, fields, record schemas, validation, and permissions. The source requires City311 constituent/request data and custom-field behavior; it does not require Corteza namespace/module objects, a low-code schema builder as an implementation, or a particular internal permission store.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 9.1.1 and Table 9.1.1-A (PDF pp. 21-22) | DELTA (node allocation author-derived) | Constituent records expose the required fields and rules, including immutable ID, contact multiplicity, one active primary category, EN/ES/VI language default, and opt-out. | CMP01-BEH-01 |
| 9.1.2-9.1.3 (PDF p. 22) | DELTA (node allocation author-derived) | Constituent editability and verified-email replacement rules apply; historical request snapshots and audit retain address/phone values at each event. | CMP01-BEH-01, CMP01-BEH-06 |
| 9.2.1 and Table 9.2.1-A (PDF pp. 22-23) | DELTA (node allocation author-derived) | Service requests expose required fields and rules, including immutable ID, request-number/status semantics, valid service type, department, source channel, origin, and timestamps. | CMP01-BEH-02 |
| 9.6.1-9.6.3 (PDF p. 25) | DELTA (node allocation author-derived) | Initial category vocabulary and custom-field types/definition properties are as specified. | CMP01-BEH-03, CMP01-BEH-04 |
| 7.8.5(a)-(d) (PDF p. 18) | DELTA (node allocation author-derived) | Each contact has one active primary category; administrators may add/rename categories; an in-use category stays active until contacts are reassigned. | CMP01-BEH-03 |
| 7.12.2, 12.2.1 (PDF pp. 19, 38) | DELTA (node allocation author-derived) | Administrators can add custom fields with supported types, validation/default/form/search/report behavior; staff admin view includes custom fields. | CMP01-BEH-04, CMP01-BEH-05 |
| 9.6.4-9.6.5 (PDF p. 26) | DELTA (node allocation author-derived) | Active custom fields appear in authorized forms/search/detail/reports/CSV/API; changing/deactivating a definition preserves stored values and audit history. | CMP01-BEH-05, CMP01-BEH-06 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | Role and record scope govern UI and service operations; server enforces permission and source-specified 401/403 results. | CMP01-BEH-07; final family `Authentication and role scope` |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Compose namespaces/modules, generic schema editor mechanics, internal field storage representation, and platform-wide schema APIs are not specified. | CMP01-AD-01 |

## Attribution note

This node allocation is author-derived. The source provisions are customer behaviors; it does not say that they first become due in a Compose node. The final suite must test the field's complete projection and persistence when the corresponding customer surface is available.

## Final-suite membership

CMP01-BEH-01..06 map to constituent/request schema, category, custom-field, and audit acceptance; `CMP01-BEH-07` is inherited into `Authentication and role scope` / `FIN-04-API-AUTHZ`. CMP01-AD-01 is excluded from source-requirement coverage.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-02/source-clauses.md -->
# C311-REF-CMP-02 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups record CRUD, lists, filters, sorting, paging, revisions, and optimistic concurrency. The specification does not require generic Compose records or a particular query engine. It does require the City311 record lifecycle, request operations, queue filters, stable request numbers, concurrency results, and scoped exports.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.3-3.3.4 (PDF p. 6) | INHERITED | Existing baseline constituent/request records remain findable/editable with attachments, history, ownership, memberships, and stable IDs preserved. | CMP02-BEH-01 |
| 7.6.1-7.6.6 (PDF pp. 16-17) | DELTA (node allocation author-derived) | Portal/staff/API request submission creates exactly one SUBMITTED request with number/source channel; equivalent API replay returns original; staff-assisted creation records actor. | CMP02-BEH-02 |
| 9.2.2-9.2.4 (PDF p. 23) | DELTA (node allocation author-derived) | Request numbers are atomic and unique across successful/deleted/failed submissions; source defaults and controlled override audit are specified. | CMP02-BEH-03 |
| 9.3.1-9.3.7 (PDF pp. 23-24) | DELTA (node allocation author-derived) | Requester relationships, cardinality, access, notification, notes, reminders, and append-only follow-up records follow the listed values/rules. | CMP02-BEH-04 |
| 10.1.1-10.1.5 (PDF pp. 28-29) | DELTA (node allocation author-derived) | Request status uses the specified state machine; valid transitions are atomic/audited/publicly recorded and invalid transitions leave state unchanged with `INVALID_STATUS_TRANSITION`. | CMP02-BEH-05 |
| 10.7.1-10.7.2 (PDF p. 32) | DELTA (node allocation author-derived) | Mutable request resources expose version/updated_at; stale update returns 409 `VERSION_CONFLICT` plus current version and leaves current values/version intact. | CMP02-BEH-06 |
| 12.2.2-12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff queue filters by the specified dimensions; details derive actions from role/scope and update visible state after success. | CMP02-BEH-07 |
| 8.2.1-8.2.4 (PDF p. 20) | DELTA (node allocation author-derived) | Operations display progress/result; validation preserves valid input and focuses error; retryable failures offer retry without duplicate operation; empty results preserve filters. | CMP02-BEH-08 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose list/query syntax, generic sort/page behavior for all records, and internal revision representation outside 10.7 are not specified. | CMP02-AD-01 |

## Attribution note

These City311 outcomes are customer-backed; placing their first acceptance in CMP-02 is a benchmark-author stage allocation. Do not count generic Compose CRUD as source coverage. Exact pagination is required only where separately specified (for example 11.7 export), not inferred for every UI list.

## Final-suite membership

CMP02-BEH-01..08 map to request lifecycle and concurrency regression. CMP02-AD-01 is excluded from source score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-03/source-clauses.md -->
# C311-REF-CMP-03 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups pages, layouts, navigation, charts, icons, and application linkage. The City311 specification requires particular public/staff surfaces, responsive behavior, visible states, keyboard/focus behavior, and accessibility outcomes. It does not require a Compose page/layout builder, chart library, icon catalogue, or application-linkage data model.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 8.1.1-8.1.3 (PDF p. 20) | DELTA (node allocation author-derived) | Public navigation reaches submit/status/help/language/sign-in; staff navigation exposes role-appropriate sections; request detail presents required information according to permission. | CMP03-BEH-01, CMP03-BEH-02 |
| 12.1.1-12.1.3 (PDF p. 38) | DELTA (node allocation author-derived) | Public portal has all listed views; submission form exposes named controls; anonymous lookup asks request number/email and returns the same generic not-found with empty details for either mismatch. | CMP03-BEH-01, CMP03-BEH-03 |
| 12.2.1-12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff app exposes required views; queue filters by listed dimensions; request detail actions and post-success state follow role/scope. | CMP03-BEH-02 |
| 12.3.1-12.3.3 (PDF pp. 38-39) | DELTA (node allocation author-derived) | Data regions expose applicable loading/empty/populated/denied/not-found/validation/retryable/terminal states; submit has one progress state and resulting confirmation; status labels are exact text and API values uppercase. | CMP03-BEH-03, CMP03-BEH-04 |
| 8.3.1-8.3.3 (PDF p. 21) | DELTA (node allocation author-derived) | Status is text as well as color/icon; successful submission displays and emails request number; constituent-visible history shows complete public action/time/department payload. | CMP03-BEH-03, CMP03-BEH-04 |
| 6.2.1-6.2.5, Table 6.2.1-A (PDF p. 10) | DELTA (node allocation author-derived) | Supported mobile/tablet/desktop viewport bands preserve layout, operable controls, and responsive web behavior; signed-in account/saved state is available across supported devices. | CMP03-BEH-05 |
| 6.3.1-6.3.3, Table 6.3.1-A (PDF p. 11) | DELTA (node allocation author-derived) | Listed minimum browser/client families complete the same workflows with equivalent server-visible outcomes; newer same-family versions SHOULD remain compatible. | CMP03-BEH-06 |
| 6.4.1-6.4.4 (PDF p. 12) | DELTA (node allocation author-derived) | Login, submit, lookup, and staff-update journeys meet WCAG 2.2 AA; keyboard order/focus, programmatic labels/errors, summaries, and assistive announcements are required. | CMP03-BEH-07 |
| 8.2.1-8.2.4, 8.4.1-8.4.3 (PDF pp. 20-21) | DELTA (node allocation author-derived) | Operations show progress/result; validation and retry preserve recoverability; empty states preserve filters; language change preserves work; mobile datasets and primary actions remain operable. | CMP03-BEH-03, CMP03-BEH-05, CMP03-BEH-07 |
| 12.5.1-12.5.3 (PDF p. 39) | DELTA (node allocation author-derived) | Named interactive controls are keyboard-operable; modal focus opens/returns/is contained; route changes move focus to main heading/landmark. | CMP03-BEH-07 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose page/layout editor, chart creation, icon catalog, and application-linkage implementation are not specified. | CMP03-AD-01 |

## Attribution and coverage limitation

The UI outcomes are source-backed; assigning them to CMP-03 is author-derived staging. Playwright can verify selected interactions and accessibility rules, but automated browser assertions alone do not establish full WCAG 2.2 AA conformance. The final release needs an additional documented accessibility evaluation for all applicable journeys and supported clients.

## Final-suite membership

CMP03-BEH-01..07 join `FIN-04-BROWSER-MATRIX`. CMP03-AD-01 is excluded from source requirement coverage.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-04/source-clauses.md -->
# C311-REF-CMP-04 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan groups Compose attachments, import/export, privacy requests, notifications, and automation hooks. The source directly requires City311 submission attachments, retention/deletion behavior, reminders/notifications, and workflow outcomes. It does not require generic Compose attachment/import/export subsystems or a particular automation-hook architecture.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 7.7.1-7.7.3 (PDF p. 17) | DELTA (node allocation author-derived) | Portal/staff/API submissions support Chapter 9 attachment contract; location/geocode flow supports pin movement and preserves form data on geocoding failure. | CMP04-BEH-01, CMP04-BEH-02 |
| 9.4.1-9.4.4 (PDF pp. 24-25) | DELTA (node allocation author-derived) | Request supports up to five attachments, each <=10 MiB, only listed MIME types; filename rule; validation precedes request creation and failure leaves request count unchanged; download follows request-view authorization. External payloads MAY include bytes only when a companion contract explicitly requires. | CMP04-BEH-01, CMP04-BEH-03 |
| 11.6.2, 11.6.5 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Request API attachment body uses filename, media type, and base64 content under the request schema. | CMP04-BEH-01 |
| 13.3.1-13.3.2 (PDF p. 41) | INHERITED | Uploaded bytes use declared persistent volumes; app restart preserves file metadata and server state. | CMP04-BEH-03 |
| 9.7.4-9.7.5 (PDF p. 26) | DELTA (node allocation author-derived) | Requests/audit/history are retained for seven years after closure with metadata; user-requested account deletion anonymizes credentials/current profile but preserves request/audit/legal-retention references through a non-identifying tombstone. | CMP04-BEH-04 |
| 9.3.4, 9.3.6-9.3.7; 10.4.1-10.4.3 (PDF pp. 24, 30-31) | INHERITED | Linked-constituent notification and reminder transitions/history are defined; each due reminder produces exactly one mail/visible notification across attempts/retries. | CMP04-BEH-05 |
| 7.3.1, 7.3.3-7.3.4 (PDF p. 15) | INHERITED | Workflow designer creates/activates/deactivates request-trigger workflows; execution history persists and records required details. | CMP04-BEH-06 |
| 7.3.2, 7.3.5 (PDF p. 15) | INHERITED / CONDITIONAL | Conditions/actions MAY be supported; if an authenticated HTTP workflow action is provided, it uses the configured OAuth client-credentials connection and exposes response/failure in execution log. | CMP04-BEH-06 (conditional only) |
| 11.5.1-11.5.8, 10.6.1-10.6.3, 7.10.3 (PDF pp. 35-36, 19) | INHERITED | Staff can compose/preview/send rich email using fixture; retry schedule/idempotency and sanitized HTML/attachment behavior are specified. | CMP04-BEH-05, CMP04-BEH-07 |
| SOURCE GAP | SOURCE GAP | 9.7.5 defines deletion outcomes but not the request/API/UI operation or confirmation workflow; do not invent one. | CMP04-GAP-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose attachments, generic Compose import/export, privacy-request case management, and internal workflow hooks are not specified. City311-specific import/export is covered only where explicit, e.g. 7.4 and 9.8/11.7. | CMP04-AD-01 |

## Attribution and final suite

Mapping these behaviors to CMP-04 is an author-derived stage allocation. Attachment, privacy, reminder, mail, and workflow behaviors remain in the final customer acceptance suite even if their canonical owning node is C311, SYS, AUT, or DATA. CMP04-GAP-01 must be resolved before account-deletion workflow automation is frozen. CMP04-AD-01 is excluded from source scoring.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-05/source-clauses.md -->
# C311-REF-CMP-05 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups Compose REST APIs, generated type definitions, and compatibility fixtures. The City311 specification provides specific public API contracts; it does not require a generic Compose REST surface, generated protobuf/TypeScript types, or a particular fixture/test-library format.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior on unchanged baseline endpoints. | CMP05-BEH-01 |
| 4.3.1-4.3.3, 6.5.1 (PDF pp. 9, 12) | INHERITED | API/service operations enforce authentication, role, and record scope with source-defined 401/403 outcomes. | CMP05-BEH-01 |
| 7.6.5-7.6.6 (PDF p. 17) | DELTA (node allocation author-derived) | Integration clients submit requests through the public API; equivalent idempotent replay returns original and exactly one record persists. | CMP05-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Request API request schema, headers/scopes, response fields/statuses, errors, and error envelope are specified. | CMP05-BEH-02, CMP05-BEH-03 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | CRM data-export entities, permission, pagination/filter/order, response shape/fields, error and rate-limit behavior are specified. | CMP05-BEH-04 |
| 14.1.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Public API and supported persisted/external state may be observed; each operation must create required domain state and side effects. | CMP05-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic Compose REST endpoints, generated type files, protobuf schema layout, compatibility fixture implementation, and OpenAPI generation method are not specified. | CMP05-AD-01 |

## Attribution note

Customer API behaviors are source-backed; assigning their contract checks to CMP-05 is author-derived staging. Source code generation and fixture artifacts are not user requirements. Preserve the API behavior in the final ref suite even if another node owns implementation.

## Final-suite membership

CMP05-BEH-01..04 join the final public API contract suite; CMP05-PR-01 is evidence guidance only; CMP05-AD-01 is excluded from requirement score.

