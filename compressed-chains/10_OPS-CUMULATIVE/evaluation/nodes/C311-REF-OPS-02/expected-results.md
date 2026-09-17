# OPS-02 Expected Results

| State | Expected after app-only restart |
| --- | --- |
| Account | Same account identity and required authentication/session behavior remain available through supported product operations. |
| Request/draft | Same stable identifier and authorized visible values; no duplicate or lost record. |
| Workflow definition | Same saved definition and source-required active/configuration state remain available. |
| Audit entry | Same required actor/action/time/domain association remains observable. |
| File metadata and uploaded bytes | Metadata remains associated with the same record; authorized download yields the original bytes and unauthorized download remains denied. |
| Integration recovery state | Source-defined pending/recovery state remains observable; resumption does not duplicate required side effects. |

Failure is any lost/changed state, broken relationship, altered permission outcome, or duplicate external side effect. A generic sentinel alone is not evidence for the full list in §13.3.2. Backup format, RPO, and disaster recovery are excluded absent an additional source.

At an incremental snapshot, a not-yet-introduced state type is `DEFERRED` to its owning node, never N/A or pass. Final reference acceptance requires evidence for every §13.3.2 type.
