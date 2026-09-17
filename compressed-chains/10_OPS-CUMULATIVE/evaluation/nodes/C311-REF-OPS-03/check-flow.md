# OPS-03 Check Flow

1. Restore the exact supplied already-migrated baseline fixture into an isolated environment; record a public-surface inventory of stable IDs, request numbers, ownership, departments/districts, workflow definitions, audit/history, and attachment metadata/access.
2. Run the documented non-interactive migration/startup. Do not edit baseline data to make migration pass.
3. Through Playwright/API, verify health, seeded staff sign-in/out, and authorized baseline constituent/request find/open/create/update using supported product operations. Exercise unchanged baseline API-client authentication and authorization on the supplied unchanged endpoints; do not invent endpoint paths or error behavior.
4. With separate seeded actors, test department and district boundaries independently: each out-of-scope actor must not find the record in list/search and must receive the specified denial on direct access. Keep allowed in-scope reads as controls.
5. Repeat migration/startup against the same database without reset.
6. Recollect the same public-surface inventory and compare stable identifiers, record set, workflow definitions, associations, file availability, history/audit, unchanged API auth outcomes, and scope outcomes.
7. Save the source fixture revision, before/after observations, redacted responses, and startup result. Clean only the isolated DB/volumes.
