# C311-REF-CMP-05 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP05-BEH-01 | Existing clients retain their source-defined authentication and permission behavior; source-specified 401/403 outcomes and server-side enforcement hold. | Compatibility regresses, credentials are not required, or scope is bypassed. |
| CMP05-BEH-02 | `POST /api/v1/service-requests` returns required source-specified fields/status; equivalent replay returns the original with one request; conflicting replay is rejected. | Wrong status/projection, duplicate request, key conflict accepted, or scope enforcement missing. |
| CMP05-BEH-03 | Invalid input/auth/version cases return exact source-defined statuses/codes and API envelope; invalid request does not persist. | Error shape/status is inconsistent or response leaks secrets/internal state. |
| CMP05-BEH-04 | Export supports entities, scope, filters, page tokens, stable within-page order, required response fields, active custom fields, and source-specified failure/rate behavior. | Any source-defined projection, permission, pagination, format, or rate condition fails. |

## Negative cases and boundaries

- Generic Compose API routes and generated type artifacts are `NO DIRECT SOURCE CLAUSE`; absence is not a City311 spec failure.
- Do not freeze request/response fields beyond Chapters 9/11, error messages beyond stated requirements, or pagination properties not present in 11.7.
- A matching response body alone does not pass when persistence, idempotency, mail/fixture, audit, or authorization side effects are wrong.
- Run rate-limit cases with isolated client identity and deterministic fixture window.

## Permitted variation

API implementation framework, schema generation process, type language, and compatibility fixture format may vary. Public paths, methods, headers, fields, statuses, auth scopes, and side effects stated in the source may not.

## Final suite IDs

`FIN-04-API-COMPAT`, `FIN-04-API-AUTHZ`, `FIN-04-SERVICE-REQUEST-API`, `FIN-04-EXPORT-API`.
