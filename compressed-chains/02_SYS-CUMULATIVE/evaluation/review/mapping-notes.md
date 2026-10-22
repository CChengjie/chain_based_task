# 02 normative mapping and evaluator projection

The normative DAG was rebuilt with the Behavior Contract DAG Pipeline 2.0 from `R/work-order.md`, explicitly inheriting the exact current 01 DAG. The predecessor contributes 51 unchanged Contract identities, semantics and weights. Current SYS behavior adds 126 Contracts with risk-tier weights, 376 observables and 16 meaningful prerequisites. The 177-node historical inventory replaces the legacy 278-node mixture of observations, duplicate clauses and explanation-only entries.

Five inherited Contracts are explicitly superseded in the **projection**, without modifying their normative snapshots: the language-selection fallback, delivery-notes declaration, PostgreSQL-only outbound boundary, fixed-catalogue public-help response, and help-catalogue fallback. `supersession.json` binds each old observable to its exact current replacement and concrete SYS clause. Public vocabulary remains the eight-item inherited API; SYS Section 19.4 enumerations constrain business values and do not require extra public vocabulary members.

## Reproduction and integration

Run `python3 evaluation/tools/build_projection.py` from the 02 task root; add `--check` for a read-only deterministic consistency check. This does not refresh manifest or baseline hashes. The runner must support nullable coverage and expectations for `applicability: superseded`, report `SUPERSEDED`, and exclude those nodes from applicable coverage and score while retaining the historical inventory. Raw prerequisites remain faithful to the DAG; effective prerequisites resolve supersession and are separately validated as acyclic.

`review/assertion-bindings.json` assigns each of the 1,265 existing case assertions to exactly one observable. Bindings are provisional semantic routing, **not completed verification**. A coarse Python-case outcome owns one primary observable; related Contract IDs never claim evidence for other observables. Existing wrong expectations and missing scenarios still require evaluator repair. The machine-readable `requirement-validation-ledger.json` exposes all clauses, assertions, positive/negative evidence, unverified observations and mixed-scope cases.

No current Contract is certified active merely because prior assertions existed. The initial applicable projection has 147 partial and 25 deferred Contracts, plus five superseded historical nodes. `review/contract-calibration.json`, when supplied, may certify explicit observable IDs only with hash-bound positive (`PASS`) and negative (`DETECTED`) evidence naming actual assertion IDs. All observables and effective prerequisites must be certified before a Contract becomes active. Default current B expectations remain null pending actual baseline calibration; unchanged inherited requirements retain the intended PASS expectation.

## Remaining exact obligations

External export format clauses 18.12–18.14 are recorded as `unresolved_reference` by the normative Pipeline, which does not open referenced documents. Their exact CSV form must be explicitly verified against the provided annex by evaluator authoring; a DAG audit alone does not prove those annex requirements. MAY clauses, framing rules and provision parents are recorded without extra scored Contracts.

The current projection requires per-assertion owner scope for mixed cases: `core-baseline-health`, `core-error-and-log-boundaries`, `comm-language-invalid-missing`, `comm-language-invalid-unsupported`, `comm-language-invalid-lowercase`, `cov90-sys-authenticated-language`. Do not force inherited Contract identities to delta merely to fit a case-level grouping.

`projection-validation.json` records five checks: consistent generation; rejection of duplicate owners, stale source bindings, incomplete supersession, and certification without positive evidence. DAG validate/audit with explicit predecessor and `--check-projection` passed with no warnings. These checks certify configuration integrity only, not product conformance or Contract calibration.
