# C311-REF-DATA-02 check flow

## DATA02-BEH-01/02 — API authentication and authorization

- **Source/status:** 3.3.5 inherited; 4.3.1-4.3.3 and 6.5.1 delta allocation (author-derived staging).
- **Actors/fixtures:** unauthenticated client; authenticated integration client with `service_requests.write`; authenticated client without that scope; actors in and outside the seeded department/district. Use the provided identity fixture and deterministic seed.
- **Setup:** acquire credentials through the source-specified fixture boundary. Select a protected operation supported by the stage. Do not assume test-only headers or staff-only routes.
- **Actions:** call the operation without credentials, with insufficient scope, then with valid scope for an in-scope and out-of-scope record.
- **Oracle:** HTTP 401 with `UNAUTHENTICATED` for unauthenticated protected access (4.3.2); HTTP 403 with `FORBIDDEN` for authenticated insufficient permission (4.3.1); record visibility/actions conform to Chapter 4 scope.
- **Negative/control:** attempt direct API access after the UI would hide/disable the action; the server must still enforce authorization independently (6.5.1).
- **Cleanup/evidence:** revoke/reset fixture tokens; preserve redacted status/body, actor role/scope, resource scope, and fixture state.
- **Final suite:** `FIN-04-API-AUTHZ`.

## DATA02-BEH-03 — service-request API creation and idempotency

- **Source/status:** 11.6.1-11.6.3 and 7.6.5-7.6.6 — DELTA allocation (author-derived staging).
- **Actor/fixture:** authorized integration client; deterministic requester/service-type seed; unique idempotency key per run.
- **Actions:** POST a valid JSON request with `service_requests.write`; replay equivalent body with same key; replay changed body with same key. Follow only returned `links.self` if a read is needed.
- **Oracle:** first response 201 with required fields/status; equivalent replay 200 with original body and exactly one request; changed-body reuse 409 `IDEMPOTENCY_CONFLICT`.
- **Negative/control:** omit `Idempotency-Key` or required scope and verify the source-specified authorization/validation behavior; do not require an unspecified response for a missing key beyond what clauses 11.6.1 and 11.6.4 provide.
- **Cleanup/evidence:** remove unique request only through a supported operation or reset the isolated fixture; retain redacted responses, request key hash, and fixture request count.
- **Final suite:** `FIN-04-SERVICE-REQUEST-API`.

## DATA02-BEH-04 — typed validation and version errors

- **Source/status:** 11.6.4-11.6.6, 10.7.1-10.7.2 — DELTA allocation.
- **Setup/actions:** POST a malformed body; obtain a mutable resource through its supported public operation, perform one update, then submit another update with its prior version.
- **Oracle:** malformed input returns 422 `VALIDATION_ERROR` with field/code entries; stale update returns 409 `VERSION_CONFLICT` and current version; API error fields follow 11.6.6.
- **Negative/control:** error output must not make undocumented internal stack/path details part of the contract; secrets remain excluded under 6.5.4.
- **Cleanup/evidence:** reset isolated request/resource; retain status, JSON shape, and redacted input.
- **Final suite:** `FIN-04-API-ERRORS`, `FIN-04-CONCURRENCY`.

## DATA02-BEH-05/06 — scoped export, pagination, and limits

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actors/seed:** API client with `crm.export`; records across at least two departments/districts; unique OAuth client for rate-limit isolation.
- **Actions:** request an entity export with `page_size=1`, follow opaque `next_page_token`, repeat with an entity-relevant filter and `updated_since`; separately try invalid filter and invalid token; in a fresh run make 60 then one additional request per client within one minute.
- **Oracle:** output includes `items`, `next_page_token` or null, `generated_at`; IDs are stably ascending within each page; results obey role scope and filters; invalid filter 422 `INVALID_FILTER`, invalid token 400 `INVALID_PAGE_TOKEN`, excess request 429 `RATE_LIMITED` with `Retry-After`.
- **Negative/control:** compare an out-of-scope client and ensure it does not receive another department's records. Do not require global order across pages beyond the stated per-page guarantee.
- **Cleanup/evidence:** reset fixture/counters per client; retain sanitized page IDs, request parameters, status, and `Retry-After` value.
- **Final suite:** `FIN-04-EXPORT-API`, `FIN-04-API-AUTHZ`.

## DATA02-PR-01 — public observation evidence

Store only redacted HTTP transcripts and fixture state. Do not treat internal profiler output, middleware traces, or request-ID headers as source-required evidence.
