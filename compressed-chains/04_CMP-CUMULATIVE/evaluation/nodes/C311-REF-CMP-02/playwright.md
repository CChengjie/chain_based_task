# C311-REF-CMP-02 Playwright plan

## UI Playwright

Use Playwright for portal/staff actions explicitly required in Chapters 7, 8, and 12:

- service agent submits on behalf of a constituent through staff UI (7.6.4);
- staff queue applies source-required filters and opens request detail (12.2.2-12.2.3);
- authorized staff changes request state and observes status/history/assignment update (10.1, 12.3.3).

Use accessible role/name locators and real browser form interaction. Exact control labels are fixed only where the source states them. For concurrency, open the same request in two independent browser contexts, save a valid edit in one, then submit the stale edit in the other.

## Playwright APIRequestContext

Use Playwright `APIRequestContext` for the exact `POST /api/v1/service-requests` contract in 11.6 and for public read via returned `links.self`. Do not use unspecified generic Compose record routes. API contexts should use fixture-issued tokens with explicit scopes.

## Scenarios

- `CMP02-BEH-02/03`: create and replay a request; verify request number/channel/origin and uniqueness controls.
- `CMP02-BEH-05/06`: drive a valid lifecycle path, reject invalid transition, and run a two-session stale-version conflict.
- `CMP02-BEH-07`: parameterize the queue's specified filter dimensions and verify detail actions under role/scope.
- `CMP02-BEH-08`: invalid form value retains other valid inputs; empty queue/report says zero results and keeps filters; retryable external action yields one underlying operation.

## Limits

Do not assert unspecified query syntax, pagination behavior on the staff queue, internal revision counters, or a particular record-table implementation. Browser journeys are not replaced by API-only success checks for user-facing controls.
