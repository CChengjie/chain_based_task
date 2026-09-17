# C311-REF-DATA-04 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| DATA04-BEH-01 | ICS includes required fields and times; repeated UID updates the same reminder; exported reminder reflects the latest event. | Duplicate reminder appears for an existing UID or required fields/times are lost. |
| DATA04-BEH-02 | Cancellation for known UID marks reminder cancelled; unknown UID is ignored and reported in import summary. | Known reminder remains active or unknown event creates a reminder. |
| DATA04-BEH-03 | Contact export includes required columns and only verified, opted-in, in-scope addresses; file satisfies source CSV format. | Unverified/opted-out/out-of-scope contact leaks, required column absent, or CSV byte rules fail. |
| DATA04-BEH-04 | Minimum reports and source-required operations are available; selected filters/group/sort and role scope affect results; empty output retains filter context; CSV format is valid. | A required report/field/operation is absent, scope is exceeded, filters are ignored, or CSV is malformed. |
| DATA04-BEH-05 | Authenticated API export observes scope, filters, page-size/token behavior, stable per-page order, required fields, and exact source error/rate-limit outcomes. | Any specified API result differs, including leakage or missing active custom fields. |
| DATA04-PR-01 | Clean seed supplies Appendix 15.2 once; rerunning preserves one copy and stable IDs. | Duplicate seed rows or changed stable identifiers occur on rerun. |

## Negative cases and boundaries

- Calendar automation remains blocked until the specified calendar-exchange interface is included; do not invent a URL, UI label, or payload schema.
- Envoy, generic import/export formats, CLI verbs/options, and internal provisioning mechanisms have `NO DIRECT SOURCE CLAUSE`; no customer score.
- A required CSV export does not imply CSV import. An API JSON contract does not imply a specific generated client library.
- Use fixture datasets only; exports and evidence must exclude unrelated PII/secrets. Never commit downloaded resident data.
- For fixture seed checks, compare user-visible records and stable IDs; SQL may supplement only if public surfaces cannot expose required persistence and 14.2.3 applies.

## Permitted variation

Internal codecs, report engine, data transport, seed implementation, and export-generation library may vary. Source-defined file formats, record filtering, API outcomes, and idempotent seed behavior may not.

## Final suite IDs

`FIN-03-CLEAN-SEED`, `FIN-04-REPEAT-SEED`, `FIN-04-ICS-ROUNDTRIP`, `FIN-04-CONTACT-EXPORT`, `FIN-04-REPORT-EXPORT`, `FIN-04-EXPORT-API`.
