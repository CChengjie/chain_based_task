# Section 13 publication calibration

The final probe was executed against the normal reference and 13 separate, temporary product faults. Each variant used its own Docker project, PostgreSQL volume and network. All owned resources were removed by the calibration runner. B and the real reference tree were not changed.

- Probe: `runtime/publication_matrix.py`
- Probe SHA-256: `0a4393ff36176d7a6389bdd90a577f610ef6e102de3b991f99b19f1703531937`
- Product module: `cmd/app/sys_content.go`
- Original module SHA-256: `bda7bf2db38c91dc784814b4235991c0f716bce4f2d253fafec6c740ed238783`
- Positive initial observations: 177/177 PASS
- Positive lifecycle observations: 3085/3085 PASS

| Variant | Result | Explicit failed checks |
| --- | --- | --- |
| positive | PASS | 0 |
| patch-publishes-draft | DETECTED | 27 |
| publish-keeps-version | DETECTED | 70 |
| rollback-keeps-latest | DETECTED | 28 |
| accepts-stale-version | DETECTED | 789 |
| publish-ignores-draft | DETECTED | 2 |
| preview-invalid-representation | DETECTED | 140 |
| accepts-missing-version | DETECTED | 330 |
| accepts-unsupported-font | DETECTED | 1 |
| rollback-without-history-succeeds | DETECTED | 14 |
| publication-discards-history | DETECTED | 70 |
| history-wrong-publisher | DETECTED | 14 |
| rollback-keeps-version | DETECTED | 14 |
| preview-publishes-draft | DETECTED | 28 |

The matrix exercises all 14 records: branding, five content records and eight help records. It observes live record versions, two publication cycles, previews, rollback, no-history rejection, history actor/version/timestamp, every If-Match error form, three fonts, language/fallback states, and non-administrator denial. The final fallback scenario explicitly reads the post-PATCH version, publishes successfully, and confirms the missing translations exist in the published state before checking fallback.

`tools/certify_publication.py` may assemble six Contract certifications only after every current legacy assertion also passes. It binds actual receipts and raw observations by hash and selects the core fault associated with each observable. It does not change coverage directly. Parent projection generation remains responsible for dependency closure.

Permitted representation checks use flat or nested translations, string/text/body fields, semantic brand spellings, and history wrappers. Unit regressions include nested alternate representations and a compliant implementation whose PATCH increments record metadata version. Unknown layouts are explicit probe gaps. These adapter checks are not a second full product implementation.

Earlier evidence directories are retained. They exposed a fallback setup issue in metadata-version implementations; this final receipt is the complete refreshed run after that evaluator fix. No whole-work-order or whole-Section-13 conformance follows from the six certifiable publication Contracts alone.

Subsequent semantic review withholds SYS-PUBLICATION-HISTORY: versions, ordering, publisher and timestamp syntax are observed, but no operation-time bound rejects a constant ancient valid publication timestamp. Its wrong-publisher mutant remains useful partial evidence. The certifier excludes this Contract until the timing gap is closed.
