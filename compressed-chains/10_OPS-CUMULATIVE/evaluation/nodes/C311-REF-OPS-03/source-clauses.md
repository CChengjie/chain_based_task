# OPS-03 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.1.3 | Seeded baseline organizations/users/roles/constituents/requests/workflow definitions/audit records remain addressable after migrations. | INHERITED from FND-04; verify addressability here without awarding a second feature score. |
| 3.2.2-3.2.3 | Continue using baseline persisted records/auth/permissions; migrations are repeatable and preserve record set/IDs. | DELTA for migration/repeatability; the preserved domain/auth behaviors remain attributed to their introducing nodes. |
| 3.3.1 | Baseline launch works against both clean and already-migrated databases. | DELTA for the documented migration/startup path. |
| 3.3.2-3.3.6 | Seeded sign-in/out, constituent/request find/open/create/update, attachment/history/ownership/departments/stable IDs, unchanged API-client auth/permissions, and department/district boundaries remain. | INHERITED regression from the owning baseline/auth/data nodes; verify on migrated state, do not rescore each preserved capability. |
| 13.1.4 | Required migrations run automatically or as documented non-interactive startup. | DELTA. |
| 15.2.3 | Public seed's next request number in 2026 is fixed. | INHERITED seed invariant; verify it is not reset/corrupted by upgrade. |
| 14.2.1-14.2.2 | Evaluator may launch clean baseline, migrate existing DB, restart/repeat startup, and test cross-department/district actors. | INHERITED acceptance surface. |

Migration framework choice, table layout, SQL sequence, or version numbering is not a customer behavior oracle.
