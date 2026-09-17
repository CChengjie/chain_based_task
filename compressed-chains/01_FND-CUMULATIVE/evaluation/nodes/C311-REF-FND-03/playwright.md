# C311-REF-FND-03 Playwright plan

## UI Playwright

**N/A for this node's delta.** Bootstrap, runtime config, server diagnostics, and readiness are operational surfaces. Do not create a configuration page unless a later source-backed admin capability requires it.

## Playwright APIRequestContext

- `FND03-API-01`: call the public `/healthz` operation defined by 13.1.3 while required dependencies are available and in an isolated failure control. Assert only source-defined HTTP readiness semantics and the specified success JSON fields.
- `FND03-SEC-01`: from a public unauthenticated request that produces a configuration/dependency failure, verify runtime secrets are not exposed in the response. Exercise only public operations; never ask the test to inspect private app memory.
- `FND03-OBS-01`: use a source-defined operation with a known fixture-side result, and compare its externally observable result/side effect. Logs are supplementary per 14.2.3.

Do not use adapter-only `/api/v1/runtime/config/check`, `/api/v1/runtime/error`, or fixed correlation headers as the product API. The specification does not define those routes.

## Runtime/log harness

`FND03-RT-01` varies required and malformed runtime configuration and observes readiness/recoverability. `FND03-AD-01` may be collected as engineering telemetry only if separately approved, but it is not scored as City311 customer behavior. Keep evidence redacted.
