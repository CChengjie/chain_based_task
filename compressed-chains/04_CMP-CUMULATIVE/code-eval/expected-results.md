<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-01/expected-results.md -->
# C311-REF-CMP-01 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP01-BEH-01 | Constituent schema, validation, category, language, contact multiplicity, and opt-out follow Table 9.1.1-A and its associated clauses. | A valid source-compliant value is rejected, invalid value is accepted, or stable identity/required behavior differs. |
| CMP01-BEH-02 | Request fields, values, timestamps, request-number/status semantics, channel, and origin conform to Table 9.2.1-A and Chapter 10. | Required fields/rules are missing, wrong origin default is used, or stable ID/number rules fail. |
| CMP01-BEH-03 | Category vocabulary and lifecycle follow 7.8.5; one primary active category is maintained. | In-use category is removed/deactivated before contacts are reassigned or unauthorized category changes succeed. |
| CMP01-BEH-04 | Admin can define supported custom fields; type, required/default/active/validation and choice vocabulary behave as specified. | A specified type/property cannot be configured or invalid values are accepted. |
| CMP01-BEH-05 | Active fields appear in each authorized form, search, detail, report, CSV, and data-export surface. | Any required surface omits an active field/value or leaks it beyond authorization. |
| CMP01-BEH-06 | Changing/deactivating a field preserves previously stored values and audit history. | Historical value/audit is lost or audit is editable. |
| CMP01-BEH-07 | The server rejects unauthorized/unauthenticated attempts with source-defined outcomes and unchanged state. | UI hiding is the only barrier, denial mutates state, or data crosses role/scope. |

## Negative cases and boundaries

- The stage mapping of data schema and custom-field behaviors to CMP-01 is author-derived; do not imply that the source requires Corteza namespace/module architecture.
- The final matrix must cover all eight custom-field types and all surfaces named in 9.6.4; a representative TEXT test is not full acceptance.
- Exact custom-field editor labels, widget types, underlying namespace/module names, storage schema, and internal APIs are not specified and must not be scored.
- Where a source clause defines an outcome but not a route or control, use the required UI/API surface without freezing undocumented labels or paths. Record any genuinely blocking missing interface as a source gap.

## Permitted variation

Field storage, validation library, schema object model, and admin editor layout may vary. Source-defined fields, values, validation, persistence, projection, and authorization may not.

## Final suite IDs

`FIN-04-DOMAIN-SCHEMA`, `FIN-04-CATEGORY-LIFECYCLE`, `FIN-04-CUSTOM-FIELDS`, `FIN-04-AUDIT`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-02/expected-results.md -->
# C311-REF-CMP-02 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP02-BEH-01 | Authorized staff retains baseline find/open/create/update behavior and prior associations. | Baseline operation regresses or an association/stable identifier is lost. |
| CMP02-BEH-02 | Successful portal/staff/API creation yields exactly one source-compliant request; API includes required response fields and staff actor is audited. | Duplicate/missing request, wrong status/channel/origin, or missing staff audit actor. |
| CMP02-BEH-03 | Request numbers are unique/stable under successful, failed, deleted, and concurrent submissions; equivalent replay returns original and conflicting reuse is rejected. | Collision, number allocated while draft, replay duplication, or conflicting payload accepted. |
| CMP02-BEH-04 | Relationship cardinality/access and append-only note/reminder behavior match Chapter 9; notification recipients/events match 9.3.4 and each due reminder produces exactly one notification under 10.4.3. | Unauthorized linked access, duplicate relationship, editable history, wrong reminder state, or missing/duplicate due-reminder delivery. |
| CMP02-BEH-05 | Valid transitions follow 10.1; invalid transition preserves record and returns `INVALID_STATUS_TRANSITION`; public status/history/audit are consistent. | Invalid transition mutates state or a valid transition lacks required side effects. |
| CMP02-BEH-06 | Stale update returns 409 `VERSION_CONFLICT` and current version; winning values/version remain unchanged by loser. | Silent last-write-wins or a stale write corrupts current state. |
| CMP02-BEH-07 | Queue filters and detail actions match source fields and actor scope. | Any required filter is absent/ignored or out-of-scope record/action appears. |
| CMP02-BEH-08 | Source-defined progress/final state, validation recovery, retry safety, and empty-list feedback are observed. | Valid input is discarded, focus/summary missing, filters lost, no retry offered for retryable failure, or action duplicates. |

## Negative cases and boundaries

- Generic Compose CRUD/query/list syntax is not a City311 source clause; test only specified record behavior and interface operations.
- Do not infer queue pagination/sort semantics, a query language, database revision format, or exact error message wording unless another source clause states it.
- Concurrency and retry cases must be deterministic: two controlled browser contexts, unique fixture IDs, reset state, and fixture fault mode.
- UI and API checks must agree on the same actor/resource outcome; hiding a control is not authorization.

## Permitted variation

Record persistence/query architecture and UI layout may vary. Public request data, lifecycle, status/version, filtering, actor scope, and side effects defined by the source may not.

## Final suite IDs

`FIN-04-BASELINE-CRUD`, `FIN-04-REQUEST-CREATE`, `FIN-04-REQUEST-NUMBERS`, `FIN-04-RELATIONSHIPS-FOLLOWUP`, `FIN-04-REQUEST-LIFECYCLE`, `FIN-04-CONCURRENCY`, `FIN-04-STAFF-QUEUE`, `FIN-04-ERROR-RECOVERY`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-03/expected-results.md -->
# C311-REF-CMP-03 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP03-BEH-01 | Required public views and controls are reachable; valid submit has one progress/result; correct lookup shows allowed data; both mismatch cases share the required generic result and empty detail. | Required view/control is absent, duplicate request is created, lookup leaks whether one credential matched, or progress/result behavior is missing. |
| CMP03-BEH-02 | Required staff surfaces and all queue filters work; detail values/actions reflect role and record scope; successful changes update visible result. | Required surface/filter absent, out-of-scope data/action exposed, or UI remains stale after successful operation. |
| CMP03-BEH-03/04 | Each applicable data-region state exists; validation and retry preserve recoverability; status label is text and exact source label, API status uses uppercase vocabulary. | State absent, invalid entry silently lost, retry duplicates operation, empty state loses filters, or status is icon/color only. |
| CMP03-BEH-05 | Every supported band boundary remains usable without document overflow; wide data uses one permitted responsive presentation; language/device continuity and primary actions satisfy source behavior. | Horizontal document overflow, no permitted wide-data presentation, inaccessible primary action, lost route/state/form values, or saved state unavailable after another-device sign-in. |
| CMP03-BEH-06 | Each actually tested minimum browser/OS completes the same workflow with equivalent server-visible result. | A named client cannot complete the flow or yields different server state/side effects. |
| CMP03-BEH-07 | The tested journeys satisfy the enumerated keyboard/focus/label/error/announcement rules, supported by manual review. | Any specified interaction cannot be completed, focus behavior fails, form error is unassociated/unannounced, or applicable manual review identifies an AA blocker. |

## Negative cases and boundaries

- Playwright and axe provide evidence for specific observable checks, not a complete proof of WCAG 2.2 AA. Full claim requires a documented evaluation of all named journeys and relevant content/components.
- Browser emulation does not establish actual Edge/Chrome/Firefox/Safari and OS support. Track actual browser and OS coverage separately.
- Source does not require Compose page editor, chart editor, icon system, layout data model, or a specific navigation framework. Those are `NO DIRECT SOURCE CLAUSE`.
- Do not score pixel equality across browsers or infer exact labels not fixed by the specification.

## Permitted variation

Layout composition, CSS framework, chart implementation, and navigation internals may vary if every required user-visible interaction, responsive constraint, status, access rule, and accessibility outcome is met.

## Final suite IDs

`FIN-04-PUBLIC-BROWSER`, `FIN-04-LOOKUP-PRIVACY`, `FIN-04-STAFF-BROWSER`, `FIN-04-AUTHZ-BROWSER`, `FIN-04-RESPONSIVE`, `FIN-04-REFRESH-CONTINUITY`, `FIN-04-BROWSER-MATRIX`, `FIN-04-ACCESSIBILITY`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-04/expected-results.md -->
# C311-REF-CMP-04 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP04-BEH-01 | Allowed attachments are accepted within limits; invalid count/size/type/name fails before request creation and leaves request count unchanged. | Invalid file creates a request/partial attachment, boundary exceeds limits, or allowed input is rejected. |
| CMP04-BEH-02 | Mapping fixture result appears; user-confirmed pin/address and coordinate precision are preserved; required-location rules and failure form retention hold. | Map failure loses entered data, user correction ignored, or a required location is omitted at submit. |
| CMP04-BEH-03 | Authorized users download; unauthorized access is denied; attachment metadata and bytes survive app-only restart. | Direct download bypasses current request scope or bytes disappear/change after restart. |
| CMP04-BEH-04 | Once operation is resolved, deletion anonymizes account values while preserving non-identifying request/audit/legal references and retention metadata. | Credentials/profile remain identifiable or required request/audit/legal reference is removed. |
| CMP04-BEH-05/07 | Reminder lifecycle and notification count are exact; email follows fixture retry/idempotency/sanitization behavior and terminal failures are visible. | Duplicate/missing delivery, wrong lifecycle, secret leakage, invalid HTML/attachment, or missing terminal failure. |
| CMP04-BEH-06 | Workflow is inert before activation, executes only when active, records source-required execution facts, and remains inspectable after deactivation. If authenticated HTTP action is offered, it uses the required OAuth connection and exposes outcome. | Inactive workflow mutates records, history disappears, execution facts are missing, or permission is bypassed; an offered HTTP action violates its conditional contract. |

## Negative cases and boundaries

- CMP04-BEH-04 is not executable until DATA/CMP source gap resolution identifies the supported user-requested deletion operation. Do not treat direct database mutation as user behavior.
- Generic Compose attachment/import/export, privacy-request workflow, notification bus, and automation-hook design have no direct source clause. The City311 operation outcomes above are the only scored scope.
- The source defines attachment validation before creation and request count invariance; no scoring requires a specific temporary-upload architecture unless another source clause specifies it.
- Reuse isolated fixtures and harmless test files. Never include real resident attachments or secrets in Playwright traces, downloads, or evidence bundles.

## Permitted variation

Attachment/object storage, mail queue, workflow engine, and event delivery implementation may vary. User-visible access, validation, persistence, retry, notification, audit, and execution outcomes defined by source may not.

## Final suite IDs

`FIN-04-ATTACHMENT-VALIDATION`, `FIN-04-GEOCODING`, `FIN-04-ATTACHMENT-ACL`, `FIN-04-PRIVACY-RETENTION`, `FIN-04-REMINDER-NOTIFICATION`, `FIN-04-MAIL-DELIVERY`, `FIN-04-WORKFLOW-EXECUTION`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-05/expected-results.md -->
# C311-REF-CMP-05 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP05-BEH-01 | Existing clients retain their source-defined authentication and permission behavior; source-specified 401/403 outcomes and server-side enforcement hold. | Compatibility regresses, credentials are not required, or scope is bypassed. |
| CMP05-BEH-02 | `POST /api/v1/service-requests` returns required source-specified fields/status; equivalent replay returns the original with one request; conflicting replay is rejected. | Wrong status/projection, duplicate request, key conflict accepted, or scope enforcement missing. |
| CMP05-BEH-03 | Invalid input/auth/version cases return exact source-defined statuses/codes and API envelope; invalid request does not persist. | Error shape/status is inconsistent or response leaks secrets/internal state. |
| CMP05-BEH-04 | Export supports entities, scope, filters, page tokens, stable within-page order, required response fields, active custom fields, and source-specified failure/rate behavior. | Any source-defined projection, permission, pagination, format, or rate condition fails. |

## Negative cases and boundaries

- Generic Compose API routes and generated type artifacts are `NO DIRECT SOURCE CLAUSE`; absence is not a City311 spec failure.
- Do not freeze request/response fields beyond Chapters 9/11, error messages beyond stated requirements, or pagination properties not present in 11.7.
- A matching response body alone does not pass when persistence, idempotency, mail/fixture, audit, or authorization side effects are wrong.
- Run rate-limit cases with isolated client identity and deterministic fixture window.

## Permitted variation

API implementation framework, schema generation process, type language, and compatibility fixture format may vary. Public paths, methods, headers, fields, statuses, auth scopes, and side effects stated in the source may not.

## Final suite IDs

`FIN-04-API-COMPAT`, `FIN-04-API-AUTHZ`, `FIN-04-SERVICE-REQUEST-API`, `FIN-04-EXPORT-API`.

