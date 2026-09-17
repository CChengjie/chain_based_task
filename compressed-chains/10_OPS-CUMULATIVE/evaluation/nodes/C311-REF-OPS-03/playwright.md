# OPS-03 Playwright Specification

## Observation mode

Migration execution is runtime-level, not a browser flow. Playwright covers before/after product behavior using the supplied pre-migration database and supported UI/API surfaces.

## Scenarios

- **OPS03-PW-01 Existing staff CRUD/API continuity:** Source/status `3.3.2-3.3.3`, `3.3.5`, inherited behavior on migrated baseline. Before and after migration, seeded staff signs in/out; authorized staff finds/opens/creates/updates baseline constituent and request records; supplied existing API client retains authentication/permission behavior on unchanged endpoints. Use only supplied/documented operations.
- **OPS03-PW-02 Stable historical records:** Source/status `3.1.3`, `3.3.4`, inherited. Compare public IDs, request number, department/district, owner, workflow definitions, attachment metadata/availability, history, and audit before/after migration.
- **OPS03-PW-03 Independent scope boundaries:** Source/status `3.3.6`, inherited. Use separate actors/data for department and district; for each, list/search omits out-of-scope record and direct address returns specified denial; include in-scope control.
- **OPS03-PW-04 Repeated migration:** Source/status `3.2.3`, `3.3.1`, DELTA for migration. After migrated startup, rerun documented migration/startup and repeat counts/IDs/relationships and allowed workflows.
