<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-01/check-flow.md -->
# C311-REF-DATA-01 check flow

## DATA01-BEH-01 — authorized baseline record round trip

- **Source/status:** 3.3.3 — INHERITED.
- **Actor/scope:** seeded staff user authorized for one seeded department and district; a second out-of-scope actor is retained as a negative control.
- **Precondition:** identify the supported baseline constituent/request surface in the supplied candidate. The SRS does not prescribe its route or selector; record the resolved interface in the frozen harness rather than inventing one here.
- **Setup:** reset only the named test fixture; record the selected entity's public ID and current value. Create a uniquely named test entity through the supported UI/API.
- **Actions:** find the created entity through the normal list/search surface, open it, update one permitted field, refresh, then reopen it.
- **Oracle:** the same stable public identifier is returned; the authorized actor sees the saved value after refresh.
- **Negative/control:** repeat a read/update with the out-of-scope actor; apply the corresponding Chapter 4 denial only if that actor is outside the source-defined scope. Do not turn an unspecified UI message into a scored exact string.
- **Cleanup/evidence:** remove only the unique test entity through a supported operation when permitted; retain redacted request/response or Playwright trace and actor/scope fixture IDs.
- **Final suite:** `FIN-04-BASELINE-CRUD`; inherited regression.

## DATA01-BEH-02 — preserve record associations

- **Source/status:** 3.3.4 — INHERITED.
- **Actor/scope:** authorized staff for the seeded record's department/district.
- **Setup:** select one fixture record with an attachment, history, owner, and department membership; capture public-visible values and IDs.
- **Actions:** perform a permitted field update through the product surface; refresh and reopen the record; compare displayed history, owner, membership, and attachment association.
- **Oracle:** existing stable IDs and associations remain attached to the same record; no unrelated record association changes.
- **Negative/control:** attempt the same operation as an actor outside the record scope; the SRS authorization boundary must hold.
- **Cleanup/evidence:** restore only the changed fixture record through a supported UI/API operation; keep a before/after public-state diff with PII redacted.
- **Final suite:** `FIN-03-UPGRADE`, `FIN-04-BASELINE-CRUD`.

## DATA01-BEH-03/04 — app restart persistence

- **Source/status:** 6.1.2(a), 13.3.1-13.3.2 — INHERITED.
- **Actor/scope:** runtime evaluator plus authorized staff; use a unique marker, not production/customer data.
- **Setup:** commit a supported record update and, when available, upload an allowed attachment; save its public ID and authorized download surface. Confirm PostgreSQL and the declared volume remain running.
- **Actions:** stop/recreate only the application container, leaving PostgreSQL and persistent volumes intact; wait for health, revisit the record, and request the attachment as the authorized actor.
- **Oracle:** saved values and listed state remain available through the product surface; authorized attachment bytes remain downloadable and match the submitted test fixture.
- **Negative/control:** separately restart the app without preserving the declared data volume; readiness or preservation may fail, but this destructive control runs only against disposable isolated volumes. Do not use it to assert a recovery contract absent from the source.
- **Cleanup/evidence:** remove the isolated Compose project and unique fixture data; retain app restart transcript, health responses, public-state comparison, and attachment digest.
- **Final suite:** `FIN-03-RESTART`, `FIN-04-BASELINE-REGRESSION`.

## DATA01-PR-01 — allowed persistence evidence

Use public application operations as the primary oracle. A database snapshot may supplement evidence only where 14.2.3 allows persisted-state inspection and the supported surface cannot expose the required fact; never assert a schema/table name or DAL implementation.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-02/check-flow.md -->
# C311-REF-DATA-02 check flow

## DATA02-BEH-01/02 — API authentication and authorization

- **Source/status:** 3.3.5 inherited; 4.3.1-4.3.3 and 6.5.1 delta allocation (author-derived staging).
- **Actors/fixtures:** unauthenticated client; authenticated integration client with `service_requests.write`; authenticated client without that scope; actors in and outside the seeded department/district. Use the provided identity fixture and deterministic seed.
- **Setup:** acquire credentials through the source-specified fixture boundary. Select a protected operation supported by the stage. Do not assume test-only headers or staff-only routes.
- **Actions:** call the operation without credentials, with insufficient scope, then with valid scope for an in-scope and out-of-scope record.
- **Oracle:** HTTP 401 with `UNAUTHENTICATED` for unauthenticated protected access (4.3.2); HTTP 403 with `FORBIDDEN` for authenticated insufficient permission (4.3.1); record visibility/actions conform to Chapter 4 scope.
- **Negative/control:** attempt direct API access after the UI would hide/disable the action; the server must still enforce authorization independently (6.5.1).
- **Cleanup/evidence:** revoke/reset fixture tokens; preserve redacted status/body, actor role/scope, resource scope, and fixture state.
- **Final suite:** `FIN-04-API-AUTHZ`.

## DATA02-BEH-03 — service-request API creation and idempotency

- **Source/status:** 11.6.1-11.6.3 and 7.6.5-7.6.6 — DELTA allocation (author-derived staging).
- **Actor/fixture:** authorized integration client; deterministic requester/service-type seed; unique idempotency key per run.
- **Actions:** POST a valid JSON request with `service_requests.write`; replay equivalent body with same key; replay changed body with same key. Follow only returned `links.self` if a read is needed.
- **Oracle:** first response 201 with required fields/status; equivalent replay 200 with original body and exactly one request; changed-body reuse 409 `IDEMPOTENCY_CONFLICT`.
- **Negative/control:** omit `Idempotency-Key` or required scope and verify the source-specified authorization/validation behavior; do not require an unspecified response for a missing key beyond what clauses 11.6.1 and 11.6.4 provide.
- **Cleanup/evidence:** remove unique request only through a supported operation or reset the isolated fixture; retain redacted responses, request key hash, and fixture request count.
- **Final suite:** `FIN-04-SERVICE-REQUEST-API`.

## DATA02-BEH-04 — typed validation and version errors

- **Source/status:** 11.6.4-11.6.6, 10.7.1-10.7.2 — DELTA allocation.
- **Setup/actions:** POST a malformed body; obtain a mutable resource through its supported public operation, perform one update, then submit another update with its prior version.
- **Oracle:** malformed input returns 422 `VALIDATION_ERROR` with field/code entries; stale update returns 409 `VERSION_CONFLICT` and current version; API error fields follow 11.6.6.
- **Negative/control:** error output must not make undocumented internal stack/path details part of the contract; secrets remain excluded under 6.5.4.
- **Cleanup/evidence:** reset isolated request/resource; retain status, JSON shape, and redacted input.
- **Final suite:** `FIN-04-API-ERRORS`, `FIN-04-CONCURRENCY`.

## DATA02-BEH-05/06 — scoped export, pagination, and limits

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actors/seed:** API client with `crm.export`; records across at least two departments/districts; unique OAuth client for rate-limit isolation.
- **Actions:** request an entity export with `page_size=1`, follow opaque `next_page_token`, repeat with an entity-relevant filter and `updated_since`; separately try invalid filter and invalid token; in a fresh run make 60 then one additional request per client within one minute.
- **Oracle:** output includes `items`, `next_page_token` or null, `generated_at`; IDs are stably ascending within each page; results obey role scope and filters; invalid filter 422 `INVALID_FILTER`, invalid token 400 `INVALID_PAGE_TOKEN`, excess request 429 `RATE_LIMITED` with `Retry-After`.
- **Negative/control:** compare an out-of-scope client and ensure it does not receive another department's records. Do not require global order across pages beyond the stated per-page guarantee.
- **Cleanup/evidence:** reset fixture/counters per client; retain sanitized page IDs, request parameters, status, and `Retry-After` value.
- **Final suite:** `FIN-04-EXPORT-API`, `FIN-04-API-AUTHZ`.

## DATA02-PR-01 — public observation evidence

Store only redacted HTTP transcripts and fixture state. Do not treat internal profiler output, middleware traces, or request-ID headers as source-required evidence.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-03/check-flow.md -->
# C311-REF-DATA-03 check flow

## DATA03-BEH-01/02 — assign and reflect CivicWorks work order

- **Source/status:** 10.2.2-10.2.3, 12.2.1, 12.2.3 — DELTA allocation (author-derived staging).
- **Actor/seed:** authorized staff member with a request in a state eligible for assignment; deterministic CivicWorks fixture; unique run identifier.
- **Setup:** reset the named test request and fixture. Configure the CivicWorks fixture through runtime values from 11.1.2; never paste credentials into test data.
- **Actions:** in Playwright, open the request detail and select the source-supported assignment to CivicWorks. Run once with fixture success, then in an isolated case with a controlled fixture failure.
- **Oracle:** on success, exactly one external work order exists, its public identifier/URL/version/status are associated with the request, and the request becomes ASSIGNED only after fixture success. The detail shows the source-required state. On failure, do not advance the request to ASSIGNED.
- **Negative/control:** repeated user action after an uncertain response must not produce a second work order; exact recovery procedure is governed by DATA03-GAP-01.
- **Cleanup/evidence:** clear only this run's fixture records/request; retain sanitized UI trace, request state, and fixture work-order count/fields.
- **Final suite:** `FIN-04-CIVICWORKS-ASSIGN`.

## DATA03-BEH-03/04 — signed callback, idempotency, and monotonic version

- **Source/status:** 10.2.4 and 11.1.1 — DELTA plus SOURCE GAP.
- **Actor/fixture:** CivicWorks fixture acting as callback producer; a request linked to a known external work order.
- **Setup:** BLOCKED until the companion contract supplies route, signature algorithm/canonicalization, event schema, and expected protocol outcomes.
- **Actions after gap resolution:** send one valid event, replay the same event, send an older event version after a newer version, and send a byte-identical event with invalid signature. Use only the companion-contract callback protocol.
- **Oracle:** duplicate delivery yields only one corresponding CRM transition/side-effect set; state version never regresses; invalid signature leaves the request unchanged. The source does not specify an error status/body for invalid signatures.
- **Negative/control:** invalid signature must not mutate request, audit, notification, or external mapping state; do not infer a particular rejection code.
- **Cleanup/evidence:** reset fixture event queue and test request. Retain redacted callback transcript, before/after public state, audit/history and fixture call count.
- **Final suite:** `FIN-04-CIVICWORKS-CALLBACK`.

## DATA03-BEH-05 — recover uncertain create outcome

- **Source/status:** 10.2.5 plus 11.1.1 — DELTA plus SOURCE GAP.
- **Setup/actions:** blocked until contract defines how to inject an uncertain response and whether recovery uses idempotent retry or source-case lookup. After resolution, trigger one ambiguous create and retry exactly as allowed by that contract.
- **Oracle:** one external work order maximum is associated with the request; no duplicate is created. Do not prescribe which recovery branch is used if the contract permits either.
- **Cleanup/evidence:** isolate request/fixture by benchmark run ID; retain external-work-order count and public request detail.
- **Final suite:** `FIN-04-CIVICWORKS-ASSIGN`, `FIN-04-CIVICWORKS-CALLBACK`.

## DATA03-BEH-06 — configuration and payload boundary

- **Source/status:** 11.1.2 — DELTA allocation; 11.1.3 — SOURCE GAP/PERMISSIVE.
- **Actions:** launch with fixture endpoints/credentials supplied only via runtime configuration; trigger the CivicWorks operation; inspect the fixture's received payload using its public fixture record surface.
- **Oracle:** the required CivicWorks settings are supplied through runtime configuration. Clause 11.1.3 is permissive, not an exhaustive payload schema; assert payload fields only after the companion contract resolves them. Verify credentials remain confined to server-side runtime under 6.5.4.
- **Negative/control:** omit or invalidate credentials only as the companion contract specifies; do not assert an invented status or message.
- **Cleanup/evidence:** destroy only unique fixture records; retain redacted config-key presence and payload field names/values with PII removed.
- **Final suite:** `FIN-04-CIVICWORKS-CONFIG`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-04/check-flow.md -->
# C311-REF-DATA-04 check flow

## DATA04-BEH-01/02 — ICS repeat import and cancellation

- **Source/status:** 7.4.1-7.4.4 — DELTA allocation; exact surface is a source gap.
- **Actor/fixture:** staff member with reminder-calendar access; deterministic clock/timezone; one existing reminder UID and one unknown UID.
- **Setup:** resolve the supplied calendar-exchange surface and fixture protocol before release (DATA04-GAP-01). Prepare ICS containing required UID, SUMMARY, DTSTART, DTEND, DESCRIPTION, STATUS, RRULE when recurring, and LAST-MODIFIED.
- **Actions:** import one event; import the same UID with changed supported fields; export; import a STATUS:CANCELLED version for the existing UID and a cancelled unknown UID; inspect summary and re-export.
- **Oracle:** repeated UID updates one existing event in place; timestamps preserve UTC `Z` or America/New_York as applicable; existing cancelled UID marks its reminder cancelled; unknown UID is ignored and reported in import summary.
- **Negative/control:** repeated import must not create a duplicate; malformed/unsupported input outcomes are not scored unless another source clause defines them.
- **Cleanup/evidence:** remove test reminders via supported surface; retain sanitized ICS and reminder/export state.
- **Final suite:** `FIN-04-ICS-ROUNDTRIP`.

## DATA04-BEH-03 — contact-email CSV export

- **Source/status:** 7.10.4, 9.8.4-9.8.5 — DELTA allocation.
- **Actor/seed:** authorized manager; fixture constituents include verified opted-in, unverified, opted-out, and out-of-scope contacts.
- **Actions:** open the staff export surface, select supported filters, export contact emails, and inspect the downloaded file.
- **Oracle:** only verified emails with `email_opt_out=false` and within manager scope are included; columns include email, display name, primary category, preferred language, and opt-out; file meets CSV encoding/quoting/line-ending/timestamp rules where applicable.
- **Negative/control:** unverified, opted-out, and out-of-scope contacts must be absent. Do not test or require undocumented export buttons or query routes.
- **Cleanup/evidence:** delete the unique export artifact after validation; retain redacted row IDs, parsed headers and byte-format checks.
- **Final suite:** `FIN-04-CONTACT-EXPORT`.

## DATA04-BEH-04 — minimum report CSV

- **Source/status:** 9.8.1-9.8.2, 9.8.5-9.8.6 — DELTA allocation.
- **Actor/seed:** authorized report user; deterministic requests/constituents/follow-up actions across scopes and known dates.
- **Actions:** select each minimum report in the catalogue, apply a date/vocabulary filter, grouping and sort, save the definition if supported, export UTF-8 CSV, reopen the saved report.
- **Oracle:** catalogue contains the five source-defined report types/fields; filters/group/sort affect the result; CSV uses the required byte format and is limited to actor scope.
- **Negative/control:** empty result states zero matches and retains filters (8.2.4); a role cannot read/share broader scope than allowed under 9.8.3.
- **Cleanup/evidence:** remove only test-owned saved definitions; retain report criteria, exported headers/rows, and redacted download.
- **Final suite:** `FIN-04-REPORT-EXPORT`.

## DATA04-BEH-05 — paginated authenticated data export

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actor/seed:** integration client with `crm.export`; records spanning two departments and active custom fields.
- **Actions:** request one entity with page size 1, follow `next_page_token`, apply `updated_since` and an entity-relevant filter, then submit invalid filter/token and controlled rate-limit sequence using an isolated client.
- **Oracle:** response fields and per-page stable ascending identifier order match 11.7.2-11.7.3; items contain Chapter 9 fields and active custom fields; scope enforced; specified 422/400/429 outcomes match 11.7.4.
- **Negative/control:** do not assert global sort across pages beyond the explicit per-page order; unauthorized scope cannot retrieve records.
- **Cleanup/evidence:** reset fixture/counters and preserve redacted response envelopes and page identifiers.
- **Final suite:** `FIN-04-EXPORT-API`.

## DATA04-PR-01/02 — deterministic public seed and evidence

- **Source/status:** 13.3.3, 14.1.1, 14.2.3-14.2.4 — PREREQUISITE/operational acceptance.
- **Setup/actions:** start empty isolated runtime; run the documented public seed process; observe Appendix 15.2 fixture records through supported surfaces; rerun the same seed process; compare externally visible record identities and counts.
- **Oracle:** dataset is seeded exactly once; rerun does not duplicate or alter stable identifiers. Preserve operation transcript and redacted visible state.
- **Source gap:** method/command for invoking the seed process is not fixed by these clauses; source does not mandate a CLI. Freeze the delivered documented operation as evaluation setup, not as a customer feature.
- **Final suite:** `FIN-03-CLEAN-SEED`, `FIN-04-REPEAT-SEED`.

