# FIN-03 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.2.3-3.4.2 | Repeatable migration, baseline records preserved, server-saved updates persist with retained DB/volume. | INHERITED final deployment gate. |
| 6.1.1-6.1.2 | Containerized runtime, PostgreSQL state, declared dependencies. | INHERITED. |
| 13.1.1-13.1.4 | Clean documented Compose launch, reachable app, readiness, migrations. | INHERITED. |
| 13.2.1-13.2.3 | Required configuration inputs are applied and diagnostics fail readiness when invalid. | INHERITED. |
| 13.3.1-13.3.3 | Persistent volumes, app restart retention, exact-once/idempotent seed. | INHERITED. |
| 14.2.1-14.2.4 | Full regression launches clean/migrated DBs, restarts app, repeats startup, and observes product/fixture/persisted outcomes. | DELTA: assembled-tree integration. |

This node checks observable deployment and integration. Exact source-tree equality is not included.

