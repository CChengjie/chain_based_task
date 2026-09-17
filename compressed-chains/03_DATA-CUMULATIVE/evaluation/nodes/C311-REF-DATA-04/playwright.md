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
