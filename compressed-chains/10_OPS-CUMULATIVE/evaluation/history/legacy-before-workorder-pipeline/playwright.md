<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-01/playwright.md -->
# OPS-01 Playwright Specification

## Surfaces

Seed installation itself has no browser journey. Use a runtime harness to reset and seed the isolated environment; use Playwright `APIRequestContext` and relevant product pages to observe seed records.

## Scenarios

- **OPS01-PW-01 Clean seed:** after clean startup, query supported product surfaces for departments, service types, districts, roles, constituents, requests, draft, and audit. Compare against the exact public seed specification.
- **OPS01-PW-02 Seed replay:** run the documented seed/start operation a second time, then re-query. Assert the same stable identities/counts and no duplicate seeded entities.
- **OPS01-PW-03 Next identifier:** submit the first valid request at the controlled 2026 benchmark instant; assert the public number is `SR-2026-00041`.
- **OPS01-PW-04 Vocabulary:** inspect role-appropriate selectors/API values and assert exact controlled values from §15.1.1.

The §13.4 time/identifier behavior is an inherited regression here (AUT-03/C311-02), not an OPS-01 feature score. Reuse the owner's scenario evidence when the seed, clock, candidate revision, and run inputs match; otherwise rerun under the owner's stable scenario IDs and retain the result as regression evidence.

Do not assert private SQL row shape, loader names, or synthetic credentials. If a category has no supported public read surface, document the missing oracle and use a permitted application surface from §14.2.3 rather than inventing a test-only endpoint.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-02/playwright.md -->
# OPS-02 Playwright Specification

## Applicability

The source requires persistence/restart behavior, not a backup-management UI. Mark backup/restore controls `N/A` unless the product exposes one under a separately sourced requirement. Use Playwright `APIRequestContext` to create/read supported domain state; the runtime harness performs app-only restart while retaining declared volumes.

## Scenarios

- **OPS02-PW-01 Persisted request/draft:** create a request and authenticated server-saved draft via specified public flows; record stable IDs, status, and visible history.
- **OPS02-PW-02 Restart preservation:** restart only the app container; reopen the public portal/staff app and read the same state through authorized product operations.
- **OPS02-PW-03 Attachment persistence:** when attachment capability is present at this snapshot, upload an allowed file; after app-only restart verify its file metadata through a supported product surface and download through the authorized UI/API to compare bytes at the test harness boundary. If not yet introduced, defer to its owning node and require it in final acceptance.
- **OPS02-PW-04 Account/workflow/audit persistence:** retain the runtime-provided account, a saved workflow definition, and an audit entry across app-only restart; verify them through supported authenticated product surfaces and confirm their stable identities/relationships.
- **OPS02-PW-05 Integration recovery persistence:** establish a source-defined pending/recoverable integration state, restart only the app, then verify the recovery state remains observable and resumption does not duplicate the external side effect. Do not invent a recovery state absent from the applicable integration contract.
- **OPS02-PW-06 Scope preservation:** after restart, repeat one authorized and one out-of-scope read; the permission outcomes must remain unchanged.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-03/playwright.md -->
# OPS-03 Playwright Specification

## Observation mode

Migration execution is runtime-level, not a browser flow. Playwright covers before/after product behavior using the supplied pre-migration database and supported UI/API surfaces.

## Scenarios

- **OPS03-PW-01 Existing staff CRUD/API continuity:** Source/status `3.3.2-3.3.3`, `3.3.5`, inherited behavior on migrated baseline. Before and after migration, seeded staff signs in/out; authorized staff finds/opens/creates/updates baseline constituent and request records; supplied existing API client retains authentication/permission behavior on unchanged endpoints. Use only supplied/documented operations.
- **OPS03-PW-02 Stable historical records:** Source/status `3.1.3`, `3.3.4`, inherited. Compare public IDs, request number, department/district, owner, workflow definitions, attachment metadata/availability, history, and audit before/after migration.
- **OPS03-PW-03 Independent scope boundaries:** Source/status `3.3.6`, inherited. Use separate actors/data for department and district; for each, list/search omits out-of-scope record and direct address returns specified denial; include in-scope control.
- **OPS03-PW-04 Repeated migration:** Source/status `3.2.3`, `3.3.1`, DELTA for migration. After migrated startup, rerun documented migration/startup and repeat counts/IDs/relationships and allowed workflows.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-04/playwright.md -->
# OPS-04 Playwright Specification

## Observation mode

Use Playwright UI for the initiating user journey and `APIRequestContext` for public callbacks or HTTP workflow contracts. A deterministic fixture/fault harness supplies outages, response codes, malformed signatures, stale versions, and recovery. Fixture-admin controls are setup, not product behavior.

## Scenarios

- **OPS04-PW-01 Map failure recovery:** use the C311-07-owned map fixture contract to configure its source-defined temporary outage, then initiate geocoding through the real product form. Assert user input/correction remains available and the source-defined recovery path can complete without losing the request. Map response/auth/normalization assertions are inherited from C311-07, not scored again here.
- **OPS04-PW-02 CivicWorks replay/invalid callback:** send a valid event, exact replay, stale version, and invalid signature; assert exactly one valid CRM transition and no state change for invalid events.
- **OPS04-PW-03 Mail failure recovery:** use the C311-07-owned mail fixture contract to create a specified recoverable delivery failure during a real user action; assert the user's entered work remains available for the documented recovery path and that the composed operation reaches one required final effect. Component delivery/capture/sanitization assertions are inherited from C311-07. Keep the documented 10.6.2/11.5.6 conflict blocked; do not choose an interpretation here.
- **OPS04-PW-04 Workflow target recovery:** use the C311-07-owned OAuth target contract to make an authorized user-triggered workflow target unavailable; verify the user/workflow's source-defined recovery state remains available and resumption does not create duplicate domain effects. Component status codes, credential rotation, and secret masking are inherited from C311-07.

Identity claim/session behavior is exercised under C311-04 and is inherited in the final suite; OPS-04 does not add a second identity-provider journey or score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-05/playwright.md -->
# OPS-05 Playwright Specification

## Matrix

Run the same source-defined journeys and compare server-visible outcomes on the minimum supported clients in §6.3.1. Playwright Chromium/Firefox/WebKit are useful runs but do not alone prove Edge, Chrome-branded, desktop Safari, iOS Safari, or Android Chrome requirements.

## Journey set

- Sign in and sign out.
- Public request submission with validation failure followed by successful submission.
- Anonymous status lookup with matching and mismatching credentials.
- Staff request update, including allowed and out-of-scope attempts.
- Keyboard-only path through form errors, modal/help, and primary actions; assert visible focus, labels, error association, and announcements.
- At each required viewport class, assert document width does not exceed viewport and primary navigation/actions remain operable.
- At minimum, cover the supported viewport-class endpoints and responsive breakpoints (360/767, 768/1023, 1024/1920 CSS px) on each required client; record exact widths and do not claim the entire continuous range was exhaustively tested.
- Reuse or rerun the C311-11/CMP-03-owned cross-device state-continuity scenario on distinct device/client runs (not only two viewports in one browser session); retain it as inherited regression evidence, not a new OPS-05 behavior point.

Record actual browser/version, OS/device class, viewport, locale, role/seed, and result. Do not claim a client that was not executed.

