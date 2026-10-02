# CMP cumulative evaluator maintenance

Run from the repository root:

```sh
bash compressed-chains/04_CMP-CUMULATIVE/evaluation/run.sh --validate-only
bash compressed-chains/04_CMP-CUMULATIVE/evaluation/run.sh --candidate compressed-chains/04_CMP-CUMULATIVE/ref-answer/customer-system
bash compressed-chains/04_CMP-CUMULATIVE/evaluation/run.sh --candidate compressed-chains/04_CMP-CUMULATIVE/B/customer-system
```

`run.sh` remains the sole evaluation entry point. `build_expanded_cases.py` rebuilds the added Compose partitions, while preserving inherited registry entries. `refresh_definition_bindings.py` updates configuration fingerprints and expectation indexes **without creating or changing execution results**. The original expectation index is preserved as `baseline-before-expansion.json`; earlier inherited-source artifacts are in `historical-pre-inheritance/`.

`workflow.json` pins the authoring sources and identifies the compressed YAML/JSON adapter. It is deliberately not a specification-first SYS workflow schema. The read-only source gate is `tools/trace-evaluator.rb`; it checks exact `workorder_refs` and all cumulative source locators.

See repository `docs/CMP-evaluator-case-inventory.md`, `docs/CMP-workorder-gap-register.md`, `docs/CMP-evaluator-expansion-results.md` and uniquely indexed `docs/evaluation-supplements/CMP-EVAL-001.md` for case expectations, remaining semantic gaps and final executed evidence. `coverage-review.json` does not certify complete requirement closure merely because a broad Contract Node has cases.

When a required setup capture is absent, dependent assertions are skipped with `BLOCKED_BY_FIXTURE`; they are neither counted as passes nor sent as requests with empty IDs. `test_fixture_blocking.py` checks blocked aggregation, genuine failure priority and detection of genuinely missing assertion records.

The legacy runner's printed `requirement coverage: N/N contracts` is **a Contract Node inventory counter**, not workorder test coverage. Its weighted score also excludes `partial` and `deferred` contracts. Use the shared trace's independently inventoried `source_locator_metrics` and the semantic review register for actual coverage claims. A high active-only score does not certify the omitted workorder clauses.

After a new run, update the shared trace, then use `update_review_docs.py` and `publish_results.py --reference-run <evidence-directory-name> --baseline-run <evidence-directory-name>` to regenerate inventories and the current report. The publisher checks that the report's recorded contract fingerprint matches current definitions and preserves raw execution results. It does not create a run or backfill missing evidence.

## CASE90 current report

The current direct workorder-to-case ledger and configuration gate are in
`docs/evaluation-results/coverage90/summary.md` and `summary.json`.
These supersede earlier case-association totals, but do not replace historical
runtime evidence or certify full semantic coverage. Current candidate verification
is recorded separately in that directory with definition fingerprints.

The integrated case fragments are maintained in `tools/coverage90/`; rebuild and
validate them using the CASE90 steps in `docs/workorder-evaluator-pipeline.md`.
Supplemental source/DAG/case indexes are in `docs/evaluation-supplements/`
(`FND-SYS-EVAL-002`, `DATA-CMP-EVAL-002`, `AUT-EVAL-002`, `COV90-RUNTIME-001`).
The single product evaluation entry point remains this directory's `run.sh`.
