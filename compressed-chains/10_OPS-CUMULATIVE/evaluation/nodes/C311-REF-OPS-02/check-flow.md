# OPS-02 Check Flow

1. Start from a known seeded run with PostgreSQL and persistent volumes identified by the isolated project name.
2. Through supported public product workflows, establish each §13.3.2 state type that has been introduced: account, request, draft, workflow definition, audit entry, file metadata plus uploaded bytes, and integration recovery state. Use only permitted operations and record public IDs. For a type not yet introduced at this snapshot, mark it `DEFERRED` with its introducing node; do not mark it N/A or passed.
3. Capture authorized UI/API reads for every established type, attachment metadata and downloaded-byte digest, and relevant fixture state before restart.
4. Restart only the application container. Do not remove/recreate PostgreSQL or its volume.
5. Wait for the specified health readiness, then repeat the same authorized reads and one denied read.
6. Compare IDs, values, relationships, workflow definition, history/audit, file metadata and bytes, integration recovery state, fixture state, and permission results.
7. Require all §13.3.2 state types by final assembly; carry deferred items forward to the final-suite ledger and do not count them as passes.
8. Stop and remove only this isolated test project.
