# C311-REF-FND-02 check flow

## FND02-RT-01/02 — clean container start and declared dependencies

- **Source/status:** 6.1.1, 6.1.2(a)-(b), 13.1.1, 13.5.1-13.5.2 — DELTA.
- **Actor/seed:** independent runtime evaluator; empty PostgreSQL and storage volumes; pinned candidate and local deterministic fixtures.
- **Setup:** allocate unique Compose project, ports and named volumes; disable public egress; record the configured dependency endpoints without exposing secret values.
- **Actions:** from repository root execute `docker compose up --build -d`; wait up to the declared evaluation bound for app, PostgreSQL, and required local fixtures. Observe declared dependency availability via runtime service health and public readiness operation.
- **External oracle:** app and required dependencies become usable; application data uses provided PostgreSQL and declared persistent storage. Container topology itself is a runtime assertion, supplemented by externally visible persistence in FND02-API-02.
- **Negative/control:** withhold one required dependency in a separate run. Readiness cannot claim the required database/migration is usable when it is not (13.1.3); do not invent a specific response body outside its clause.
- **Side effects:** isolated image/cache/container/network/volume creation only.
- **Cleanup:** stop and remove only the unique project and volumes; retain redacted logs and health evidence.
- **Final suite:** `FIN-03-CLEAN-START`.

## FND02-API-01 / FND02-RT-03 — base URL, readiness and migration

- **Source/status:** 13.1.2-13.1.4 — DELTA.
- **Actor/seed:** runtime evaluator; clean empty database and then a separate pre-existing migrated database fixture.
- **Setup/actions:** launch with declared `APP_BASE_URL`; request the public application base URL and `/healthz` using `APIRequestContext`. In the failure control, make the required DB/migration dependency unavailable. In the migration case, run the documented non-interactive startup/migration path.
- **External oracle:** base URL is reachable. `/healthz` is HTTP 200 JSON with `status=ok` and `database=ok` only when dependencies and required migrations are usable; otherwise it returns non-200. Migration succeeds without an interactive prompt.
- **Negative/control:** unavailable DB/migration must not produce the ready result. Restore dependency and verify health recovers.
- **Side effects:** clean run may create schema; migration fixture is a disposable copy, not the user's development database.
- **Cleanup:** destroy only isolated project and disposable DB copy.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`.

## FND02-RT-04 / FND02-NEG-02 — configuration application and safe failure

- **Source/status:** 13.2.1-13.2.3 — DELTA.
- **Actor/seed:** deployment evaluator; declared configuration fixture with non-production dummy secrets.
- **Setup/actions:** launch with valid public config values and verify dependent fixture operation is directed to the local fixture; repeat in separate isolated runs with one required value absent and one malformed value.
- **External oracle:** valid settings are applied; a missing/invalid required setting prevents readiness and produces a diagnostic. Fixture host, port, token and secrets are sourced from supplied runtime configuration and are not returned to a public response/log.
- **Negative/control:** malformed values cannot silently fall back to a public endpoint or claim successful fixture interaction.
- **Side effects:** local fixture request log only; assert no public network access.
- **Cleanup:** reset fixture and remove isolated volumes/project; scrub dummy values from retained evidence.
- **Final suite:** `FIN-03-CLEAN-START`, `FIN-04-PRIVACY-REGRESSION`.

## FND02-API-02 — persistence across refresh and app-only restart

- **Source/status:** 13.3.1-13.3.2, 3.4.2 — DELTA; list-specific resource checks are repeated when each domain resource is introduced.
- **Actor/seed:** an authenticated actor authorized to create the selected resource; deterministic marker unique to this run.
- **Setup:** use a real public product operation and supported read surface; record the returned stable public identifier and non-sensitive value.
- **Actions:** read again after browser refresh, then restart only the application container while retaining database/persistent volumes; wait for health and read the same record again.
- **External oracle:** same identifier and saved value remain available. For final suite, repeat for accounts, requests, drafts, workflows, audits, file metadata and integration recovery state after those surfaces exist. An arbitrary adapter sentinel is not a substitute.
- **Negative/control:** restart with app-only recreation; control run that intentionally removes the volume is not scored as expected persistence.
- **Side effects:** one disposable domain record; no real personal data.
- **Cleanup:** delete via supported public operation when permitted, then remove only isolated runtime volumes.
- **Final suite:** `FIN-03-MIGRATE-RESTART`, `FIN-04-OPS-REGRESSION`.

## FND02-REG-01 — baseline restart/migration regression

- **Source/status:** 14.2.1 and applicable 3.3.1-3.3.6 — INHERITED only when those baseline behaviors are present in the actual task snapshot; otherwise mark deferred.
- **Actor/seed:** baseline fixture operator and authorized seeded employee; exact records come from the fixed task manifest, not invented IDs.
- **Actions/oracle:** migrate the supplied baseline DB, restart app, and repeat startup; compare the public operations and stable baseline identifiers defined by the manifest.
- **Negative/control:** do not infer that staged runtime adapter seed data represents baseline Corteza records.
- **Side effects/cleanup:** operate only on disposable copy; restore/reset copy after run.
- **Final suite:** `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`.
