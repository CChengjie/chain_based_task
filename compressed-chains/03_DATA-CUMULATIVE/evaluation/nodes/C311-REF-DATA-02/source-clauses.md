# C311-REF-DATA-02 source clauses

Authority: `implementer-specification-2dev-fe-be-zh.pdf`; clause wording was cross-checked against `implementer-specification-draft-2026-08-23.docx`. The node catalog supplies decomposition only.

## Increment and source boundary

The plan assigns generic API-gateway routes, filters, profiler, request IDs, CORS/CSRF, and typed errors to this node. The specification does not require a generic gateway architecture, profiler, request-ID scheme, CORS policy, or CSRF mechanism. It does require the named City311 API operations and observable authentication, authorization, and error behavior below.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.3.5 (PDF p. 6) | INHERITED | Existing API clients retain valid authentication and permission behavior for unchanged baseline endpoints. | DATA02-BEH-01 |
| 4.3.1-4.3.3 (PDF p. 9) | DELTA (node allocation author-derived) | Authenticated API requests without permission receive HTTP 403/FORBIDDEN; unauthenticated protected requests receive HTTP 401/UNAUTHENTICATED; role and record scope govern UI and corresponding service operations. | DATA02-BEH-01, DATA02-BEH-02 |
| 6.5.1 (PDF p. 12) | DELTA (node allocation author-derived) | Every server operation enforces authentication and authorization independently of the client interface. | DATA02-BEH-02 |
| 11.6.1-11.6.6 (PDF pp. 36-37) | DELTA (node allocation author-derived) | Service-request API requires the published scope/content type/idempotency key and schema; it has specified success, replay, conflict, validation, auth, version, and typed-error outcomes. | DATA02-BEH-03, DATA02-BEH-04 |
| 11.7.1-11.7.4 (PDF p. 37) | DELTA (node allocation author-derived) | Authenticated export respects role scope, pagination/filter/order, response fields, error codes, and per-client rate limit. | DATA02-BEH-05, DATA02-BEH-06 |
| 14.2.3-14.2.4 (PDF p. 43) | PREREQUISITE | Public API results and supported persisted state may be observed; each operation must produce the applicable domain state and side effects. | DATA02-PR-01 |
| NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Gateway/profiler internals, request-ID format, CORS/CSRF policy, generic route registration, and middleware ordering are not specified. | DATA02-AD-01 |

## Attribution note

The source clauses are customer-facing obligations; assigning them to DATA-02 is the benchmark's staged decomposition, not a source statement that these behaviors first become due in a gateway node. The final suite must retain the obligations even if ownership moves to a later City311/API node.

## Final-suite membership

DATA02-BEH-01..06 join the final API/auth/authorization contract suite. DATA02-PR-01 is evidence guidance only. DATA02-AD-01 receives no source-requirement score.
