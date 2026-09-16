<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-01/playwright.md -->
# C311-REF-CMP-01 Playwright plan

## UI Playwright

The source requires staff administration views for custom fields/categories (12.2.1) and an administrator ability to add them (7.12.2, 7.8.5). Exercise those through the actual browser UI as a platform administrator. Use role/name locators for the fields and controls exposed by the candidate. Do not score a specific menu label, page URL, component framework, or builder layout unless the source fixes it.

Recommended browser cases:

- `CMP01-BEH-03`: add/rename a category, use it on a contact, and attempt to retire it while in use.
- `CMP01-BEH-04`: add one representative TEXT field with required/default/validation/localized label, then exercise the administrator-visible saved definition.
- `CMP01-BEH-05/06`: create/update a record through the authorized customer form and verify the active custom field in form, detail, search, report/export surfaces; edit/deactivate the definition and verify historic value/audit remain.
- `CMP01-BEH-07`: repeat the field operation with a role lacking permission and with an out-of-scope actor.

## Playwright APIRequestContext

Use `APIRequestContext` for public API reads/writes when the supplied API contract defines the operation. Do not invent a custom-field endpoint. Where the source does not give an operation path, browser behavior is primary and the exposed integration/export APIs in Chapter 11 are used only as their own specified operations.

## Limits

A single representative browser field test does not cover every field type/projection. Final acceptance needs a parameterized matrix over all eight types and all 9.6.4 surfaces, using public interfaces. Automated accessibility is supplemental; no DOM/source inspection may stand in for user-observable behavior.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-02/playwright.md -->
# C311-REF-CMP-02 Playwright plan

## UI Playwright

Use Playwright for portal/staff actions explicitly required in Chapters 7, 8, and 12:

- service agent submits on behalf of a constituent through staff UI (7.6.4);
- staff queue applies source-required filters and opens request detail (12.2.2-12.2.3);
- authorized staff changes request state and observes status/history/assignment update (10.1, 12.3.3).

Use accessible role/name locators and real browser form interaction. Exact control labels are fixed only where the source states them. For concurrency, open the same request in two independent browser contexts, save a valid edit in one, then submit the stale edit in the other.

## Playwright APIRequestContext

Use Playwright `APIRequestContext` for the exact `POST /api/v1/service-requests` contract in 11.6 and for public read via returned `links.self`. Do not use unspecified generic Compose record routes. API contexts should use fixture-issued tokens with explicit scopes.

## Scenarios

- `CMP02-BEH-02/03`: create and replay a request; verify request number/channel/origin and uniqueness controls.
- `CMP02-BEH-05/06`: drive a valid lifecycle path, reject invalid transition, and run a two-session stale-version conflict.
- `CMP02-BEH-07`: parameterize the queue's specified filter dimensions and verify detail actions under role/scope.
- `CMP02-BEH-08`: invalid form value retains other valid inputs; empty queue/report says zero results and keeps filters; retryable external action yields one underlying operation.

## Limits

Do not assert unspecified query syntax, pagination behavior on the staff queue, internal revision counters, or a particular record-table implementation. Browser journeys are not replaced by API-only success checks for user-facing controls.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-03/playwright.md -->
# C311-REF-CMP-03 Playwright plan

## UI Playwright

This node has genuine browser-visible source behavior. Use Playwright with real browser input and accessible role/name locators. Required journeys include public submit/status lookup and staff queue/detail. Do not replace the browser with API-only tests for navigation, labels, focus, validation association, responsive layout, or announcement behavior.

Configure projects for the source's Edge 128+, Chrome 128+, Firefox 128+, macOS Safari 17+, iOS/iPadOS Safari 17+, and Android Chrome 128+ client matrix where actual supported runners/devices are available. A Playwright WebKit/mobile emulation run is useful but is not evidence that the named OS/browser minimum is met. Retain the exact real browser/OS versions used.

## Scenarios

- `CMP03-BEH-01`: traverse required public views/navigation; submit valid request and perform matching/mismatching status lookup.
- `CMP03-BEH-02`: use staff navigation, queue filters, request detail, and role-derived available actions.
- `CMP03-BEH-03/04`: trigger loading, validation, empty, denied, retryable, terminal, and success states where the corresponding source condition exists; check exact status text and one in-progress action.
- `CMP03-BEH-05`: repeat critical flows at 360, 768, 1024, and 1920 CSS px and verify layout/viewport/primary actions; check saved state after sign-in from another supported device/browser context.
- `CMP03-BEH-06`: run the same server-visible workflow in each declared minimum client; compare resulting public request ID/status/fixture effects.
- `CMP03-BEH-07`: keyboard-only journey, visible focus, associated labels/errors, summary focus, modal focus trap/return, route focus, and status/error announcements; also operate primary controls by pointer and touch. Exercise keyboard cases for menus, dialogs, tabs, autocomplete, date/file selection, map coordinates, table/card alternatives, and bulk controls when those surfaces are present. Pair Playwright checks with an accessibility tree/axe scan and manual assistive-technology review.

## Limits

Do not claim full WCAG conformance solely from axe/Playwright. Do not assert a particular CSS framework, route implementation, chart library, color/icon scheme, or builder UI. Exact UI text is scoreable only for identifiers/status/action wording fixed in the source.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-04/playwright.md -->
# C311-REF-CMP-04 Playwright plan

## UI Playwright

Use Playwright against the public request-submission form for attachment and location flows and the staff request detail for authorized download, reminders, and mail actions. Use actual file upload controls with generated harmless fixture bytes. The source names the user-facing controls but does not fix page URLs or internal component names.

For workflows, use the required staff workflow-definition/execution surfaces (12.2.1) to create/test/activate a workflow and inspect its execution as an authorized designer. Generic Compose hooks not surfaced by the source are not tested.

## Playwright APIRequestContext

Use the exact POST service-request API operation for attachment body tests where the browser cannot efficiently cover the full MIME/size matrix (11.6.1-11.6.6). Use APIRequestContext only for specified public operations; use the provided mail/workflow fixtures for external outcomes. No source-defined delete-account route exists, so privacy deletion remains blocked until the operation surface is specified/discovered without inventing a contract.

## Scenarios

- `CMP04-BEH-01`: browser uploads allowed attachment(s); API matrix tests five/six count boundary, 10 MiB size, allowed/disallowed MIME and filename rules.
- `CMP04-BEH-02`: geocode an allowed seeded address, move pin, confirm coordinates/address; induce controlled map failure and verify form data retained.
- `CMP04-BEH-03`: attempt download as authorized and unauthorized actors; restart app with volume retained and verify same bytes remain available to authorized actor.
- `CMP04-BEH-04`: privacy/deletion outcome is a black-box test intent, but currently blocked by the unspecified source operation; only verify observable consequences once the supported operation is identified.
- `CMP04-BEH-05/07`: create a reminder or send rich email, induce retryable/permanent fixture outcomes, inspect capture/notification and terminal delivery state.
- `CMP04-BEH-06`: workflow designer creates inactive request-trigger workflow, confirms no effect before activation, activates, triggers, deactivates, and inspects retained execution history.

## Limits

Do not use SQL/object-store internals as the primary oracle. Do not guess the privacy deletion endpoint, generic Compose import/export flow, automation hook names, or unsupported mail retry behavior. Sanitize browser traces and attachments.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-CMP-05/playwright.md -->
# C311-REF-CMP-05 Playwright plan

## UI Playwright

The generated-contract/API node has no independent UI requirement. Do not invent an API explorer or schema viewer. Browser journeys that invoke the same customer feature are covered by their owning portal/staff nodes; this node isolates the published HTTP contract.

## Playwright APIRequestContext

Use Playwright `APIRequestContext` for source-defined operations only:

- `POST /api/v1/service-requests` with OAuth scope `service_requests.write`, JSON, and `Idempotency-Key`.
- `GET /api/v1/export/{entity}` with OAuth scope `crm.export` and role-authorized scope.

Validate public JSON fields/statuses and follow returned `links.self` or `next_page_token`; do not guess routes or rely on generated client types. Fixture tokens are minted through the supplied identity fixture. Preserve error response bytes/status but redact token/PII.

## Scenarios

- `CMP05-BEH-01`: regression existing client auth and permission behavior; direct operation attempts with missing/insufficient credentials.
- `CMP05-BEH-02`: request creation, required response projection, equivalent replay, conflicting key, and scope checks.
- `CMP05-BEH-03`: malformed payload and error-envelope contract.
- `CMP05-BEH-04`: export entity/scope/pagination/filter/order/fields and invalid-filter/token/rate-limit contract.

## Limits

Passing API contract checks does not establish that a generated type file exists or that OpenAPI/protobuf generation is reproducible. Those have no direct source clause and must not be scored as City311 requirement behavior.

## CMP cumulative UI smoke

`run-ui-playwright.mjs` exercises the observable Compose workspace included in this package. It navigates with `page.goto`, verifies the workspace landmark and namespace/request controls, submits a service request, observes the `201` confirmation and populated request table, then switches to the custom-field view and saves a required `TEXT` field. The B page is a baseline shell and its CMP request API remains `404`; this is an increment-preservation check, not a passing CMP implementation.
