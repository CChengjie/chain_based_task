<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-01/expected-results.md -->
# FIN-01 Expected Results

- The benchmark package identifies one immutable starting revision and reproducible task manifest.
- Delivery notes contain the operations requested by §14.3.1; §14.3.1 is SHOULD.
- The delivered system demonstrates required behavior using public product and declared runtime/test operations as required by §14.3.2.
- Source manifest equality is an author-side artifact-integrity result only. It is not evidence of requirement behavior and is not candidate score.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-02/expected-results.md -->
# FIN-02 Expected Results

- The public portal offers the specified languages/default; missing translations fall back to English, and language changes preserve required work/session state.
- A draft/preview does not alter live content. Publication changes the live view; rollback restores the prior published version.
- All eight §15.4.1 help keys appear at their specified surfaces with the fixed initial English text; opening/closing help preserves entered work and returns focus as required. Locale-specific translations are judged only where the source fixes an expected outcome.
- Generated source/asset equality is not a product-behavior result and is reported separately.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-03/expected-results.md -->
# FIN-03 Expected Results

- Clean and already-migrated deployments start through the documented command and reach specified health readiness.
- All applicable source-backed user journeys and domain/fixture side effects pass against the assembled runtime.
- App-only restart preserves every introduced server-saved state type; migration replay leaves baseline record set/IDs/relationships intact.
- Invalid/unauthorized/replayed/failed operations retain the source-defined no-change, generic-response, atomicity, or retry outcome.
- A staged adapter pass is insufficient; only the assembled product run counts for this node.

FIN-03 scores only its uniquely identified deployment/integration-composition assertions. OPS/feature component assertions reused here remain attributed to their owner and are not additional FIN-03 points. FIN-04 may consume the same evidence only when candidate revision, fixtures, state mode, and client match; reused evidence is never counted twice.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-04/expected-results.md -->
# FIN-04 Expected Results

- Every applicable source MUST is either passed by a final behavior scenario or explicitly blocked with a source-input gap; no silent omissions.
- All listed §14.1.1 operations and §14.2 regressions have result records.
- UI/API outcomes, domain persistence, and required fixture side effects agree.
- Failed security/preservation/integration scenarios are not offset by unrelated feature passes.
- Repeated deterministic execution produces the same pass/fail outcomes and stable domain identifiers where the source requires them.
- SHOULD/MAY, blocked, skipped dependencies, and author-derived checks are reported separately from MUST score.
- The ledger has one score row per stable behavior-contract/scenario ID; delta and inherited regression results are reported separately. FIN-04 completeness, stability reruns, and evidence reuse do not add points to the originating contract.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-05/expected-results.md -->
# FIN-05 Expected Results

- Behavioral qualification passes only when the complete final-ref suite passes every applicable MUST and records independent evidence.
- Author-side provenance confirms the selected reference revision and artifact manifest are reproducible.
- A candidate can satisfy the behavioral task with a different architecture/source tree; source mismatch alone is not a product-behavior failure.
- Any claim that source equality is a candidate requirement must be removed or explicitly presented as a separate benchmark-authoring constraint, because it conflicts with the paper's stated evaluation method.


