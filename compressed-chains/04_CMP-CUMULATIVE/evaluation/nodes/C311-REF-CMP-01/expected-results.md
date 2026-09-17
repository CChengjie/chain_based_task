# C311-REF-CMP-01 expected results

## Oracles

| Scenario | Pass | Fail |
|---|---|---|
| CMP01-BEH-01 | Constituent schema, validation, category, language, contact multiplicity, and opt-out follow Table 9.1.1-A and its associated clauses. | A valid source-compliant value is rejected, invalid value is accepted, or stable identity/required behavior differs. |
| CMP01-BEH-02 | Request fields, values, timestamps, request-number/status semantics, channel, and origin conform to Table 9.2.1-A and Chapter 10. | Required fields/rules are missing, wrong origin default is used, or stable ID/number rules fail. |
| CMP01-BEH-03 | Category vocabulary and lifecycle follow 7.8.5; one primary active category is maintained. | In-use category is removed/deactivated before contacts are reassigned or unauthorized category changes succeed. |
| CMP01-BEH-04 | Admin can define supported custom fields; type, required/default/active/validation and choice vocabulary behave as specified. | A specified type/property cannot be configured or invalid values are accepted. |
| CMP01-BEH-05 | Active fields appear in each authorized form, search, detail, report, CSV, and data-export surface. | Any required surface omits an active field/value or leaks it beyond authorization. |
| CMP01-BEH-06 | Changing/deactivating a field preserves previously stored values and audit history. | Historical value/audit is lost or audit is editable. |
| CMP01-BEH-07 | The server rejects unauthorized/unauthenticated attempts with source-defined outcomes and unchanged state. | UI hiding is the only barrier, denial mutates state, or data crosses role/scope. |

## Negative cases and boundaries

- The stage mapping of data schema and custom-field behaviors to CMP-01 is author-derived; do not imply that the source requires Corteza namespace/module architecture.
- The final matrix must cover all eight custom-field types and all surfaces named in 9.6.4; a representative TEXT test is not full acceptance.
- Exact custom-field editor labels, widget types, underlying namespace/module names, storage schema, and internal APIs are not specified and must not be scored.
- Where a source clause defines an outcome but not a route or control, use the required UI/API surface without freezing undocumented labels or paths. Record any genuinely blocking missing interface as a source gap.

## Permitted variation

Field storage, validation library, schema object model, and admin editor layout may vary. Source-defined fields, values, validation, persistence, projection, and authorization may not.

## Final suite IDs

`FIN-04-DOMAIN-SCHEMA`, `FIN-04-CATEGORY-LIFECYCLE`, `FIN-04-CUSTOM-FIELDS`, `FIN-04-AUDIT`.
