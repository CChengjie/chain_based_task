# C311-01 check flow

## C31101-API-01 — service-request public contract
- **Source/status:** 11.6.1-11.6.6, 9.2.1, 15.1.1 DELTA.
- **Actor/seed:** authorized integration client with `service_requests.write`; disposable run, unique `Idempotency-Key`, valid service type and controlled clock.
- **Precondition/actions:** send valid JSON to the exact specified POST; replay identical body, then reuse key with changed body. Send malformed body, no token, and token without scope as separate requests.
- **Oracle:** success 201 with required fields/status/links; equivalent replay 200 original body; changed body 409 `IDEMPOTENCY_CONFLICT`; malformed 422 `VALIDATION_ERROR`; auth 401; scope 403; error object follows 11.6.6.
- **Side effects/atomicity:** exactly one request for new+equivalent replay; invalid/auth failures create none. Cleanup via supported operation or reset isolated seed.
- **Final ref:** `Resident request lifecycle`, `Resident request lifecycle`.

## C31101-VOC-01 — fixed vocabularies
- **Source/status:** 15.1.1/table DELTA. Exercise values via public request/status/relationship/reminder/language/custom-field surfaces as they are introduced; unknown values must not be treated as valid. Source defines legal values but not a universal error code.
- **Final ref:** `Seed and vocabulary`.

## C31101-PREREQ-01 — generated projection/mocks
OpenAPI generation, DTO symbols, deterministic mock implementation are AUTHOR-DERIVED tooling. Do not score artifact existence as a customer MUST.
