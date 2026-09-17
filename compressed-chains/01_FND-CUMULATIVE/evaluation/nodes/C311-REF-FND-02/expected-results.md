# C311-REF-FND-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| FND02-RT-01/02 | The source-specified Compose launch starts the app and required declared dependencies; application state is backed by supplied PostgreSQL and declared persistent storage. | Required dependency absent/unavailable, public dependency substituted, or app runtime cannot start. |
| FND02-API-01 / RT-03 | Configured base URL is reachable; `/healthz` has the exact 13.1.3 success contract only when DB and required migrations are usable, and is non-200 otherwise; migrations are applied without an interactive step. | Incorrect success body/status, false readiness, startup requires undocumented manual migration, or the app cannot recover after dependency restoration. |
| FND02-RT-04 / NEG-02 | Supplied config is applied; missing/invalid required settings prevent readiness with a diagnostic and no secret exposure; fixture calls remain local. | Silent config fallback, readiness despite unusable required config, secret returned/logged, or public-network dependency. |
| FND02-API-02 | Publicly created server state survives refresh and app-only restart with identical stable public ID/value. | Lost or altered state, or a test-only sentinel is the only persistence evidence. |
| FND02-REG-01 | Only source-backed baseline records are exercised; migration/restart results satisfy manifest-backed 3.3 obligations. | Treating staged adapter fixtures as baseline evidence or breaking a required baseline behavior. |

## Negative cases, scope and permitted variation

- **UI Playwright:** N/A for this node. UI features enter later; all browser-visible state persistence is checked there and again in the final suite.
- **Direct SQL:** supplementary only where no supported public read surface exists and the spec requires exact persistence/cardinality. It cannot be the sole pass oracle.
- **Attachment bytes:** not a delta check until a real upload feature exists; 13.3.2 includes attachment-related resources for final regression.
- Any implementation language, container count, migration mechanism, or internal persistence adapter may vary if the externally specified outcomes hold.
- A generic endpoint returning `status=present` without a user-created product record does not prove 13.3.2.
- This node does not score source layout or a hard-coded build marker.

## Final suite IDs

`FIN-03-CLEAN-START`, `FIN-03-MIGRATE-RESTART`, `FIN-04-BASELINE-REGRESSION`, `FIN-04-OPS-REGRESSION`, `FIN-04-PRIVACY-REGRESSION`. Seed replay belongs to OPS-01.
