# C311-REF-FND-05 source clauses

## Increment

The node-plan adds shared client libraries, generated definitions, locale compilation, and static asset pipeline. Build/codegen mechanisms are not direct customer requirements. Source-backed behavior here is limited to shared vocabulary, localization/fallback, and relevant public asset behavior.

| Source ID | Applicability | Normative meaning | Behavior IDs |
|---|---|---|---|
| 5.3.1 | DELTA | Detail, search, reports, exports and integrations use consistent status/date/participant/source vocabulary. | FND05-VOC-01 |
| 6.7.1-6.7.3 | DELTA | Public portal supports English/Spanish/Vietnamese with English default/fallback; language choice and translation catalog behavior are specified. | FND05-LOC-01 |
| 7.13.2 | DELTA | Help content is admin-managed, versioned, localized through supplied catalog, and keyed per Appendix 15.4. | FND05-LOC-02 |
| 15.1.1 and referenced table 15.1.1-A rows | DELTA | Controlled vocabulary uses the listed values. | FND05-VOC-01 |
| 15.4.1 and referenced table 15.4.1-A rows | DELTA | Required help keys, surfaces and initial English content are provided. | FND05-LOC-02 |
| 7.1.2 | PREREQUISITE | Public font catalog includes System Sans, Inter, and Source Sans 3. | FND05-ASSET-01 |
| NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Shared library architecture, code generation tool, generated-file determinism, locale compile pipeline, static bundler, and asset marker are not direct requirements. | FND05-AD-01 |
| 6.7.3, 7.13.2 | INHERITED | Later translated public/help surfaces must preserve supported locale and safe English fallback. | FND05-REG-01 |

## Boundaries

Behavior should be verified through real public/staff surfaces once they exist, comparing visible translated terms and help contents. If this node has no UI yet, the locale/help API may be exercised through `APIRequestContext` only if it is a documented product API. No undocumented `/api/v1/locale/message` route is source-backed. Generated outputs and bundle compilation are runtime prerequisites, not proof that translations render correctly.

## Final-suite membership

`FND05-VOC-01`, `FND05-LOC-01..02`, `FND05-ASSET-01`, `FND05-REG-01` feed `FIN-02-GENERATED-CONTRACTS`, `FIN-04-UI-REGRESSION`, `FIN-04-CROSS-SURFACE-VOCAB`, and the named final families. `FND05-AD-01` is excluded from customer-requirement score.
