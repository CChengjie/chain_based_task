# C311-REF-CMP-05 check flow

## CMP05-BEH-01 — baseline API compatibility and access

- **Source/status:** 3.3.5, 4.3.1-4.3.3, 6.5.1 — INHERITED.
- **Actors/seed:** existing baseline API client; unauthenticated client; authenticated clients with and without scope; in-/out-of-scope records.
- **Setup:** pin fixture identity config and seed; execute only documented unchanged baseline endpoints from the supplied candidate and exact Chapter 11 endpoints.
- **Actions:** run the same valid operation as the existing client before/after candidate change; repeat protected request without auth and with insufficient permission.
- **Oracle:** unchanged client authentication/permission remains valid; protected request without auth is 401 `UNAUTHENTICATED`; authenticated request lacking permission is 403 `FORBIDDEN`; scope applies to UI-corresponding operation.
- **Negative/control:** attempt direct API access even when UI hides action; no server-side bypass.
- **Cleanup/evidence:** revoke fixture tokens; retain redacted status/body and actor-scope metadata.
- **Final suite:** `FIN-04-API-COMPAT`, `FIN-04-API-AUTHZ`.

## CMP05-BEH-02/03 — service-request public contract

- **Source/status:** 7.6.5-7.6.6, 11.6.1-11.6.6 — DELTA allocation.
- **Actor/fixture:** authorized integration client with `service_requests.write`; deterministic Appendix 15.2 values; unique key per run.
- **Actions:** send a valid request with required header/body; replay identical body/key; reuse key with changed body; submit malformed field; omit auth/scope in separate cases; follow `links.self` if needed.
- **Oracle:** first success 201 returns `request_id`, `request_number`, `status=SUBMITTED`, `version`, `created_at`, and `links.self`; equivalent replay 200 original body and one persisted request; changed content returns 409 `IDEMPOTENCY_CONFLICT`; malformed input 422 `VALIDATION_ERROR` with field/code array; auth/scope errors per 11.6.4; API envelope per 11.6.6.
- **Negative/control:** no secret, database connection string, or stack path in public errors (6.5.4); failed validation creates no request.
- **Cleanup/evidence:** delete/reset test request; retain sanitized transcripts and fixture count.
- **Final suite:** `FIN-04-SERVICE-REQUEST-API`.

## CMP05-BEH-04 — CRM export contract

- **Source/status:** 11.7.1-11.7.4 — DELTA allocation.
- **Actor/seed:** scoped API client; constituents, service requests, audit events, follow-up actions; active custom field; records across department/district scopes.
- **Actions:** request each supported entity; use page sizes 1/default/max, page token, updated_since, and entity-relevant filters; attempt invalid filter/token; exceed per-client rate in fresh fixture.
- **Oracle:** only authorized records; required fields including active custom fields; stable ascending identifiers within each page; `items`, `next_page_token` or null, `generated_at`; exact specified 422/400/429 errors with Retry-After; max 60/minute/client.
- **Negative/control:** unauthorized scope returns no out-of-scope data; do not assert order between pages beyond per-page guarantee.
- **Cleanup/evidence:** reset rate counters and fixtures; retain redacted page IDs/status and contract assertions.
- **Final suite:** `FIN-04-EXPORT-API`.

## CMP05-PR-01 — public observable API evidence

Keep API response and fixture side-effect records as evidence. Do not use source-generated artifacts or test fixture implementation as the behavior oracle.
