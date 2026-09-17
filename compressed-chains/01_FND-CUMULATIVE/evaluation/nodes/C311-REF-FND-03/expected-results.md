# C311-REF-FND-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| FND03-RT-01 / API-01 | Valid required config and dependencies permit readiness; missing/invalid required values prevent readiness with a diagnostic; `/healthz` follows the exact 13.1.3 readiness contract. | Readiness is asserted with required dependency/config unavailable, valid configuration is ignored, or malformed values silently select an undeclared public dependency. |
| FND03-SEC-01 / NEG-01 | Unique dummy secret remains server-side and does not appear in public response. | Secret marker appears in response or user-visible diagnostics. |
| FND03-OBS-01 | Public operation result plus relevant domain/fixture side effect satisfies the underlying source clause. | HTTP success without required state/side effect; source/log string alone used as proof. |
| FND03-REG-01 | Unchanged baseline endpoints preserve manifest-defined authentication and permission outcomes. | Any baseline outcome changes, or test invents routes and calls them baseline. |

## Explicit author-derived exclusions

No customer requirement is established for a metrics endpoint/name, structured log field schema, request-ID header/value, typed-error enumeration, or exact config error text. These may be useful operational choices but are `AUTHOR-DERIVED`; they receive no original-spec coverage credit unless explicitly added to the benchmark contract through governance.

## UI status and variation

UI Playwright is `N/A`. The runtime language, log stack, metrics stack, error serialization internals, and config validator implementation may vary. The tested contract is external readiness, configuration application, secret boundary, and any underlying operation's source-defined result.

## Final suite IDs

`FIN-03-CLEAN-START`, `FIN-04-BASELINE-REGRESSION`, `FIN-04-OPS-REGRESSION`, `FIN-04-PRIVACY-REGRESSION`.
