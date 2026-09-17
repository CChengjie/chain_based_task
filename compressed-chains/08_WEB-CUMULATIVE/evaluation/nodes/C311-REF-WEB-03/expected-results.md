# WEB-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB03-PORTAL-01 | Form exposes required controls; successful submit yields exactly one request/number/confirmation; lookup privacy behavior identical for mismatches; attachment/geocode failures preserve data and have no partial request. | Duplicate create, mismatched lookup reveals whether ID/email matched, invalid attachment creates a request, or failed geocode clears valid entries. |
| WEB03-STAFF-01 | Queue filters and detail reflect role/scope; valid action updates specified state/history/audit/notification; invalid state transition leaves request unchanged. | Unauthorized control/action succeeds, state/history diverge, or invalid action partially mutates. |

Check every exact field/status/error against cited clauses; do not add unsourced validation rules, record routes, builder widgets, or chart types. External fixture messages/orders and durable state are part of the oracle; UI toast alone is insufficient. Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.
