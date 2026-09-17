# C311-REF-FND-02 source clauses

## Increment

The node-plan increment adds a containerized runtime, PostgreSQL, environment configuration, persistent volumes, health/readiness and empty-database startup. These are operational behaviors, not UI features.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 6.1.1 | DELTA | The solution runs in the containerized cloud environment defined in Chapter 13. | FND02-RT-01 |
| 6.1.2(a)-(b) | DELTA | App state resides in supplied PostgreSQL and declared persistent storage; required hosted dependencies are declared in the runtime. | FND02-RT-02 |
| 13.1.1 | DELTA | The repository-root Compose command starts the app and declared database services. | FND02-RT-01 |
| 13.1.2 | DELTA | The app is reachable at configured `APP_BASE_URL`. | FND02-API-01 |
| 13.1.3 | DELTA | `/healthz` returns HTTP 200 JSON with `status=ok` and `database=ok` only when dependencies and required migrations are usable; otherwise it is non-200. | FND02-API-01, FND02-NEG-01 |
| 13.1.4 | DELTA | Required migrations are applied automatically or by a documented non-interactive Compose startup step. | FND02-RT-03 |
| 13.2.1-13.2.3, Table 13.2.1-A | DELTA | Public runtime configuration inputs are accepted/applied; required config errors prevent readiness with a diagnostic; fixture hosts/ports/tokens/secrets are read from the declared runtime configuration vocabulary. | FND02-RT-04, FND02-NEG-02 |
| 13.3.1 | DELTA | PostgreSQL data and uploaded attachment bytes use declared persistent volumes. | FND02-RT-02 |
| 13.3.2 | DELTA | App-container-only restart preserves the enumerated server state, including accounts, requests, drafts, workflows, audits, file metadata and integration recovery state. | FND02-API-02 |
| 13.5.1-13.5.2 | DELTA | Runtime may use the listed service types; every required dependency is declared and available. | FND02-RT-02 |
| 3.4.2 | DELTA | With database and persistent volumes retained, server-saved changes survive browser refresh and app-container restart. | FND02-API-02 |
| 14.2.1 | INHERITED | Evaluation may use clean startup, migrate an existing baseline database, restart, and repeat startup to check regression. | FND02-REG-01 |

## Boundaries

Playwright UI is `N/A` at this infrastructure increment: no City311 user page is added here. Use `APIRequestContext` only for the specified public health/base-URL behavior. Persistence is observed by creating/reading a record through a public product operation once that operation exists; do not replace it with the staged adapter's `/api/v1/runtime/sentinel` endpoint or direct SQL as the sole oracle. Attachment-byte preservation is deferred until a real attachment surface exists. Do not attribute unspecified readiness response details (other than 13.1.3) to the customer specification.

## Final-suite membership

`FND02-RT-01..04`, `FND02-API-01..02`, `FND02-NEG-01..02`, and `FND02-REG-01` compose into `FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`, and `FIN-04-OPS-REGRESSION`. Seed/reset/idempotency behavior is mapped to OPS-01. The complete 13.3.2 resource list is rechecked after its product nodes introduce each resource.
