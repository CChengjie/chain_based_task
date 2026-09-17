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
