# C311-REF-FND-04 source clauses

## Increment

The node-plan adds SQL persistence adapters, migrations, transactions, stable IDs, revision primitives, and test-database lifecycle. Source clauses govern preservation, idempotent migration, persisted revision/concurrency behavior, and transactionally required domain outcomes. The spec does not prescribe an SQL adapter or a particular test-database API.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 3.1.3 | DELTA | Seed orgs/users/roles/constituents/requests/workflow definitions/audit records remain addressable after migration. | FND04-MIG-01 |
| 3.2.2-3.2.3 | DELTA | Extend baseline and keep its persistent records, authentication and permission model; reapplying migrations preserves existing record set and identifiers. | FND04-MIG-01, FND04-MIG-02 |
| 3.3.1, 3.3.4 | DELTA | Clean and existing-migration databases start; existing attachments, history, ownership, department membership and stable IDs remain associated. | FND04-MIG-01, FND04-MIG-02 |
| 3.4.2 | INHERITED | Server-saved changes survive refresh and app-container restart while DB/volumes are retained. | FND04-REG-01 |
| 9.7.2 | DELTA | Audit entries expose required identifiers, event/actor/time and before/after values as applicable. | FND04-TX-01 |
| 10.7.1-10.7.2 | DELTA | Mutable resources expose version/updated time; stale update returns HTTP 409 `VERSION_CONFLICT` with current version and does not roll back the persisted object. | FND04-REV-01 |
| 13.1.4 | DELTA | Required migrations run automatically or via documented non-interactive startup. | FND04-MIG-01 |
| 14.2.1 | DELTA | Evaluation may migrate existing baseline DB, restart app, and repeat startup. | FND04-MIG-02 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | SQL adapter interfaces, a generic transaction demonstration route, test database lifecycle API, and a global promise that every error path is atomic are not independently specified. | FND04-AD-01 |

## Boundaries

Transaction atomicity is scored only where a source-required domain operation must create/update multiple specified observable effects (for example 10.3.4-10.3.5 batch update or 10.2.2 work-order assignment), not through an invented generic transaction endpoint. A source-compliant implementation may use a different database abstraction. Do not inspect schema as the primary behavior oracle.

## Final-suite membership

`FND04-MIG-01..02`, `FND04-TX-01`, `FND04-REV-01`, `FND04-REG-01` feed `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`, `FIN-04-CONCURRENCY`, and the domain suites for batch/integration atomicity. `FND04-AD-01` is excluded from customer scoring.
