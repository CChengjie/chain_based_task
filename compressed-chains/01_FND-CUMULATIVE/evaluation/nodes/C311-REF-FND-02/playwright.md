# C311-REF-FND-02 Playwright plan

## UI Playwright

**N/A for this node's delta.** Docker startup, dependency readiness, migration execution, and volume topology have no user-facing workflow. Do not create a synthetic setup page.

## Playwright APIRequestContext

Use `APIRequestContext` only against source-defined public operations:

- `FND02-API-01`: request the configured `APP_BASE_URL` and `/healthz`; assert the exact status/body contract in 13.1.2-13.1.3.
- `FND02-API-02`: after a product node exposes a supported public create/read operation, create a uniquely marked server-saved record, read it before and after browser refresh/app-only restart, and compare public ID/value. Until then this behavior is deferred, not substituted with a test-only sentinel API.
There is no source-defined generic sentinel route. The prior stage adapter route `/api/v1/runtime/sentinel` is not evidence for the product contract.

## Runtime harness

`FND02-RT-01..04` require an isolated container/Compose harness to start a clean database, inspect declared dependency availability, vary runtime configuration, and restart only the app service. These are black-box runtime observations, not Playwright actions. Keep public egress disabled and provide deterministic local fixtures only.

## Evidence

Retain redacted request/response summaries, dependency health, startup/migration exit statuses, pre/post restart public resource observations, and runtime/browser versions. Do not retain secrets or resident data.
