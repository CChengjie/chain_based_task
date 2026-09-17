<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-01/expected-results.md -->
# C311-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31101-API-01 | Public request endpoint matches 11.6 contract; exactly one durable request under equivalent replay and no request under invalid/unauthorized call. | Wrong status/body, duplicate request, body-changing replay accepted, or error leaks sensitive data. |
| C31101-VOC-01 | Only fixed vocabulary values appear in exposed domain/API values; exact spelling/case preserved. | Invented alias/value is accepted or source-fixed value altered. |
| C31101-PREREQ-01 | Codegen/OpenAPI/mock are labeled derived, no customer score. | Presence of generated file/mock alone is counted as requirement satisfaction. |

No generator route, DTO name, OpenAPI document path, language, or mock topology is source-specified. API scoring is behavioral, not schema-file inspection. `11.6.4(d)` oddly mentions stale-update conflict in POST contract; mark that context as SOURCE GAP until task owner clarifies, do not manufacture stale POST scenario. Final ref: `Resident request lifecycle`, `Seed and vocabulary`, `Resident request lifecycle`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-02/expected-results.md -->
# C311-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31102-PORTAL-01 | Successful portal submission creates one stable numbered `SUBMITTED` request with `PORTAL_ANONYMOUS` or `PORTAL_AUTHENTICATED` channel and source-defined origin/default; it shows/sends confirmation and starts from the fixed next seed number. | Duplicate or missing request, wrong status/number/channel/origin, or no confirmation. |
| C31102-DRAFT-01 | Server-saved draft is visible to creator/authorized staff, survives refresh/restart, remains DRAFT without number until submit, then gets request number. | Lost/unauthorized draft, pre-submit number, or draft is not submit-capable. |
| C31102-LOOKUP-01 | Exact match reveals only public status/history; each mismatch returns equivalent generic not-found and empty detail. | Either mismatch reveals credential validity or request details. |

Server count/status/email must accompany UI confirmation. The source does not prescribe the lookup API route, exact generic message text, consent wording, or account-link UI; status UI is the oracle. Final-ref: `Resident request lifecycle`, `Runtime and preservation`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-03/expected-results.md -->
# C311-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31103-ATT-01 | Source limits/MIME enforced; validation precedes request creation; invalid submit count unchanged; valid files attach to request. | Partial request, disallowed/oversized file accepted, invalid filename accepted, or valid form values lost on failure. |
| C31103-ATT-02 | Authorized users download correct bytes; unauthorized users cannot; bytes/metadata persist through app-only restart. | Cross-scope download, wrong/missing bytes, or restart loss. |
| C31103-SOURCE-GAP-01 | Receipt expiry/cleanup is explicitly unscored until specification adds values. | Any assumed expiry duration or internal object deletion rule used as a customer MUST. |

Supported MIME values are exactly the five in 9.4.2. External payload may include attachment bytes only if a companion contract requires it (9.4.4(b)); this PDF/DOCX do not set that requirement. Final ref: `Resident request lifecycle`, `Runtime and preservation`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-04/expected-results.md -->
# C311-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31104-ID-01 | Valid provider login maps correct local actor; invalid claims leave account set unchanged; linking requires explicit confirmation; session lifetime/logout follow fixed limits. | Silent account takeover/link, invalid identity creates account, wrong role, or local session survives logout. |
| C31104-ACCT-01 | Forgot reply is uniform; one valid reset mail; token one-use/expiry/errors and password policy exact; sessions/audit/security mail and identifier collision outcomes match source. | Account enumeration via reply, token reused, wrong error class, weak password accepted, or collision partially changes state. |
| C31104-LOCALE-01 | Language persists in session and constituent account; current page/server state/valid values survive locale switch. | Lost preference or work, or selector unavailable before/after login. |

Exact identity fixture claims and runtime credentials must come from the task fixture, never hardcoded. No SCIM requirement or guessed account endpoint. Preserve secrets and PII in evidence. Final-ref: `Authentication and role scope`, `Browser compatibility`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-05/expected-results.md -->
# C311-05 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31105-STAFF-01 | Role/scope and queue filters match; only valid transitions succeed; reassignment preserves state/collaborators and produces exact audit/notification consequences. | Cross-scope leak, unauthorized mutation, invalid edge changes state, or missing required side effect. |
| C31105-STAFF-02 | Notes append; reminders obey lifecycle; eligible bulk operation changes all selected atomically, otherwise none and failure is identified. | Note overwrite, duplicate reminder side effect, partial bulk mutation, or wrong confirmation count. |
| C31105-STATE-01 | Every §10.1.2 allowed edge succeeds only with actor/required-field/current-version validation; each successful edge is atomic and has required audit/public-history fields; reopen approval precedes resumed work. | Any listed edge missing or wrongly allowed, invalid edge changes state, transition lacks a required side effect, or work resumes before approval. |

Use source values/status graph from 10.1. Do not add priority semantics or unspecified filter operators/error text. Bulk edit fields and close precondition must be exactly 10.3.3; only a single source-defined authorized route is sufficient. Final-ref: `Staff request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-06/expected-results.md -->
# C311-06 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31106-SCOPE-01 | Cross-boundary list/search omission and direct denial hold; explicit API errors; override requires reason and is audited. | Any out-of-scope data/action leaks, wrong auth status/code, or override lacks reason/audit. |
| C31106-CONST-01 | Profile validations/multiplicity, email verification, relation uniqueness/access/notices, historical snapshots and origin override audit match clauses. | Unverified email replaces current, historical snapshot changes, duplicate relation accepted, forbidden constituent gains access, or audit missing. |

Exact seed credentials are runtime supplied. Role names/data come from Table 4.1.1-A/15.2; no invented users/routes. Source does not fix override reason text or notification body. Final-ref: `Authentication and role scope`, `Staff request lifecycle`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-07/expected-results.md -->
# C311-07 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31107-INT-01 map | Exact map request/response/error values and form recovery/confirmed-coordinate behavior match clauses. | Wrong canonical data/status, secret exposed, or lost form input. |
| C31107-INT-02 | ICS fields/UID semantics, mail capture/retry/idempotency/sanitization, and OAuth target outcomes match cited clauses. | Duplicate event/message, unbounded retry, incorrect status, unmasked secret, or missing execution outcome. |
| C31107-CW-GAP-01 | CivicWorks protocol-specific assertions remain blocked/unscored until companion contract is in task input. | Any assumed route/header/HMAC/key/body treated as source truth. |
| C31107-RT-01 | Valid config reaches local fixtures; missing/malformed required values fail readiness diagnostically; secret remains server-only. | Silent fallback, public egress, false readiness, or secret exposure. |

`11.1.1` explicitly gives precedence to the missing CivicWorks companion for protocol. Preserve this SOURCE GAP in final suite; do not call it a product failure until fixture contract is available. Final-ref: `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`, `Customer-system integrations`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-08/expected-results.md -->
# C311-08 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31108-CW-01 | CRM/external outcomes satisfy 10.2: one order max, success-gated assignment, exact state map, signature/idempotency/version protection, defined recovery. | Duplicate order/transition, wrong mapping, assignment before order success, invalid signature changes CRM state, or retry creates duplicates. |
| C31108-CW-GAP-01 | Protocol assertions are marked blocked by absent authoritative companion, with no inferred route or cryptographic detail. | Treating an invented HMAC scheme/path/body as customer requirement or declaring complete protocol conformance without source. |

No credential-rotation UX, callback endpoint, signature scheme, payload schema, retry schedule, or dead-letter workflow is specified in audited docs. 11.1.1 delegates those to missing companion; mark a release blocker for full integration acceptance. Final-ref: `Customer-system integrations` only after companion is pinned.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-09/expected-results.md -->
# C311-09 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31109-CONFIG-01 | Preview/publication/history/rollback and public content visibility follow source; non-admin denied. | Draft becomes live, rollback fails, required settings unavailable or unauthorized edit. |
| C31109-CFG-02 | Category cardinality/in-use behavior; field validation and presence across form/search/detail/report/CSV/API; old values/audit retained. | Duplicate/missing category, in-use category disabled, field absent from a named surface, or historic values lost. |
| C31109-HELP-01 | Each fixed key has specified surface/English text; localized/versioned admin help opens contextually, preserves work and returns focus. | Missing key/text, work loss, or focus not returned. |

### Exact initial help oracle from Table 15.4.1-A

| Key | Surface | Initial English content |
| --- | --- | --- |
| `public.request.submit` | Public request submission | Describe the issue, choose its type, and provide the location where City service is needed. |
| `public.request.lookup` | Anonymous status lookup | Enter the request number and the email used when the request was submitted. |
| `staff.request.triage` | Staff triage | Confirm the service type, owning department, location, priority, and possible duplicate group. |
| `staff.request.reassign` | Reassignment | Choose an authorised primary assignee and explain why responsibility is changing. |
| `staff.request.bulk-update` | Bulk update | Review the selected requests and confirm that the same change should apply to every eligible record. |
| `admin.workflow.author` | Workflow authoring | Choose a trigger, add conditions and actions, test the workflow, then activate it. |
| `staff.report.create` | Report creation | Choose a report, apply filters, grouping, and sorting, then save or export the result. |
| `admin.branding.publish` | Branding publication | Preview mobile, tablet, and desktop views before publishing the new brand version. |

Do not invent category code beyond Table 9.6.1, field types beyond 9.6.2/15.1.1, or default/error messages. The initial help copy is a normative table cell, not a suggestion. Final ref: `Configuration and administration`, `Configuration and administration`, `Configuration and administration`, `Browser compatibility`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-10/expected-results.md -->
# C311-10 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31110-REPORT-01 | Reports, audit and exports obey source columns/format/pagination/scope; no unverified/opt-out contact. | Wrong rows/format/order, audit mutation or unauthorized data. |
| C31110-MAIL-01 | Preview and capture are correct/sanitized; retries stop at source bounds; uncertain replay yields exactly one message; exhaustion visible. | Unsafe HTML, wrong sender/recipient/body, duplicate capture, retry after permanent error or missing terminal state. |
| C31110-REM-01 | Reminder states/history/time and notification multiplicity satisfy 10.4. | Lost prior due time, repeated effects, invalid terminal transition or time ignores benchmark clock. |

10.6.2(b) says permanent 4xx, while 11.5.6 names 550/553 permanent and 421/451 retryable; flag this wording inconsistency. Do not expand the classification beyond the provided fixture contract. No unspecified retry UI/button text is scored. Final ref: `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Reports, exports, audit and privacy`, `Customer-system integrations`, `Staff request lifecycle`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-C311-11/expected-results.md -->
# C311-11 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| C31111-FINAL-UI-01 | Public journeys are usable at every executed minimum client/viewport; exact public result, request/email state, privacy behavior, saved continuity, keyboard/accessibility outcomes meet source. | Any supported browser/width cannot complete journey, leakage on mismatch, duplicate/partial request, or accessibility blocker. |
| C31111-FINAL-UI-02 | Role/scope-driven staff/admin journeys produce correct durable state and exact audit/fixture side effects; invalid/unauthorized actions have no partial effects. | UI-only success without domain state, scope leak, missing required side effect, or inconsistent state/history. |
| C31111-FINAL-API-RT-01 | Documented public API/runtime/fixture contracts pass independently; unsupported CivicWorks protocol remains SOURCE GAP until companion pinned. | Treating browser mock as external integration proof, skipping restart/migration or claiming unknown client coverage. |
| C31111-TIME-01 | User-visible instants use exact §6.6.2 pattern and wall-time conversion for the applicable EST/EDT offset; source-defined machine timestamps include an explicit UTC offset. `Z` is optional under SHOULD. | Wrong display pattern, wall time inconsistent with the instant/offset, or machine timestamp without an explicit offset. |

Authenticated constituent journeys are not eligible for a pass/fail result until the runtime manifest pins a credential to a seeded constituent. The source seed guarantees constituent records only. Report these scenarios as blocked and exclude neither them nor their clauses from the final coverage denominator.

This node is not a new source of requirements: it composes/deduplicates the applicable original MUSTs from §§3-15. Require each behavior ID to occur in the final suite once as a scored assertion, with owner node and earlier inherited occurrences linked. SHOULD/MAY and author-derived design choices remain unscored. Final-ref: `Full final-reference union`, `Browser compatibility`, `Full final-reference union`.

