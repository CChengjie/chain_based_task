# FIN-04 Expected Results

- Every applicable source MUST is either passed by a final behavior scenario or explicitly blocked with a source-input gap; no silent omissions.
- All listed §14.1.1 operations and §14.2 regressions have result records.
- UI/API outcomes, domain persistence, and required fixture side effects agree.
- Failed security/preservation/integration scenarios are not offset by unrelated feature passes.
- Repeated deterministic execution produces the same pass/fail outcomes and stable domain identifiers where the source requires them.
- SHOULD/MAY, blocked, skipped dependencies, and author-derived checks are reported separately from MUST score.
- The ledger has one score row per stable behavior-contract/scenario ID; delta and inherited regression results are reported separately. FIN-04 completeness, stability reruns, and evidence reuse do not add points to the originating contract.
