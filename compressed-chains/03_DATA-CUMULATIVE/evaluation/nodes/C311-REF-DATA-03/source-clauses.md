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
