# C311-REF-FND-05 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| FND05-VOC-01 | In every available supported surface, the same entity uses consistent date/status/participant/source vocabulary, and controlled values match table 15.1.1-A. | Contradictory labels/values, or generated code passes while rendered/exported product values are wrong. |
| FND05-LOC-01 | Required public languages can be selected; default/fallback is English; missing translation renders approved English rather than key/foreign environment text. | Language selection unavailable, raw key/empty text appears, or another tenant/environment content leaks. |
| FND05-LOC-02 | Required help keys resolve at their listed surface to published initial English/localized content with safe fallback; contextual interaction retains work per applicable UI clauses. | Required key missing/wrong surface/wrong content, raw key/unsafe fallback, or opening help destroys current input. |
| FND05-ASSET-01 | Required font catalog options are available through the delivered application. | A required catalog font is unavailable or only a source marker claims it exists. |
| FND05-REG-01 | Locale and contextual-help behavior continue to work after downstream nodes. | Regression in supported locale, fallback, or isolation. |

## Negative cases, boundaries, and permitted variation

- Generated-file determinism, shared library structure, compiler, and static bundler are `AUTHOR-DERIVED` in this source and excluded from requirement score.
- API-only fixture route responses do not prove visible user behavior. Use a real browser for visible translations/help once present.
- If the relevant UI is not introduced in this node, record the scenario as deferred and retest in the owning UI node and final suite; do not mark it passed from an adapter.
- Font family catalog is source-backed; font packaging and CSS implementation are not fixed.

## Final suite IDs

`FIN-02-GENERATED-CONTRACTS`, `FIN-04-UI-REGRESSION`, `FIN-04-CROSS-SURFACE-VOCAB`, `Seed and vocabulary`, `Reports, exports, audit and privacy`, `Customer-system integrations`.
