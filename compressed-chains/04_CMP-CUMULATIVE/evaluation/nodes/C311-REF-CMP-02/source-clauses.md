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
