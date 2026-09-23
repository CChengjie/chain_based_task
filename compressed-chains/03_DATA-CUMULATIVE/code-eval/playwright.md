<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-01/playwright.md -->
# C311-REF-DATA-01 Playwright plan

## UI Playwright

No new DAL-specific UI is required by the source specification. For inherited baseline behavior, use Playwright only if the supplied baseline exposes the required constituent/request screens. Resolve and freeze accessible names and routes from that supplied product; do not infer a new page from the node title.

## APIRequestContext / runtime harness

The app-restart and PostgreSQL-volume observations are not browser assertions. Use the runtime harness to restart only the application container while preserving its database and volumes. Use `APIRequestContext` only against an already specified public operation or the candidate's documented baseline API; the specification does not define generic DAL routes. If no public read surface exposes a behavior, record a source gap and use only the supplementary persistence observation allowed by 14.2.3, not a schema assertion.

## Scenarios

- `DATA01-BEH-01`: through the established baseline UI/API, create or update a unique test record as an authorized staff actor, then find and open it again.
- `DATA01-BEH-02`: snapshot the user-visible identifier, ownership/scope, history, and attachment association for a seeded baseline record; verify these associations after the update and app restart.
- `DATA01-BEH-03`: commit a uniquely marked server-side change, restart only the app container, and read the same change through its supported product surface.
- `DATA01-BEH-04`: if the fixture includes uploaded bytes, verify the same authorized download remains available after app restart; do not use a private object-store key as the pass oracle.
- `DATA01-AD-01`: no test. A driver count or DAL package check would test implementation, not source-backed behavior.

## Limits

This node's staged placement is not evidence that DAL internals are a City311 requirement. The public interface needed for DATA01-BEH-01/02 must be resolved from the actual candidate baseline; until then those scenarios are specification-grounded but not executable. No customer score may depend on table names, SQL shape, Go types, or adapter packages.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-02/playwright.md -->
# C311-REF-DATA-02 Playwright plan

## UI Playwright

No gateway administration or profiler UI is required by the cited source. Do not assert that a specific CORS, CSRF, request-ID, or profiler control exists. Where the same actor/scope rule is also exercised through a UI in later nodes, that UI journey belongs in the later surface's suite; this node tests the public service boundary directly.

## Playwright APIRequestContext

Use Playwright `APIRequestContext` with the exact source-specified operations:

- `POST /api/v1/service-requests` with OAuth scope `service_requests.write`, JSON, and `Idempotency-Key` (11.6.1-11.6.6).
- `GET /api/v1/export/{entity}` with OAuth scope `crm.export` and role-authorized record scope (11.7.1-11.7.4).

Never use internal endpoints or inspect source code. The public `links.self` from a successful POST is the only supported follow-up URI; do not invent a GET path.

## Scenarios

- `DATA02-BEH-01/02`: exercise unauthenticated, authenticated-but-ungranted, in-scope, and out-of-scope actors on protected operations.
- `DATA02-BEH-03`: submit a valid request, replay the same key/body, then reuse the key with a changed body.
- `DATA02-BEH-04`: submit malformed input and stale-version update cases; assert only errors explicitly specified by 11.6.
- `DATA02-BEH-05`: page through a seeded export with filters and compare stable ascending identifiers and active custom fields.
- `DATA02-BEH-06`: send invalid filter/page token and exceed the per-client rate boundary in a controlled fixture run.

## Limits

Do not claim that passing these API flows proves browser UI behavior, generic gateway feature completeness, CORS/CSRF behavior, or a request-ID convention. Use distinct per-test OAuth clients and resettable fixtures so the rate-limit test cannot contaminate other cases.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-03/playwright.md -->
# C311-REF-DATA-03 Playwright plan

## UI Playwright

Use the staff request-detail surface to initiate the source-required assignment to CivicWorks and observe the resulting public staff state. The SRS defines the request detail as reflecting external work-order state (12.2.3), but does not fix the button label or route. Bind selectors to accessible names in the supplied candidate and freeze them as implementation-facing locators, not customer requirements.

## Playwright APIRequestContext

Inbound callbacks are not a browser interaction. Once the missing 11.1.1 companion contract is supplied, use `APIRequestContext` to send the contract-defined callback to its contract-defined route with valid, invalid, duplicate, and older-version events. Until then do not invent path, headers, payload, or signature construction; mark callback tests blocked by `DATA03-GAP-01`.

## Scenarios

- `DATA03-BEH-01/02`: Playwright performs the assignment action; fixture state and request detail jointly show successful or failed assignment outcomes.
- `DATA03-BEH-03/04`: contract-defined API callback replays prove one transition for duplicate event and no state change for invalid signature.
- `DATA03-BEH-05`: simulate uncertain create response using a fixture fault mode only if the supplied companion contract defines it; retry/reconcile and observe at most one work order.
- `DATA03-BEH-06`: inspect the work-order fixture payload and configured dependency behavior without reading implementation source or secrets.

## Limits

No generic event bus or sink tests are customer requirement checks. Do not assert broker messages, queue names, retry counts, callback URL, or error envelope without explicit source support. Keep integration credentials out of traces and screenshots.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-DATA-04/playwright.md -->
# C311-REF-DATA-04 Playwright plan

## UI Playwright

Use the required staff report catalogue/builder and manager export surfaces (12.2.1) for UI-authored report and contact-email CSV flows. Select actors and filters by the accessible controls exposed by the supplied app; exact UI labels beyond those stated in the specification are not scoreable. Capture the browser download and inspect its bytes with the test harness.

## Playwright APIRequestContext / runtime harness

- Use `APIRequestContext` for the exact `GET /api/v1/export/{entity}` contract in 11.7. Do not turn CLI commands into browser journeys.
- For ICS, use the supplied calendar-exchange surface from 7.4.1. The precise route/control protocol is a source gap; once it is supplied, use Playwright if a browser surface exists, otherwise `APIRequestContext`. Do not guess the endpoint.
- Public seeding/idempotency is a runtime-harness check because the source does not define a UI or CLI invocation.

## Scenarios

- `DATA04-BEH-01/02`: import the same ICS UID twice, then cancel it; compare reminder state and export.
- `DATA04-BEH-03/04`: in the authorized staff UI, generate a contact email export and minimum report CSV; validate downloaded bytes against source format and scoped rows.
- `DATA04-BEH-05`: query CRM API export through `APIRequestContext`, including pagination, scope, filters, and error controls.
- `DATA04-PR-01`: run the declared public seed process twice on a clean isolated environment and compare observable seeded data.

## Limits

Do not assert an Envoy file format, CLI verb, YAML/JSON codec, internal provisioner, undocumented calendar endpoint, or SQL seed schema. CSV import is not required merely because CSV export is required.

