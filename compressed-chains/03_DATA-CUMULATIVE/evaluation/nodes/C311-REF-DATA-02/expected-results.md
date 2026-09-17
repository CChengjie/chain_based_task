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
