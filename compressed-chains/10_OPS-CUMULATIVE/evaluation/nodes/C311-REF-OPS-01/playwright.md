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
