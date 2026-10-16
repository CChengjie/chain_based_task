# SYS bridge false-positive correction

The integrated quick run at
`../integrated-quick-20261014T165619/20261014085644-70468-244791523-candidate`
failed four service cases for evaluator assumptions outside the work order.

- `SYS-PUBLIC-CONTENT-LANGUAGE`: PATCH legitimately retained an earlier VI value.
  The fallback fixture now clears VI explicitly, reads back the draft, publishes,
  and verifies the stored publication before testing the language fallback.
- `SYS-AUDIT-SHAPE-PAGINATION`: system provisioning events have no identified actor
  or causing HTTP request. The fixture now creates 52 actual publications (15.1(f)),
  rather than assuming draft changes are audited. Every observed publication must
  have exactly one audit event with its actual request ID and caller identity.
  Filter probes select that known event; bootstrap events need no invented actor
  or request ID.
- `SYS-AUDIT-PUBLICATION-EVIDENCE` and `SYS-EXPORT-AUDIT-EVIDENCE`: the API may expose
  changed values as `before`/`after` or `before_values`/`after_values`. The fixed
  probe reads supported dictionary/JSON-object forms and checks actual values,
  counts, filters, actor and request causality. Unknown, malformed or conflicting
  forms raise an explicit `infra_error`/`probe_error`; they cannot pass as `{}`.
  The same alias correction applies to identifier-change audit observation.
  CSV header names remain exactly those required by the annex.

Related publication mutations do not have a prescribed success status or response
body in 13.6–13.21. The shared publication helper and affected cases accept 2xx and
then use the formal GET representation to verify actual state and version changes.
The explicit 200 requirements for administration reads and previews remain intact,
as do the fixed 428/409/422 rejection rules.

Validation in the isolated review copy:

- Initial regressions failed for all four confirmed false positives (`before.log`).
- 14 case regressions pass, including permitted 201/202/empty-body 204 writes,
  bootstrap/no-draft-audit behavior, all supported audit forms, and negative
  fallback/correlation/missing-event/changed-value/count/filter/state-change cases.
- Seven audit-family regressions and six existing bridge HTTP/classification
  regressions pass.
- Shared runtime hashes were unchanged while this patch was prepared. Parent
  authorized integration afterward; `proposed-fix.patch` and `proposed/` preserve
  the reviewed version. No B or work-order file was modified.

These models validate evaluator behavior; they do not certify the product or
replace a new integrated candidate evaluation.
