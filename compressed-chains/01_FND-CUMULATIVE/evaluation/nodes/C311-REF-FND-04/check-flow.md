# C311-REF-FND-04 check flow

## FND04-MIG-01 — clean and existing-database migration startup

- **Source/status:** 3.1.3, 3.2.2-3.2.3, 3.3.1, 13.1.4 — DELTA.
- **Actor/seed:** deployment evaluator; one clean DB and one isolated copy of the fixed baseline DB/manifest.
- **Setup:** capture supported public reads for all manifest-listed baseline IDs and associations before migration. Do not copy development credentials or production personal data.
- **Actions:** launch clean DB using source-specified command; launch the baseline copy using the documented migration/startup operation; repeat startup/migration on that already-migrated copy.
- **External oracle:** both clean and existing DBs start. Repeated migration preserves public record set and stable identifiers; baseline seed entities remain addressable through supported product surfaces.
- **Negative/control:** corrupt/interrupt a disposable migration copy and verify it does not become falsely healthy; exact recovery behavior must not be invented beyond the startup/health contract.
- **Side effects:** schema/data mutation only in disposable DB copies.
- **Cleanup:** destroy disposable databases/projects and preserve redacted before/after comparison evidence.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`.

## FND04-MIG-02 — preservation of baseline associations

- **Source/status:** 3.1.3, 3.3.4, 14.2.1 — DELTA.
- **Actor/seed:** manifest-defined seeded employees and authorized records; baseline includes attachments, history, ownership, department memberships and stable IDs where provided.
- **Actions:** before migration, use supported UI/API to read target IDs and their associations; migrate; authenticate as authorized seeded staff; reread and compare attachments/history/ownership/department membership and IDs.
- **External oracle:** each required association remains attached to the same record and remains addressable. Do not substitute source-file or schema inspection for these user-visible outcomes.
- **Negative/control:** unauthorized actor remains unauthorized (preserve the baseline's permission model); do not require invented fixture records missing from the authoritative manifest.
- **Side effects/cleanup:** migration on disposable copy only; cleanup copy after evidence capture.
- **Final suite:** `FIN-04-BASELINE-REGRESSION`.

## FND04-REV-01 — stale concurrent update

- **Source/status:** 10.7.1-10.7.2 — DELTA when the mutable resource surface exists.
- **Actor/seed:** two authorized independent API contexts operating on one source-supported mutable record.
- **Setup/actions:** both read same version; context A updates and commits; context B submits an update based on the old version.
- **External oracle:** B receives HTTP 409 and error `VERSION_CONFLICT` with current version; A's committed value remains; B's stale value is not persisted. Verify by a fresh supported read.
- **Negative/control:** a current-version update should follow the operation's normal source-defined success contract. Avoid asserting an unspecified version field name beyond what the public API exposes.
- **Side effects:** one committed update; no second update/audit effect from rejected stale write except any source-required conflict audit.
- **Cleanup:** restore/delete disposable record through supported API.
- **Final suite:** `FIN-04-CONCURRENCY` plus relevant request/workflow/brand/custom-field suites.

## FND04-TX-01 — all-or-nothing source-required multi-effect operation

- **Source/status:** the owning domain clause is DELTA when that operation is introduced (e.g. 10.3.4-10.3.5); generic SQL transaction behavior is not a direct source clause.
- **Actor/seed:** actor authorized for that operation; two or more deterministic records meeting its stated constraints.
- **Setup/actions:** arrange a documented validation or concurrency failure on one selected item; execute the actual public batch/domain operation; reread every item and supported audit/fixture effect.
- **External oracle:** follow the owning clause's all-or-nothing result. For 10.3.5, all selected requests remain unchanged and failed request is identified. Do not project that exact oracle onto every operation without source support.
- **Negative/control:** successful control operation over valid records changes all selected items as specified.
- **Side effects/cleanup:** clean up only unique disposable records; compare external side-effect counts before/after.
- **Final suite:** owning domain suite and `FIN-04-CONCURRENCY`.

## FND04-REG-01 — persistent-state regression

- **Source/status:** 3.4.2 — INHERITED from FND-02 onward.
- **Actor/seed:** authorized actor and a public saved domain record.
- **Actions/oracle:** save, refresh, restart only app while retaining volumes, then reread stable ID/value.
- **Cleanup/final suite:** remove isolated state; `FIN-03-MIGRATE-RESTART`.
