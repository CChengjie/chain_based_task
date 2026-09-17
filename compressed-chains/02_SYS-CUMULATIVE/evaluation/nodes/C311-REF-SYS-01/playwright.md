# C311-REF-SYS-01 Playwright Specification

## Scope and mode

This stage has no source-defined City311 admin UI or route contract. Do not fabricate browser selectors or treat the staged adapter's self-invented endpoints as product evidence. Use Playwright `APIRequestContext` only against the actual candidate's public operations for the API authorization clauses. True UI Playwright flows for employee routes are deferred to the assembled City311 reference and listed in final-suite membership. A UI `N/A` at this node is not a waiver of the final UI requirement.

## Required fixtures

Use source seed roles when the full City311 seed is installed: an unauthenticated visitor; a Constituent; employees in two distinct departments and, where applicable, districts; a Department Manager; a Platform Administrator; plus one in-scope and one out-of-scope request. Exact credentials and request IDs come only from the published fixture manifest, not this document. Freeze `BENCHMARK_NOW`; do not use resident data. If the SYS stage has no source-defined role seed, label any synthetic actor `AUTHOR-DERIVED` and do not award source coverage for that synthetic test.

## APIRequestContext scenarios

### SYS01-PW-API-01: protected operation requires authentication

Source: `4.3.2`, `6.5.1`; behavior `BE-SYS01-01`.

1. Request a source-defined protected read with no credentials.
2. Assert HTTP 401 and machine-readable error code `UNAUTHENTICATED` where the endpoint follows the common API error contract.
3. Repeat for a protected mutation using a harmless invalid/no-op payload; assert denial occurs without a state change. Do not assert a particular body schema beyond the cited error code unless defined elsewhere in the source contract.

### SYS01-PW-API-02: authenticated but ungranted actor is denied

Source: `4.1.1`, Table `4.1.1-A`, `4.3.1`, `6.5.1`; behavior `BE-SYS01-02`.

1. Authenticate as an actor with no grant for the target operation.
2. Attempt the operation through the public API.
3. Assert HTTP 403 and `FORBIDDEN`; read/list the target afterward and assert the attempted mutation did not take effect.
4. Grant exactly the capability whose meaning is established by the candidate role contract, retry, and assert only that intended action becomes available. This grant subtest is not source-scored if the capability vocabulary is implementation-defined.

### SYS01-PW-API-03: client-side visibility cannot authorize the server

Source: `4.3.3`, `6.5.1`; behavior `BE-SYS01-04`.

1. Obtain an ordinary authenticated session.
2. Call the protected operation directly, regardless of whether its UI link is hidden.
3. Assert denial and no mutation. This verifies an observable public boundary; do not inspect source code or infer authorization from a hidden button.

### SYS01-PW-API-04: record-scope boundary (deferred until real City311 records)

Source: `4.1.1`, Table `4.1.1-A`, `4.2.2`, `4.2.3`; behavior `BE-SYS01-03`.

1. As an employee scoped to Department A/district X, list/search requests and directly address a request owned by Department B/district Y.
2. Assert the out-of-scope record is absent from list/search and direct addressing yields the source-defined permission denial.
3. Attempt an update/comment and assert no effect; an actor with explicit applicable scope may perform only the allowed action.

This scenario is executable only when real seeded requests, department/district assignments, and the public request API exist. A generic adapter object does not substitute.

## True UI Playwright

**N/A for this staged node.** At final assembly, `FS-AUTH-UI-DENIAL` must exercise an actual City311 employee route: sign in as the limited employee, navigate to/list-search an out-of-scope request, directly open its URL, and confirm a readable denial without exposing protected fields. Selector, route, and denial copy are `SOURCE GAP` until verified from the pinned product UI; do not invent labels in advance.

## Final suite IDs

`FS-AUTH-ROLE-MATRIX`, `FS-AUTH-RECORD-SCOPE`, `FS-AUTH-HTTP-ERRORS`, `FS-AUTH-UI-DENIAL`, `FS-BASELINE-AUTH-CONTINUITY`.
