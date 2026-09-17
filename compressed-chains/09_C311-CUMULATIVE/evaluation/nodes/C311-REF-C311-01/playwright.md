# C311-01 Playwright plan

This node has no required browser UX for API projection. Use Playwright `APIRequestContext` only against the source-defined `POST /api/v1/service-requests` and `GET /api/v1/export/{entity}`. Validate exact controlled values, response shapes/statuses and public error behavior. Do not call generator routes, undocumented schema endpoints, or guessed CRUD paths.

Input cases: valid request with optional location/attachment/custom field; malformed field; missing auth; missing scope; equivalent idempotent replay; same key/different body. Export cases are deferred until the export behavior node if not present here. Browser UI flows are owned by C311-02/11.
