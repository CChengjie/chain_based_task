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
| DATA-02.2 | 11.6.1-11.6.6 service-request API, idempotency, validation, version conflicts | PARTIAL | Create/read/update, required-field 422, equivalent replay 200, changed-body 409 `IDEMPOTENCY_CONFLICT`, and stale-version 409 are implemented; full Chapter 9 schema and role scope remain. |
| DATA-02.3 | 11.7.1-11.7.4 authenticated export | PARTIAL | `11_data.go` exports persisted requests in stable ID order with page size 1..100 and a working opaque continuation token; invalid token and page-size errors use typed responses. Regression tests follow the next token across two pages and reject malformed inputs. Token authenticity, OAuth authorization and scope, entity filters, snapshot consistency, and 60/min rate limiting remain. |
| DATA-03.1 | 10.2.2-10.2.3 CivicWorks assignment and status mapping | PARTIAL | Assignment forwards the required projection and persists local ASSIGNED state when the source request exists; external URL/version mapping and complete staff detail remain. |
| DATA-03.2 | 10.2.4 signed callback idempotency and monotonic version | PASS | The external mock `requirements-detail-table.md` supplies the companion contract; `/integrations/civicworks/events` verifies HMAC-SHA256 over the exact body, accepts the specified event schema, deduplicates event IDs, ignores stale versions, and maps CivicWorks statuses. |
| DATA-03.3 | 10.2.5 uncertain-create recovery | PARTIAL | Stable idempotency key forwarding is implemented; lookup/retry recovery and persisted mapping are absent. |
| DATA-03.4 | 11.1.2 runtime configuration and secret boundary | PASS | `CIVICWORKS_BASE_URL`, token, and run ID are read from runtime environment and sent only in server-side outbound headers. |
| DATA-03.5 | 11.1.3 payload boundary | PARTIAL | Payload contains source ID, request number, service type, summary, department, optional location/callback; final companion contract is not available to close the assertion. |
| DATA-04.1 | 7.4.1-7.4.4 ICS import/export | FAIL | No calendar surface, UID update, timezone, or cancellation summary. |
| DATA-04.2 | 7.10.4, 9.8.4-9.8.5 contact CSV export | FAIL | No contact dataset or CSV export implementation. |
| DATA-04.3 | 9.8.1-9.8.2 minimum reports and CSV | FAIL | No report catalogue, filtering/grouping/sorting, saved definitions, or CSV output. |
| DATA-04.4 | 13.3.3 deterministic public seed | PARTIAL | `external-customer-mock/fixtures/appendix-15.2.json` and `evaluation/ui-appendix-seed.mjs` provide a deterministic seed manifest; loading it into the product's baseline UI/database is still a product operation. |
| DATA-04.5 | 14.1.1, 14.2.3-14.2.4 observable operations | PARTIAL | Service-request CRUD/export, assignment and callback are now observable; UI submission, attachment, calendar, report and seed operations remain outside this adapter. |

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

Additional direct API verification passed: service-request create returned 201;
equivalent idempotent replay returned 200 with the original record; changed-body
key reuse returned 409 `IDEMPOTENCY_CONFLICT`; paginated export returned the
persisted record and `next_page_token`; and a valid HMAC-SHA256 CivicWorks event
returned 200 `accepted`.
The external fixture also passed the SAML metadata/assertion, Appendix 15.2
seed, mail capture, and object-storage smoke checks. The exact CivicWorks
contract is recorded in `external-customer-mock/requirements-detail-table.md`
and exercised by `external-customer-mock/evaluation/callback-contract.mjs`.

The later export regression also verifies that an emitted continuation token
can be consumed for the second page. Request updates now reload the current
record while holding the write lock before comparing the supplied version, so
concurrent stale writes cannot replace a newer value. `go test -race ./cmd/app`
and `go vet ./cmd/app` pass. These checks do not establish the missing OAuth,
scope, filtering, rate-limit, or PostgreSQL requirements.

The fourth DATA release evaluation (after the pagination repair) remained
`RELEASE_FAIL`: ref-answer 60.00/100, current active contracts 3/4, current
assertions 20/35, and inherited assertions 48/410. The evaluator's active
checks do not exercise this export continuation path, so the unchanged score
does not negate the targeted Go regression test or close the other gaps.

The 2026-09-23 cumulative audit also found that this answer is not the exact
continuation of the SYS answer: its B omits 11 files and changes 8 compared
with SYS ref-answer. See `../../CHAIN-LINEAGE-REPORT.md`. A subsequent DATA
repair fills the public error envelope (`message` and `retryable`) for legacy
handlers and generates unique request IDs instead of returning a fixed ID;
targeted tests and `go test ./...` pass. A fresh `evaluation/run.sh --release`
still reports `RELEASE_FAIL` and 60.00/100 (20/35 current, 48/410 inherited
assertions). The envelope assertions already passed before this repair; the
gateway, docs, import and inherited features remain incomplete.
