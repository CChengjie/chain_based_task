# DATA Work-order Coverage

This file records the item-by-item review of the DATA behavior contract against
the `ref-answer/customer-system` source. `PASS` is limited to behavior that is
implemented and locally observable; `PARTIAL` identifies a real subset;
`FAIL` identifies missing behavior; `BLOCKED` marks a source or fixture gap.

| Work-order implementation sequence | Contract provision | Result | Code / verification evidence |
| --- | --- | --- | --- |
| DATA-01.1 | 3.3.3-3.3.4 baseline record CRUD and association continuity | BLOCKED | This ref-answer contains no supplied baseline record surface. The evaluator must resolve the established product route before scoring it. |
| DATA-01.2 | 6.1.2, 13.3.1-13.3.2 persistence across app restart | PARTIAL | State is persisted to `DATA_PATH/state.json`; inherited FND code exposes `/healthz`. PostgreSQL-backed baseline persistence and attachment bytes are not present. |
| DATA-02.1 | 4.3.1-4.3.3 API authentication and scope authorization | PARTIAL | Export distinguishes missing Authorization as 401; scope/role enforcement and existing-record operations are absent. |
| DATA-02.2 | 11.6.1-11.6.6 service-request API, idempotency, validation, version conflicts | FAIL | No service-request create/update endpoint, idempotency store, typed field errors, or optimistic version check. |
| DATA-02.3 | 11.7.1-11.7.4 authenticated export | PARTIAL | `11_data.go` validates auth, page size 1..100, invalid page token, and returns `items`, `next_page_token`, `generated_at`; records, filters, stable IDs, active fields, and rate limiting are absent. |
| DATA-03.1 | 10.2.2-10.2.3 CivicWorks assignment and status mapping | PARTIAL | `11_data.go` constructs the required create projection and forwards the external response; it does not persist a request/work-order association or CRM status. |
| DATA-03.2 | 10.2.4 signed callback idempotency and monotonic version | BLOCKED | The supplied companion callback contract is unavailable and no callback route is implemented. |
| DATA-03.3 | 10.2.5 uncertain-create recovery | PARTIAL | Stable idempotency key forwarding is implemented; lookup/retry recovery and persisted mapping are absent. |
| DATA-03.4 | 11.1.2 runtime configuration and secret boundary | PASS | `CIVICWORKS_BASE_URL`, token, and run ID are read from runtime environment and sent only in server-side outbound headers. |
| DATA-03.5 | 11.1.3 payload boundary | PARTIAL | Payload contains source ID, request number, service type, summary, department, optional location/callback; final companion contract is not available to close the assertion. |
| DATA-04.1 | 7.4.1-7.4.4 ICS import/export | FAIL | No calendar surface, UID update, timezone, or cancellation summary. |
| DATA-04.2 | 7.10.4, 9.8.4-9.8.5 contact CSV export | FAIL | No contact dataset or CSV export implementation. |
| DATA-04.3 | 9.8.1-9.8.2 minimum reports and CSV | FAIL | No report catalogue, filtering/grouping/sorting, saved definitions, or CSV output. |
| DATA-04.4 | 13.3.3 deterministic public seed | BLOCKED | The chain does not supply the Appendix 15.2 public seed operation or baseline record surface. |
| DATA-04.5 | 14.1.1, 14.2.3-14.2.4 observable operations | PARTIAL | CivicWorks assignment and export smoke routes are observable; the remaining operation set is not implemented. |

## Verification

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-playwright.mjs
git diff --check
```

The Go tests pass, including outbound CivicWorks authorization, run ID,
idempotency key, required payload fields, external error propagation, and
missing-runtime configuration. The provided Playwright harness is currently
not a valid full-contract verifier: it only checks three DATA routes. Full browser execution
also remains dependent on the external fixture contract and baseline product
surface.
