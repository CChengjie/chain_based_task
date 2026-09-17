# C311-REF-DATA-01 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA01-BEH-01 | Authorized staff can find, open, create, and update the baseline record through its supplied supported surface; refresh returns the saved state. | An authorized operation is lost, changes the stable ID, or cannot be found/opened through the established surface. |
| DATA01-BEH-02 | Existing attachment, history, owner, department membership, and stable identifier remain associated with the same record. | Any association disappears, moves to another record, or is exposed to an actor outside the authorized scope. |
| DATA01-BEH-03 | A committed supported change is still visible after restarting only the application container while retaining PostgreSQL and its volume. | The saved change is lost, duplicated, or attached to a different record. |
| DATA01-BEH-04 | An authorized user can still retrieve the same uploaded test bytes after the application restart. | Metadata remains but bytes are unavailable/corrupt, or an unauthorized actor can retrieve them. |

## Negative cases and boundaries

- Run the out-of-scope actor as a separate authorization control; use the source-defined result and do not substitute a UI-only hidden button for server enforcement.
- A failed update must not be counted as a source violation unless the attempted action was authorized and valid under the established baseline interface.
- No pass/fail assertion may inspect DAL code, driver names, schema/table names, internal record-value types, or source hashes.
- If a baseline route or operation cannot be identified from the supplied candidate, mark the scenario `BLOCKED: interface discovery required`; do not mint a route.
- `NO DIRECT SOURCE CLAUSE` applies to DAL design; successful persistence checks do not prove a specific DAL design is required.

## Permitted variation

Database schema, connection-pool/driver choice, model representation, storage keys, and migration strategy may vary. The user-visible/persisted outcomes and access boundaries stated by the source may not.

## Final suite IDs

`FIN-03-UPGRADE`, `FIN-03-RESTART`, `FIN-04-BASELINE-CRUD`, `FIN-04-BASELINE-REGRESSION`.
