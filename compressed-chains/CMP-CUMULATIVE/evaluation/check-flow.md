<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-01/check-flow.md -->
# C311-REF-CMP-01 check flow

## CMP01-BEH-01/02 — constituent and request field/value rules

- **Source/status:** 9.1.1/Table 9.1.1-A and 9.2.1/Table 9.2.1-A — DELTA allocation (author-derived staging).
- **Actors/seed:** authorized platform admin for setup; constituent and service agent for user operations; deterministic seed with known category, department, and request-number sequence.
- **Setup:** reset only namespaced test records. Select a baseline constituent and one request form through required product surfaces.
- **Actions:** inspect required fields; submit representative valid values; try invalid multiplicities, missing required values, invalid enum codes, duplicate verified email, invalid phone/address, and malformed request data; replace a verified email and verify the replacement address; change a constituent address/phone after creating a request and inspect the prior request snapshot/audit; refresh and reopen successful records.
- **Oracle:** required fields and rules match source tables; immutable IDs remain stable; primary category is exactly one active code; language defaults to EN; request status/channel/origin and request-number rules match Chapters 9 and 10; verified-email replacement requires verification; historical snapshot/audit retains old address/phone values.
- **Negative/control:** invalid submission creates no partial record; unauthenticated/prohibited actor cannot bypass access policy. Do not assert data types or UI controls not described by the tables.
- **Cleanup/evidence:** delete only namespaced test records when supported; retain redacted field-level result and before/after public state.
- **Final suite:** `FIN-04-DOMAIN-SCHEMA`.

## CMP01-BEH-03 — category lifecycle

- **Source/status:** 7.8.5(a)-(d), 9.6.1 — DELTA allocation.
- **Actor/seed:** platform administrator; contact fixture assigned to an active category.
- **Actions:** inspect the initial vocabulary; add a category; assign it as the contact's primary category; rename it; attempt to deactivate/remove while in use; reassign the contact and repeat.
- **Oracle:** initial codes are available; category addition/rename works for admin; each contact has one active primary category; an in-use category remains active until contacts are reassigned.
- **Negative/control:** non-admin category changes are denied; invalid/inactive category cannot be selected for a new contact.
- **Cleanup/evidence:** remove only test category after reassigning its test contact; record UI state and authorized actor.
- **Final suite:** `FIN-04-CATEGORY-LIFECYCLE`.

## CMP01-BEH-04/05 — custom-field definition and projection

- **Source/status:** 7.12.2, 9.6.2-9.6.4, 12.2.1 — DELTA allocation.
- **Actor/seed:** platform administrator creates a field; authorized staff/constituent submits data appropriate to its entity; report/export actor has scoped permission.
- **Setup:** define unique stable key and localized label for a TEXT field; also run the final matrix with INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, SINGLE_CHOICE, and MULTI_CHOICE.
- **Actions:** via browser admin view add the field and required/default/active/validation properties; visit authorized create/edit form, search, detail, report, CSV and Chapter 11 export surfaces; save/search/export a test value.
- **Oracle:** all eight supported types and definition properties behave per source; active fields appear in every 9.6.4 surface; invalid values are rejected with recoverable validation.
- **Negative/control:** an unauthorized actor cannot add or use restricted fields; inactive fields do not appear as active inputs but historical values are not erased.
- **Cleanup/evidence:** remove test records and deactivate test definitions only after retaining redacted field/value/oracle evidence.
- **Final suite:** `FIN-04-CUSTOM-FIELDS`.

## CMP01-BEH-06 — definition change preserves history

- **Source/status:** 9.6.5, 9.7.1-9.7.3 — DELTA allocation.
- **Actions:** populate a custom field, capture public detail/export and audit record; change then deactivate its definition through admin UI; reopen and export the historical record.
- **Oracle:** previously stored value and audit history remain; audit remains immutable through application/public API; access follows audit scope rules.
- **Negative/control:** attempt to edit/delete the audit record or reveal another department's entry.
- **Final suite:** `FIN-04-CUSTOM-FIELDS`, `FIN-04-AUDIT`.

## CMP01-BEH-07 — field/schema authorization

- **Source/status:** 4.3.1-4.3.3, 6.5.1 — INHERITED.
- **Actions:** attempt the same category/custom-field operation as a platform admin, an authenticated actor lacking permission, and an unauthenticated actor, through UI and corresponding public service operation where defined.
- **Oracle:** server-side 403/FORBIDDEN or 401/UNAUTHENTICATED as applicable; no state mutation on denial.
- **Cleanup/evidence:** reset test fixtures; preserve redacted status and before/after public data only.
- **Final suite:** `FIN-04-API-AUTHZ`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-02/check-flow.md -->
# C311-REF-CMP-02 check flow

## CMP02-BEH-01 — inherited baseline CRUD/preservation

- **Source/status:** 3.3.3-3.3.4 — INHERITED.
- **Actor/seed:** authorized staff in the seeded department/district; one record with history/attachment/owner.
- **Actions:** find/open, perform an allowed update, refresh/reopen, and compare its stable ID and associations.
- **Oracle:** baseline record remains findable and writable; attachments/history/ownership/membership remain associated.
- **Negative/control:** out-of-scope actor cannot use detail/API to bypass its record scope.
- **Evidence/final suite:** redacted before/after view; `FIN-04-BASELINE-CRUD`, `FIN-04-BASELINE-REGRESSION`.

## CMP02-BEH-02/03 — staff/public request create and stable number

- **Source/status:** 7.6.1-7.6.6, 9.2.2-9.2.4 — DELTA allocation.
- **Actors/seed:** anonymous visitor, authenticated constituent, staff agent, scoped API client; deterministic clock and Appendix 15.2 seed.
- **Actions:** create a valid request through portal, staff-assisted flow, and API in separate isolated cases; replay API body/key; test same key with changed body; run concurrent submissions; also test a failed submission between successful requests.
- **Oracle:** each successful operation creates exactly one request with stable internal ID, unique `SR-YYYY-NNNNN` public number, correct status/source channel and source-defined origin default; staff-assisted record contains actor audit; request numbers remain unique across failed/deleted/successful and concurrent submissions.
- **Negative/control:** equivalent replay returns original; conflicting replay yields `IDEMPOTENCY_CONFLICT`; invalid submission does not consume a duplicate/ambiguous number contrary to 9.2.2.
- **Cleanup/evidence:** fixture reset by run ID; retain public responses/screenshots, mail fixture only where relevant, and redacted record count/IDs.
- **Final suite:** `FIN-04-REQUEST-CREATE`, `FIN-04-REQUEST-NUMBERS`.

## CMP02-BEH-04 — relationships and append-only follow-up

- **Source/status:** 9.3.1-9.3.7 — DELTA allocation.
- **Actions:** attach one primary requester and allowed secondary relationships; try duplicate/second primary; add a constituent note; create/snooze/complete/cancel a reminder; inspect public history/audit/notifications.
- **Oracle:** cardinality and relationship vocabulary hold; portal visibility grants access only for the specified relationship types; note/follow-up is append-only and records actor/times; reminders use required statuses and one recipient/channel; notifications go to the source-defined recipients for the listed events. Exactly-once delivery applies to due reminder notifications under 10.4.3, not to every notification type.
- **Negative/control:** duplicate relationship combination, second primary, unauthorized relationship, or mutation of an existing note/history item is rejected without partial state.
- **Final suite:** `FIN-04-RELATIONSHIPS-FOLLOWUP`.

## CMP02-BEH-05 — status machine

- **Source/status:** 10.1.1-10.1.5 — DELTA allocation.
- **Actions:** follow one valid sequence; attempt an invalid transition; attempt as unauthorized actor and with stale version; inspect status, public history, and audit.
- **Oracle:** valid transition is atomic and creates required audit/public-history event; invalid transition leaves the record unchanged and returns `INVALID_STATUS_TRANSITION`; required labels are text, API values uppercase.
- **Negative/control:** failure may not leave status changed without its corresponding history/audit.
- **Final suite:** `FIN-04-REQUEST-LIFECYCLE`.

## CMP02-BEH-06 — optimistic concurrency

- **Source/status:** 10.7.1-10.7.2 — DELTA allocation.
- **Setup/actions:** open one request/version in two Playwright browser contexts; context A updates; context B submits a different valid change using its stale state.
- **Oracle:** stale update returns HTTP 409 `VERSION_CONFLICT` with current version and current values retained; browser shows a recoverable conflict without silently overwriting A.
- **Cleanup/evidence:** restore test record through supported operation; retain both context traces and sanitized current-version response.
- **Final suite:** `FIN-04-CONCURRENCY`.

## CMP02-BEH-07/08 — queue filters and feedback

- **Source/status:** 12.2.2-12.2.3, 8.2.1-8.2.4 — DELTA allocation.
- **Seed:** records deliberately differ by status, type, department, district, origin/channel, assignee, collaborator, category, created range, and duplicate group.
- **Actions:** apply each required queue filter singly and in supported combinations; open a result; attempt invalid edit; trigger an empty result; simulate one retryable external failure where the relevant fixture supports it.
- **Oracle:** queue results match selected source-defined fields; detail actions reflect actor role/scope; invalid input retains valid values and focuses summary/first invalid input; empty list states zero and retains filters; retry path yields one operation.
- **Negative/control:** cross-department/district record never appears for out-of-scope actor; error/retry cannot duplicate request/work order/email/action.
- **Final suite:** `FIN-04-STAFF-QUEUE`, `FIN-04-ERROR-RECOVERY`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-03/check-flow.md -->
# C311-REF-CMP-03 check flow

## CMP03-BEH-01/03 — public navigation, submit, and lookup

- **Source/status:** 8.1.1, 12.1.1-12.1.3, 12.3.1-12.3.2 — DELTA allocation.
- **Actor/seed:** anonymous visitor, then authenticated constituent; fixed service type/location and unique request number/email fixture.
- **Setup:** run isolated seeded environment, clear browser storage, record viewport/browser. Use source-defined accessible view names where supplied; otherwise discover and freeze semantic locators without scoring exact wording.
- **Actions:** navigate to all required public views; open submit form and confirm source-listed controls; enter valid data and submit; wait for one in-progress state followed by confirmation; look up with matching values, then independently wrong request number and wrong email.
- **Oracle:** required views/controls reachable; successful request appears once, displays its assigned number, and the mail fixture captures that number at the submitted address; matching credentials reveal allowed status/history; either mismatch yields the same generic not-found and empty detail payload; progress/result and applicable empty/error states are visible. Constituent-visible history includes the public action, timestamp, and responsible department as its complete payload.
- **Negative/control:** double-click/retry during in-progress must not create two requests; compare normalized mismatch outcomes without requiring secret-dependent distinctions.
- **Cleanup/evidence:** delete/reset unique request; retain Playwright trace/screenshots with email and request PII redacted.
- **Final suite:** `FIN-04-PUBLIC-BROWSER`, `FIN-04-LOOKUP-PRIVACY`.

## CMP03-BEH-02 — staff navigation, queue, and detail

- **Source/status:** 8.1.2-8.1.3, 12.2.1-12.2.3 — DELTA allocation.
- **Actor/seed:** service agent and platform administrator in known department/district; records seeded across scopes and each queue filter value.
- **Actions:** sign in through the supplied staff authentication flow; navigate to Requests and other required role-appropriate areas; apply each 12.2.2 filter; open an in-scope detail and an out-of-scope route; perform one permitted update.
- **Oracle:** required surfaces are reachable according to role; queue filters match selected dimensions; detail shows listed values according to permission; available actions derive from role/scope; successful action updates visible state/history/audit.
- **Negative/control:** out-of-scope direct route displays access denied or not found per source; UI cannot expose an operation the API would allow incorrectly.
- **Cleanup/evidence:** restore request state through a supported action; retain redacted traces and actor/resource scope IDs.
- **Final suite:** `FIN-04-STAFF-BROWSER`, `FIN-04-AUTHZ-BROWSER`.

## CMP03-BEH-04/05 — status states, responsive layout, and continuity

- **Source/status:** 6.2.1-6.2.5, 8.2.1-8.2.4, 8.4.1-8.4.3, 12.3.3 — DELTA allocation.
- **Actions:** at viewport boundaries 360, 767, 768, 1023, 1024, and 1920 CSS px execute request submit, queue/detail, validation, empty list, and language change; refresh after a server-saved update; sign in to the same account in a second supported device context.
- **Oracle:** status is text with exact displayed labels; viewport does not exceed device width; wide staff data uses responsive cards, controlled horizontal scroll within its data area, or a compact column set; navigation/form/validation/primary actions remain visible and operable; language change preserves route/server-saved state/valid input; saved account/records are available on another supported device.
- **Negative/control:** invalid form input retains other valid values; retryable failure offers retry and one operation; empty list says zero and keeps active filters.
- **Final suite:** `FIN-04-RESPONSIVE`, `FIN-04-REFRESH-CONTINUITY`.

## CMP03-BEH-06 — minimum client equivalence

- **Source/status:** 6.3.1-6.3.2 — DELTA allocation.
- **Setup/actions:** run the same public and staff workflow with each actually available minimum supported browser/OS; use one logical fixture per run.
- **Oracle:** every client completes the same workflow with equivalent server-visible request state and fixture side effects; visual differences are permitted unless a clause constrains them.
- **Negative/control:** do not substitute user-agent spoofing or emulation for a claimed named-client pass.
- **Final suite:** `FIN-04-BROWSER-MATRIX`.

## CMP03-BEH-07 — keyboard/focus/accessibility behavior

- **Source/status:** 6.4.1-6.4.4, 12.5.1-12.5.3 — DELTA allocation.
- **Actions:** use keyboard only through login, submit, lookup, and staff update; open/close dialogs; trigger field errors, status updates, async failure, and route changes; inspect accessibility tree and announcements.
- **Oracle:** logical keyboard order/visible focus; associated labels/errors and form summary; focus contained and restored for modal; route focus at main heading/landmark; status/error announced without losing context.
- **Negative/control:** interactive control inaccessible without pointer, missing associated error, lost focus, or silent asynchronous state fails the corresponding clause.
- **Evidence:** Playwright keyboard trace plus accessibility tree/axe output and signed manual assistive-technology checklist. Automated output alone is not an AA conformance certificate.
- **Final suite:** `FIN-04-ACCESSIBILITY`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-04/check-flow.md -->
# C311-REF-CMP-04 check flow

## CMP04-BEH-01 — attachment validation before request creation

- **Source/status:** 7.7.1, 9.4.1-9.4.3, 11.6.2/11.6.5 — DELTA allocation.
- **Actor/seed:** anonymous visitor and authorized integration client; unique request test run; generated harmless files per permitted MIME type.
- **Setup:** record the public count/snapshot of test requests in an isolated fixture; prepare boundary files: 5 attachments and a sixth; sizes exactly 10 MiB and greater; allowed and disallowed MIME; filename 1-120 chars after path removal and invalid boundary.
- **Actions:** in Playwright, submit permitted attachments through the public form; repeat API cases through exact source endpoint; submit invalid attachment cases and inspect request result/count.
- **Oracle:** at most five and <=10 MiB each; MIME/filename conditions match 9.4, including 1-120 original filename characters after path components are removed; validation occurs before request creation; invalid case leaves request count unchanged.
- **Negative/control:** zero-length/oversized/type mismatch behavior is tested only as source specifies; do not assert scanner internals or error wording not specified.
- **Cleanup/evidence:** delete only test requests/attachments; retain file metadata, public responses/screenshots, before/after count, and fixture byte hashes (no user data).
- **Final suite:** `FIN-04-ATTACHMENT-VALIDATION`.

## CMP04-BEH-02 — geocoding and pin behavior

- **Source/status:** 7.7.2-7.7.3, 9.5.1-9.5.3 — DELTA allocation.
- **Actor/fixture:** resident; deterministic map fixture addresses from Appendix 15.3; service types covering location-required and optional cases.
- **Actions:** enter a recognized address, wait for fixture coordinates, move marker, confirm and submit; separately make mapping fixture unavailable after entering valid form fields.
- **Oracle:** returned fixture coordinate appears, user-confirmed coordinates are authoritative and stored to four decimal places; entered address remains; required service types block submit without address+confirmed coordinates; GENERAL_INQUIRY location remains optional; geocode failure preserves form data, permits address correction, and permits/blocks address-only submission according to selected service type.
- **Negative/control:** out-of-range WGS84 coordinates are rejected; do not require a provider-specific visual map design.
- **Final suite:** `FIN-04-GEOCODING`.

## CMP04-BEH-03 — authorization and durable attachment access

- **Source/status:** 9.4.4, 13.3.1-13.3.2 — DELTA/INHERITED.
- **Actors:** actor with request-view access, actor without it; same request/attachment.
- **Actions:** download through supported request-detail control/API as authorized; attempt same through direct address as unauthorized; restart only app container keeping declared volume; download again as authorized.
- **Oracle:** download follows request-view access; persisted bytes and metadata survive app restart and match uploaded test file.
- **Negative/control:** guessed/previous URL does not bypass current authorization; unauthorized attempt has no attachment disclosure.
- **Final suite:** `FIN-04-ATTACHMENT-ACL`, `FIN-03-RESTART`.

## CMP04-BEH-04 — account deletion and retained references

- **Source/status:** 9.7.4-9.7.5 — DELTA plus SOURCE GAP.
- **Setup:** BLOCKED until the supported constituent-requested deletion operation/actor confirmation surface is identified from source/runtime product material. Seed one constituent with request, audit, and legal-retention reference.
- **Actions after resolution:** perform the user-requested delete through its supported public surface; then inspect account-facing data, request/audit access, and retention metadata as authorized roles.
- **Oracle:** credentials and current profile values are anonymized; request/audit/legal-retention references remain as a non-identifying tombstone. Closed requests/audit/history retain the seven-year obligation and metadata through the benchmark run; do not simulate seven elapsed years.
- **Negative/control:** do not delete the account by SQL or private admin override and claim compliance.
- **Final suite:** `FIN-04-PRIVACY-RETENTION`.

## CMP04-BEH-05/07 — reminder and email delivery

- **Source/status:** 9.3.4, 9.3.6-9.3.7, 10.4.1-10.4.3, 7.10.3, 10.6.1-10.6.3, 11.5.1-11.5.8 — INHERITED.
- **Actor/fixture:** authorized staff, linked constituent, deterministic clock/timezone, resettable mail fixture.
- **Actions:** create/snooze/complete/cancel reminder; run due email and in-app reminders. Separately compose, preview, and send rich email; simulate retryable 421/451, permanent 550/553, and uncertain response/retry.
- **Oracle:** reminder state/due/history follows clauses; exactly one notification per due reminder; mail retry timing attempts at immediate/1s/5s up to 3; permanent response stops; exhausted retry creates visible terminal failure; repeated user action after uncertain response captures one message; HTML/attachments meet allowed sets.
- **Negative/control:** opted-out/disabled notification recipients receive no inapplicable message as defined in relationship rules; secret/attachment bytes are not disclosed outside intended message.
- **Cleanup/evidence:** clear fixture messages and reminders by run ID; retain capture API records and sanitized UI history.
- **Final suite:** `FIN-04-REMINDER-NOTIFICATION`, `FIN-04-MAIL-DELIVERY`.

## CMP04-BEH-06 — workflow activation and execution evidence

- **Source/status:** 7.3.1-7.3.5 — INHERITED; generic Compose hook itself has no direct source clause.
- **Actor/fixture:** authorized workflow designer, request actor, deterministic OAuth workflow target fixture.
- **Actions:** create workflow triggered by request creation or status change; inspect behavior inactive; activate and trigger; deactivate and inspect existing execution history. If the implementation offers an authenticated HTTP action, configure and exercise it as an additional conditional check.
- **Oracle:** inactive workflow does not affect records; active execution records version, trigger, evaluated outcome, attempted actions, result/time/error; deactivation preserves history. If authenticated HTTP action is offered, it uses the configured OAuth client-credentials connection and exposes response status or connection failure.
- **Negative/control:** actor lacking workflow access cannot author/activate; denied record permissions are not elevated by workflow execution. Absence of optional condition/action variants is not a failure unless separately required by an approved task contract.
- **Final suite:** `FIN-04-WORKFLOW-EXECUTION`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-05/check-flow.md -->
# C311-REF-CMP-05 check flow

## CMP05-BEH-01 — baseline API compatibility and access

- **Source/status:** 3.3.5, 4.3.1-4.3.3, 6.5.1 — INHERITED.
- **Actors/seed:** existing baseline API client; unauthenticated client; authenticated clients with and without scope; in-/out-of-scope records.
- **Setup:** pin fixture identity config and seed; execute only documented unchanged baseline endpoints from the supplied candidate and exact Chapter 11 endpoints.
- **Actions:** run the same valid operation as the existing client before/after candidate change; repeat protected request without auth and with insufficient permission.
- **Oracle:** unchanged client authentication/permission remains valid; protected request without auth is 401 `UNAUTHENTICATED`; authenticated request lacking permission is 403 `FORBIDDEN`; scope applies to UI-corresponding operation.
- **Negative/control:** attempt direct API access even when UI hides action; no server-side bypass.
- **Cleanup/evidence:** revoke fixture tokens; retain redacted status/body and actor-scope metadata.
- **Final suite:** `FIN-04-API-COMPAT`, `FIN-04-API-AUTHZ`.

## CMP05-BEH-02/03 — service-request public contract

- **Source/status:** 7.6.5-7.6.6, 11.6.1-11.6.6 — DELTA allocation.
- **Actor/fixture:** authorized integration client with `service_requests.write`; deterministic Appendix 15.2 values; unique key per run.
- **Actions:** send a valid request with required header/body; replay identical body/key; reuse key with changed body; submit malformed field; omit auth/scope in separate cases; follow `links.self` if needed.
- **Oracle:** first success 201 returns `request_id`, `request_number`, `status=SUBMITTED`, `version`, `created_at`, and `links.self`; equivalent replay 200 original body and one persisted request; changed content returns 409 `IDEMPOTENCY_CONFLICT`; malformed input 422 `VALIDATION_ERROR` with field/code array; auth/scope errors per 11.6.4; API envelope per 11.6.6.
- **Negative/control:** no secret, database connection string, or stack path in public errors (6.5.4); failed validation creates no request.
- **Cleanup/evidence:** delete/reset test request; retain sanitized transcripts and fixture count.
- **Final suite:** `FIN-04-SERVICE-REQUEST-API`.

## CMP05-BEH-04 — CRM export contract

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actor/seed:** scoped API client; constituents, service requests, audit events, follow-up actions; active custom field; records across department/district scopes.
- **Actions:** request each supported entity; use page sizes 1/default/max, page token, updated_since, and entity-relevant filters; attempt invalid filter/token; exceed per-client rate in fresh fixture.
- **Oracle:** only authorized records; required fields including active custom fields; stable ascending identifiers within each page; `items`, `next_page_token` or null, `generated_at`; exact specified 422/400/429 errors with Retry-After; max 60/minute/client.
- **Negative/control:** unauthorized scope returns no out-of-scope data; do not assert order between pages beyond per-page guarantee.
- **Cleanup/evidence:** reset rate counters and fixtures; retain redacted page IDs/status and contract assertions.
- **Final suite:** `FIN-04-EXPORT-API`.

## CMP05-PR-01 — public observable API evidence

Keep API response and fixture side-effect records as evidence. Do not use source-generated artifacts or test fixture implementation as the behavior oracle.

