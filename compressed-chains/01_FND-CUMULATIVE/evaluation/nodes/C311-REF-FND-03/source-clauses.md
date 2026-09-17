# C311-REF-FND-03 source clauses

## Increment

The node-plan adds server bootstrap, strict runtime configuration validation, structured logs, metrics, and typed public errors. Only the externally stated readiness/configuration and secret-boundary outcomes map to source clauses; structured logging, a metrics endpoint, and a particular error taxonomy are not independently required by the source.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 13.1.3 | DELTA | Health reports ready only when required dependencies and migrations are usable; otherwise non-200. | FND03-API-01 |
| 13.2.1-13.2.3 | DELTA | Public runtime config inputs are applied; missing/invalid required values prevent readiness with a diagnostic; public fixture connection inputs come from runtime configuration. | FND03-RT-01, FND03-NEG-01 |
| 6.5.4 | DELTA | Secrets are obtained from runtime config and limited to server-side runtime. | FND03-SEC-01 |
| 14.2.3-14.2.4 | DELTA | Evaluation may inspect public API/browser results, declared fixture records and logs; each control/endpoint produces required observable domain state and side effects. | FND03-OBS-01 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Structured log schema, metrics names/endpoint, request-correlation header, typed error enum, and exact diagnostic text are not specified as product outcomes. | FND03-AD-01 |
| 3.3.5 | INHERITED | Existing API clients retain authentication/permission behavior for unchanged baseline endpoints. | FND03-REG-01 |

## Boundaries

Use the source's stated observable health/configuration/security outcomes. Do not require an invented `VALIDATION_ERROR` code, `/metrics` counter name, request ID format, or structured log key absent a separately approved benchmark contract. Source does not specify exact response text for config failures. No UI is added by this node; Playwright UI is `N/A`.

## Final suite membership

`FND03-API-01`, `FND03-RT-01`, `FND03-SEC-01`, `FND03-NEG-01`, `FND03-OBS-01` feed `FIN-03-CLEAN-START`, `FIN-04-PRIVACY-REGRESSION`, and `FIN-04-OPS-REGRESSION`. `FND03-AD-01` is reported separately and excluded from source coverage. `FND03-REG-01` applies only if the task manifest identifies baseline endpoints.
