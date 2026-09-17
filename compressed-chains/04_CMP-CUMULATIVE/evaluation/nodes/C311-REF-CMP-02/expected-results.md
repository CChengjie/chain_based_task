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
