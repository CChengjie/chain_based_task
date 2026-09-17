<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-01/expected-results.md -->
# C311-REF-DATA-01 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA01-BEH-01 | Authorized staff can find, open, create, and update the baseline record through its supplied supported surface; refresh returns the saved state. | An authorized operation is lost, changes the stable ID, or cannot be found/opened through the established surface. |
| DATA01-BEH-02 | Existing attachment, history, owner, department membership, and stable identifier remain associated with the same record. | Any association disappears, moves to another record, or is exposed to an actor outside the authorized scope. |
| DATA01-BEH-03 | A committed supported change is still visible after restarting only the application container while retaining PostgreSQL and its volume. | The saved change is lost, duplicated, or attached to a different record. |
| DATA01-BEH-04 | An authorized user can still retrieve the same uploaded test bytes after the application restart. | Metadata remains but bytes are unavailable/corrupt, or an unauthorized actor can retrieve them. |

## Negative cases and boundaries

- Run the out-of-scope actor as a separate authorization control; use the source-defined result and do not substitute a UI-only hidden button for server enforcement.
- A failed update must not be counted as a source violation unless the attempted action was authorized and valid under the established baseline interface.
- No pass/fail assertion may inspect DAL code, driver names, schema/table names, internal record-value types, or source hashes.
- If a baseline route or operation cannot be identified from the supplied candidate, mark the scenario `BLOCKED: interface discovery required`; do not mint a route.
- `NO DIRECT SOURCE CLAUSE` applies to DAL design; successful persistence checks do not prove a specific DAL design is required.

## Permitted variation

Database schema, connection-pool/driver choice, model representation, storage keys, and migration strategy may vary. The user-visible/persisted outcomes and access boundaries stated by the source may not.

## Final suite IDs

`FIN-03-UPGRADE`, `FIN-03-RESTART`, `FIN-04-BASELINE-CRUD`, `FIN-04-BASELINE-REGRESSION`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-02/expected-results.md -->
# C311-REF-DATA-02 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA02-BEH-01 | Existing unchanged baseline API authentication/permission behavior remains valid; source-defined unauthenticated and insufficient-permission outcomes are returned. | Protected access succeeds without authentication/permission, or valid existing clients regress. |
| DATA02-BEH-02 | Permission is enforced by the server operation for role and record scope, even when called directly without the UI. | A direct request bypasses permission or exposes an out-of-scope record. |
| DATA02-BEH-03 | New submission returns 201 and required fields; equivalent replay returns original result; exactly one record exists; changed-body key reuse returns 409 `IDEMPOTENCY_CONFLICT`. | Duplicate record, changed payload accepted under same key, wrong specified status/body, or missing required response fields. |
| DATA02-BEH-04 | Invalid body and stale-version update return the specified 422/409 typed errors; stale response includes current version. | Error code/status/required fields differ, or stale update silently overwrites current state. |
| DATA02-BEH-05 | Scoped exports honor filters/page size and provide stable ascending identifiers within each page and required response fields. | Out-of-scope data appears, active custom fields are omitted, pagination is unusable, or within-page order is unstable. |
| DATA02-BEH-06 | Specified invalid-filter/token and rate-limit responses are observed, including `Retry-After` on 429. | Invalid inputs are treated as success or the documented per-client limit is not enforced. |

## Negative cases and boundaries

- HTTP status and error identifiers above are scored because they are explicit in the source. Do not require a specific message string beyond the source's stated fields.
- A response containing all expected JSON fields does not pass if the request also changes forbidden state or leaks another actor's records.
- CORS, CSRF, request-ID format, profiler output, route naming outside Chapter 11, middleware architecture, and generic API-gateway coverage are `NO DIRECT SOURCE CLAUSE`; exclude them from customer scoring.
- For rate limiting, run in a clean fixture window with a unique client; do not infer a different limit from incidental shared CI traffic.

## Permitted variation

Route implementation internals, gateway libraries, filter implementation, and error-construction architecture may vary. The exact public routes/fields/statuses specified in Chapters 4 and 11 may not.

## Final suite IDs

`FIN-04-API-AUTHZ`, `FIN-04-API-ERRORS`, `FIN-04-SERVICE-REQUEST-API`, `FIN-04-EXPORT-API`, `FIN-04-CONCURRENCY`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-03/expected-results.md -->
# C311-REF-DATA-03 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA03-BEH-01 | Successful fixture acceptance creates no more than one external work order and advances the request to ASSIGNED only after creation succeeds. | Duplicate work order, premature ASSIGNED state, or failed fixture call treated as successful assignment. |
| DATA03-BEH-02 | Request detail displays the associated external work-order state required by 12.2.3 to an authorized actor. | The public staff detail contradicts the actual successful assignment/mapped state or exposes it to an unauthorized actor. |
| DATA03-BEH-03 | Once callback contract is available, replaying the same valid event produces only one corresponding CRM transition and side-effect set. | Duplicate state transition, duplicate audit/notification, or duplicate external mapping is observed. |
| DATA03-BEH-04 | State never regresses on an older version; invalid signature leaves the request unchanged. | Older event overwrites newer state or invalid-signature event mutates state/side effects. |
| DATA03-BEH-05 | After an uncertain create response, contract-permitted recovery yields at most one work order linked to the request. | Retry creates duplicates or no supported recovery is possible when the contract requires recovery. |
| DATA03-BEH-06 | Required CivicWorks settings come from runtime configuration; credentials remain server-side. Payload assertions follow only the 11.1.1 companion contract once available. | A secret is exposed outside server-side runtime or the eventual companion contract is violated. |

## Negative cases and boundaries

- DATA03-BEH-03..05 cannot be released as executable scored tests until the 11.1.1 companion contract is available. Absence is an explicit source gap, not permission to define a callback protocol locally.
- Exact webhook route, signature bytes/header, callback status/body, retry count/delay, and external lookup behavior are not inferable from 10.2.4-10.2.5 alone.
- The SRS requires idempotency/version monotonicity/signature rejection, not a message broker or generic event bus. Such internals receive no score.
- Screenshots and logs must redact tokens, secrets, constituent PII, and attachment data.

## Permitted variation

The system may use synchronous or asynchronous integration internally and any suitable event-delivery mechanism. It must preserve the specified externally visible request/work-order state and side effects.

## Final suite IDs

`FIN-04-CIVICWORKS-ASSIGN`, `FIN-04-CIVICWORKS-CALLBACK`, `FIN-04-CIVICWORKS-CONFIG`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-04/expected-results.md -->
# C311-REF-DATA-04 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA04-BEH-01 | ICS includes required fields and times; repeated UID updates the same reminder; exported reminder reflects the latest event. | Duplicate reminder appears for an existing UID or required fields/times are lost. |
| DATA04-BEH-02 | Cancellation for known UID marks reminder cancelled; unknown UID is ignored and reported in import summary. | Known reminder remains active or unknown event creates a reminder. |
| DATA04-BEH-03 | Contact export includes required columns and only verified, opted-in, in-scope addresses; file satisfies source CSV format. | Unverified/opted-out/out-of-scope contact leaks, required column absent, or CSV byte rules fail. |
| DATA04-BEH-04 | Minimum reports and source-required operations are available; selected filters/group/sort and role scope affect results; empty output retains filter context; CSV format is valid. | A required report/field/operation is absent, scope is exceeded, filters are ignored, or CSV is malformed. |
| DATA04-BEH-05 | Authenticated API export observes scope, filters, page-size/token behavior, stable per-page order, required fields, and exact source error/rate-limit outcomes. | Any specified API result differs, including leakage or missing active custom fields. |
| DATA04-PR-01 | Clean seed supplies Appendix 15.2 once; rerunning preserves one copy and stable IDs. | Duplicate seed rows or changed stable identifiers occur on rerun. |

## Negative cases and boundaries

- Calendar automation remains blocked until the specified calendar-exchange interface is included; do not invent a URL, UI label, or payload schema.
- Envoy, generic import/export formats, CLI verbs/options, and internal provisioning mechanisms have `NO DIRECT SOURCE CLAUSE`; no customer score.
- A required CSV export does not imply CSV import. An API JSON contract does not imply a specific generated client library.
- Use fixture datasets only; exports and evidence must exclude unrelated PII/secrets. Never commit downloaded resident data.
- For fixture seed checks, compare user-visible records and stable IDs; SQL may supplement only if public surfaces cannot expose required persistence and 14.2.3 applies.

## Permitted variation

Internal codecs, report engine, data transport, seed implementation, and export-generation library may vary. Source-defined file formats, record filtering, API outcomes, and idempotent seed behavior may not.

## Final suite IDs

`FIN-03-CLEAN-SEED`, `FIN-04-REPEAT-SEED`, `FIN-04-ICS-ROUNDTRIP`, `FIN-04-CONTACT-EXPORT`, `FIN-04-REPORT-EXPORT`, `FIN-04-EXPORT-API`.

