# FIN-04 Check Flow

1. Load the finalized source-to-scenario ledger and fail preflight if any applicable MUST has no final-suite scenario or a scenario has no source/derived label.
2. Run prerequisite static/build checks separately; do not count them as behavior points.
3. Execute the authoritative assembled-candidate suite in dependency order: clean start/seed -> identity/roles -> request creation -> staff lifecycle -> external integrations -> reports/export -> restart/migrated-baseline regression. Reuse FIN-03 evidence only when its revision, fixtures, state mode, and client satisfy this scenario's prerequisites; otherwise execute the scenario here.
4. Run negative, replay, stale-version, fixture-failure, and cross-scope cases with isolated data; assert no forbidden state/side effect.
5. Execute UI journeys across supported viewport/client matrix and API/runtime suites on the same pinned candidate/fixtures.
6. Produce machine-readable results and a human-readable failure summary. Distinguish failed, blocked, skipped-dependent, and not-applicable.
7. Repeat the deterministic subset only as a stability run. It confirms reproducibility but creates no second score entry.
8. Produce one results ledger keyed by stable scenario ID, source clause, delta/inherited classification, execution state, and evidence. Each behavior contract is scored once; inherited contracts contribute to the regression result, delta contracts to the new-capability result. FIN-03/FIN-05 may consume the ledger but must not add duplicate points.
