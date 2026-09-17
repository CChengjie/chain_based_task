<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-01/source-clauses.md -->
# C311-REF-DATA-01 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups DAL connections, drivers, models, schema alteration, and record-value semantics here. The implementer specification requires externally observable state and compatibility, but does not require a DAL, driver abstraction, model layer, or a particular schema-alteration architecture. Those are not customer requirements.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.3 (PDF p. 6) | INHERITED | Authorized staff can still find, open, create, and update baseline constituent and service-request records. | DATA01-BEH-01 |
| 3.3.4 (PDF p. 6) | INHERITED | Existing attachments, history, ownership, department membership, and stable record identifiers remain associated with their records. | DATA01-BEH-02 |
| 6.1.2(a) (PDF p. 10) | INHERITED | Application state resides in the supplied PostgreSQL database and declared persistent storage. | DATA01-BEH-03 |
| 13.3.1-13.3.2 (PDF p. 41) | INHERITED | PostgreSQL data and uploaded attachment bytes use declared persistent volumes; restarting only the app preserves the listed server state. | DATA01-BEH-03, DATA01-BEH-04 |
| 14.2.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Evaluation may run clean/existing-data startup and app restart, and may observe public surfaces, supported persisted state, and declared logs; operations must produce the applicable domain state. | DATA01-PR-01 |
| SOURCE GAP | SOURCE GAP | The source does not identify the baseline route/control used to find, open, create, or update these records; bind the checks to the supplied product's supported surface before freezing automation. | DATA01-BEH-01, DATA01-BEH-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | DAL connection/driver/model abstractions, generic schema alteration, storage engine internals, and a generic record-value API are not independently specified. | DATA01-AD-01 |

## Source gaps

The source requires preservation and authorized record operations, but does not name the baseline UI route, API path, or control labels. The evaluator must bind DATA01-BEH-01/02 to the actual supported baseline surface supplied with the candidate and record that surface before freezing the test. Do not invent a `/dal/*` route or inspect tables as the primary product oracle.

## Final-suite membership

- DATA01-BEH-01..04: final regression suite for baseline records and state preservation; do not score DAL architecture.
- DATA01-PR-01: clean/existing-data runtime evidence only.
- DATA01-AD-01: report as author-derived scope, excluded from source requirement coverage and score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-02/source-clauses.md -->
# C311-REF-DATA-02 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan assigns generic API-gateway routes, filters, profiler, request IDs, CORS/CSRF, and typed errors to this node. The specification does not require a generic gateway architecture, profiler, request-ID scheme, CORS policy, or CSRF mechanism. It does require the named City311 API operations and observable authentication, authorization, and error behavior below.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior for unchanged baseline endpoints. | DATA02-BEH-01 |
| 4.3.1-4.3.3 (PDF p. 9) | DELTA (node allocation author-derived) | Authenticated API requests without permission receive HTTP 403/FORBIDDEN; unauthenticated protected requests receive HTTP 401/UNAUTHENTICATED; role and record scope govern UI and corresponding service operations. | DATA02-BEH-01, DATA02-BEH-02 |
| 6.5.1 (PDF p. 12) | DELTA (node allocation author-derived) | Every server operation enforces authentication and authorization independently of the client interface. | DATA02-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Service-request API requires the published scope/content type/idempotency key and schema; it has specified success, replay, conflict, validation, auth, version, and typed-error outcomes. | DATA02-BEH-03, DATA02-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated export respects role scope, pagination/filter/order, response fields, error codes, and per-client rate limit. | DATA02-BEH-05, DATA02-BEH-06 |
| 14.2.3-14.2.4 (PDF p. 43) | PREREQUISITE | Public API results and supported persisted state may be observed; each operation must produce the applicable domain state and side effects. | DATA02-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Gateway/profiler internals, request-ID format, CORS/CSRF policy, generic route registration, and middleware ordering are not specified. | DATA02-AD-01 |

## Attribution note

The source clauses are customer-facing obligations; assigning them to DATA-02 is the benchmark's staged decomposition, not a source statement that these behaviors first become due in a gateway node. The final suite must retain the obligations even if ownership moves to a later City311/API node.

## Final-suite membership

DATA02-BEH-01..06 join the final API/auth/authorization contract suite. DATA02-PR-01 is evidence guidance only. DATA02-AD-01 receives no source-requirement score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-03/source-clauses.md -->
# C311-REF-DATA-03 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups sink routes, webhook receiving, message bus, and event bus. The source directly specifies a CivicWorks assignment/event outcome but does not specify generic sinks, a message bus, or an event-bus architecture.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 10.2.2-10.2.3 (PDF p. 29) | DELTA (node allocation author-derived) | CivicWorks assignment creates at most one external work order, stores its identifier/URL/version/status, advances CRM to ASSIGNED only after successful creation, and maps external statuses as listed. | DATA03-BEH-01, DATA03-BEH-02 |
| 10.2.4(a)-(c) (PDF p. 29) | DELTA (node allocation author-derived) | CivicWorks events are idempotent, versions are monotonic, and an invalid signature leaves the request in its current state. | DATA03-BEH-03, DATA03-BEH-04 |
| 10.2.5 (PDF p. 29) | DELTA (node allocation author-derived) | After an uncertain create response, recover with the same idempotency key or source-case lookup as permitted by the companion contract. | DATA03-BEH-05 |
| 11.1.1 (PDF p. 32) | SOURCE GAP | The named companion file is authoritative for service discovery, authentication, work-order resources, idempotent creation, lookup, signed events, retries, and errors; that file was not among the supplied source documents. | DATA03-GAP-01 |
| 11.1.2 (PDF p. 32) | DELTA (node allocation author-derived) | Obtain CivicWorks host/token/webhook secret/run ID from runtime configuration. | DATA03-BEH-06 |
| 11.1.3 (PDF p. 32) | SOURCE GAP / PERMISSIVE | The clause says the payload may consist of contract-required identifiers, service type, summary, department, non-sensitive location, and callback information; it does not make this an exhaustive mandatory schema. The authoritative companion contract is absent. | DATA03-GAP-01 |
| 12.2.1, 12.2.3 (PDF p. 38) | DELTA (node allocation author-derived) | Staff have request queue/detail; after successful operations the detail reflects visible status, assignment, history, audit, and external work-order state according to permission. | DATA03-BEH-01, DATA03-BEH-02 |
| 14.1.1, 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | External fixture records/callbacks and public/persisted product state may be observed; operations must produce the applicable required side effects. | DATA03-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic sink routing, generic webhook framework, internal message-bus/event-bus semantics, broker choice, delivery topology, and retry policy beyond 10.2.5/companion contract are not specified. | DATA03-AD-01 |

## Source gap that blocks final oracle freeze

`civicworks-consumer-system.implementer-input.md` is explicitly authoritative under 11.1.1 but is not present in the supplied PDF/DOCX set. The callback path, signature header/canonical bytes, event payload, error statuses, retry schedule, and lookup protocol must not be guessed. Resolve this dependency before making DATA03-BEH-03..06 executable/scored; until then they are provisional black-box test intents, not a frozen evaluator.

## Final-suite membership

DATA03-BEH-01..06 enter the CivicWorks integration suite after the companion contract is supplied. DATA03-PR-01 is evidence guidance; DATA03-AD-01 is excluded from customer scoring.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-04/source-clauses.md -->
# C311-REF-DATA-04 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The node plan groups provisioning, Envoy import/export, YAML/CSV/JSON codecs, and CLI data operations. Generic Envoy operations and a CLI are not required by the supplied City311 specification. The source does directly require repeatable public seeding, ICS import/export, CSV export, and a paginated CRM data-export API.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 7.4.1-7.4.4 (PDF p. 15) | DELTA (node allocation author-derived) | Staff reminder calendars support ICS import/export; fields, timezone representation, repeated-UID update, and cancellation behavior are specified. | DATA04-BEH-01, DATA04-BEH-02 |
| 7.10.4, 9.8.4-9.8.5 (PDF pp. 19, 27) | DELTA (node allocation author-derived) | Authorized managers export eligible contact email addresses with required columns/filtering; CSV format is UTF-8, header, comma, RFC 4180 quoting, CRLF, and ISO 8601 timestamps. | DATA04-BEH-03 |
| 9.8.1-9.8.2 (PDF p. 27) | DELTA (node allocation author-derived) | Minimum report catalogue, filters/sort/grouping, saved definitions, and UTF-8 CSV export are required. | DATA04-BEH-04 |
| 8.2.4 (PDF p. 20) | INHERITED | An empty list/report states zero matching records and preserves active filters. | DATA04-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated CRM export supports listed entities, authorized scope, pagination/filtering, stable order, required fields, and specified errors/rate limit. | DATA04-BEH-05 |
| 13.3.3(a)-(b) (PDF p. 41) | PREREQUISITE | Public seed process loads Appendix 15.2 exactly once on clean run and is idempotent on rerun. | DATA04-PR-01 |
| 14.1.1, Table 14.1.1-A; 14.2.3-14.2.4 (PDF pp. 42-43) | PREREQUISITE | Import/export operations may be evaluated via visible/API/fixture/persisted state; each operation produces applicable results and side effects. | DATA04-PR-02 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Envoy, generic YAML/JSON codecs, a general-purpose provisioning tool, and CLI command names/flags are not customer requirements. | DATA04-AD-01 |
| SOURCE GAP | SOURCE GAP | 7.4.1 names a supplied calendar-exchange surface but neither the PDF nor draft DOCX gives its path/interaction protocol; do not invent one. | DATA04-GAP-01 |

## Attribution note

Mapping these source-backed behaviors to DATA-04 is an author-derived stage allocation. The specification does not assign its full-system reports, calendar exchange, or exports to the DATA chain. Preserve these obligations in the final suite regardless of node ownership.

## Final-suite membership

DATA04-BEH-01..05 join final calendar/export acceptance. DATA04-PR-01/02 are operational evidence lanes. DATA04-AD-01 is excluded from source coverage. Resolve DATA04-GAP-01 before freezing calendar-exchange automation.

