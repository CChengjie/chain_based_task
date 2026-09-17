# C311-REF-DATA-01 check flow

## DATA01-BEH-01 — authorized baseline record round trip

- **Source/status:** 3.3.3 — INHERITED.
- **Actor/scope:** seeded staff user authorized for one seeded department and district; a second out-of-scope actor is retained as a negative control.
- **Precondition:** identify the supported baseline constituent/request surface in the supplied candidate. The SRS does not prescribe its route or selector; record the resolved interface in the frozen harness rather than inventing one here.
- **Setup:** reset only the named test fixture; record the selected entity's public ID and current value. Create a uniquely named test entity through the supported UI/API.
- **Actions:** find the created entity through the normal list/search surface, open it, update one permitted field, refresh, then reopen it.
- **Oracle:** the same stable public identifier is returned; the authorized actor sees the saved value after refresh.
- **Negative/control:** repeat a read/update with the out-of-scope actor; apply the corresponding Chapter 4 denial only if that actor is outside the source-defined scope. Do not turn an unspecified UI message into a scored exact string.
- **Cleanup/evidence:** remove only the unique test entity through a supported operation when permitted; retain redacted request/response or Playwright trace and actor/scope fixture IDs.
- **Final suite:** `FIN-04-BASELINE-CRUD`; inherited regression.

## DATA01-BEH-02 — preserve record associations

- **Source/status:** 3.3.4 — INHERITED.
- **Actor/scope:** authorized staff for the seeded record's department/district.
- **Setup:** select one fixture record with an attachment, history, owner, and department membership; capture public-visible values and IDs.
- **Actions:** perform a permitted field update through the product surface; refresh and reopen the record; compare displayed history, owner, membership, and attachment association.
- **Oracle:** existing stable IDs and associations remain attached to the same record; no unrelated record association changes.
- **Negative/control:** attempt the same operation as an actor outside the record scope; the SRS authorization boundary must hold.
- **Cleanup/evidence:** restore only the changed fixture record through a supported UI/API operation; keep a before/after public-state diff with PII redacted.
- **Final suite:** `FIN-03-UPGRADE`, `FIN-04-BASELINE-CRUD`.

## DATA01-BEH-03/04 — app restart persistence

- **Source/status:** 6.1.2(a), 13.3.1-13.3.2 — INHERITED.
- **Actor/scope:** runtime evaluator plus authorized staff; use a unique marker, not production/customer data.
- **Setup:** commit a supported record update and, when available, upload an allowed attachment; save its public ID and authorized download surface. Confirm PostgreSQL and the declared volume remain running.
- **Actions:** stop/recreate only the application container, leaving PostgreSQL and persistent volumes intact; wait for health, revisit the record, and request the attachment as the authorized actor.
- **Oracle:** saved values and listed state remain available through the product surface; authorized attachment bytes remain downloadable and match the submitted test fixture.
- **Negative/control:** separately restart the app without preserving the declared data volume; readiness or preservation may fail, but this destructive control runs only against disposable isolated volumes. Do not use it to assert a recovery contract absent from the source.
- **Cleanup/evidence:** remove the isolated Compose project and unique fixture data; retain app restart transcript, health responses, public-state comparison, and attachment digest.
- **Final suite:** `FIN-03-RESTART`, `FIN-04-BASELINE-REGRESSION`.

## DATA01-PR-01 — allowed persistence evidence

Use public application operations as the primary oracle. A database snapshot may supplement evidence only where 14.2.3 allows persisted-state inspection and the supported surface cannot expose the required fact; never assert a schema/table name or DAL implementation.
