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
