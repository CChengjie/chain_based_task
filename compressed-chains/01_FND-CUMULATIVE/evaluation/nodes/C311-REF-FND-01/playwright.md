# C311-REF-FND-01 Playwright plan

## UI Playwright

**N/A.** This increment defines no user-facing City311 page or interaction. Do not create a fake UI journey just to populate this artifact.

## Playwright APIRequestContext

No product API route is specified for a source-build identity. Do not call the staged adapter's `/api/v1/system/info` or require a `build` marker as product behavior. If the assembled product exposes a documented public health endpoint, the final suite may use `APIRequestContext` for the source-supported health assertion below; keep the exact source-build assertion in the runtime lane.

## Scenarios

- `FND01-PR-01`: use the source-specified repository-root launch command in an isolated clean environment; observe that declared app and database services become available. This is a prerequisite check, not a City311 feature.
- `FND01-PR-02`: no browser assertion. Check dependency availability through the isolated runtime harness, not source-text grep.
- `FND01-PR-03`: no browser assertion. Retain command, exit status, public health observation, and redacted logs as evidence.

## Limits

Build output or a response field such as `build=C311-REF-FND-01` proves only that the test-specific runtime returned that value. It does not establish an original-spec customer behavior. There are no UI journeys or UI assertions in this node.
