# C311-REF-FND-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| FND04-MIG-01 | Clean and pre-existing baseline databases start; migrations are non-interactive and repeatable; repeated migration preserves record set/stable public IDs. | Startup fails on a supported state, repeated migration duplicates/removes/rekeys records, or migration requires undocumented manual action. |
| FND04-MIG-02 | Manifest-backed seed records, attachment/history/owner/department associations and stable IDs remain publicly addressable after migration. | Any specified record/association is lost, changed, or inaccessible to its authorized actor. |
| FND04-REV-01 | Stale version yields 409 `VERSION_CONFLICT`, reports current version, preserves first commit, and does not apply stale value. | Stale value overwrites current state, wrong source-specified error, or no current-version information. |
| FND04-TX-01 | The actual source-governed operation has the exact atomic outcome in its own clause; no unrelated partial side effect occurs. | Selected domain records partially mutate when the source requires all-or-nothing, or external fixture receives duplicate/unapproved effects. |
| FND04-REG-01 | Persisted record remains stable after refresh and app-only restart. | State disappears or changes while declared storage is retained. |

## Exclusions and permitted variation

- SQL store interfaces, migration table layout, transaction library, generic transaction endpoints, and test DB APIs are implementation choices. No source-requirement points attach to them.
- SQL snapshots may supplement public reads to establish exact record cardinality when no public read operation exists; schema shape is not an oracle.
- No UI Playwright assertion is claimed for migration primitives. Domain update journeys are covered where the related feature/UI is introduced.
- `FND04-AD-01` checks are author-derived and excluded from customer score.

## Final suite IDs

`FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`, `FIN-04-CONCURRENCY`, plus domain suites that own each multi-effect operation.
