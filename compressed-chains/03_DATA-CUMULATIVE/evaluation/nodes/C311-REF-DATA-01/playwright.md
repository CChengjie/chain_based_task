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
