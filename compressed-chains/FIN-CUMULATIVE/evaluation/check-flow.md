<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-01/check-flow.md -->
# FIN-01 Check Flow

1. Pin the source revision and task manifest supplied to this evaluation run.
2. Confirm delivery notes name the supported launch, health, migration, configuration, and test operations.
3. Independently verify author-side manifest generation is deterministic and excludes only documented non-product artifacts.
4. Run the declared public launch/health checks; retain their output as separate product evidence.
5. Report provenance/manifest and runtime behavior separately; never infer one from the other.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-02/check-flow.md -->
# FIN-02 Check Flow

1. Use a clean seeded environment with the runtime-provided administrator and a public visitor.
2. Exercise each supported locale on the same named public journey; capture visible status, validation, help, and content strings.
3. Remove/omit one translation from the deterministic fixture, reload, and verify the source-defined fallback behavior; do not alter production resources.
4. As administrator, create a draft branding/content revision and preview it at mobile/tablet/desktop sizes. Observe the public surface before publication.
5. Publish and observe the live visitor view; roll back and confirm the previous published version is restored.
6. Open/close contextual help from required surfaces with unsaved form data and verify continuity/focus behavior.
7. Separately record author-side generated-asset reproducibility if run; do not merge that result into customer behavior.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-03/check-flow.md -->
# FIN-03 Check Flow

1. Pin assembled candidate revision, Compose configuration, fixture versions, benchmark clock, and seed. Run first against an empty database.
2. Start using the documented root command; assert public readiness, database readiness, and successful automatic/non-interactive migrations within §13.1 limits.
3. Execute the FIN-03 cross-component scenarios listed in `playwright.md`; assert the additional composed outcome (for example, a user action, its durable CRM state, and its required fixture side effect agree). Reuse component-level results from the owning OPS/feature nodes rather than scoring those component assertions again.
4. Restart only the application container and replay the FIN-03 persistence/integration-recovery scenarios needed to prove composed continuity. Record the scenario ID, state mode, source clause, and evidence bundle.
5. Restore the supplied migrated baseline in a separate isolated project and execute only the migration/regression assertions assigned to FIN-03; link any reused OPS-03 evidence when the commit, fixture, and run state match exactly.
6. Retain this node's runtime/deployment and cross-component evidence as a prerequisite package for FIN-04. Do not run the entire final suite here; FIN-04 owns the single assembled-candidate suite result.
7. Keep UI/API/runtime/fixture evidence separate; stop only the named isolated projects.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-04/check-flow.md -->
# FIN-04 Check Flow

1. Load the finalized source-to-scenario ledger and fail preflight if any applicable MUST has no final-suite scenario or a scenario has no source/derived label.
2. Run prerequisite static/build checks separately; do not count them as behavior points.
3. Execute the authoritative assembled-candidate suite in dependency order: clean start/seed -> identity/roles -> request creation -> staff lifecycle -> external integrations -> reports/export -> restart/migrated-baseline regression. Reuse FIN-03 evidence only when its revision, fixtures, state mode, and client satisfy this scenario's prerequisites; otherwise execute the scenario here.
4. Run negative, replay, stale-version, fixture-failure, and cross-scope cases with isolated data; assert no forbidden state/side effect.
5. Execute UI journeys across supported viewport/client matrix and API/runtime suites on the same pinned candidate/fixtures.
6. Produce machine-readable results and a human-readable failure summary. Distinguish failed, blocked, skipped-dependent, and not-applicable.
7. Repeat the deterministic subset only as a stability run. It confirms reproducibility but creates no second score entry.
8. Produce one results ledger keyed by stable scenario ID, source clause, delta/inherited classification, execution state, and evidence. Each behavior contract is scored once; inherited contracts contribute to the regression result, delta contracts to the new-capability result. FIN-03/FIN-05 may consume the ledger but must not add duplicate points.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-05/check-flow.md -->
# FIN-05 Check Flow

1. Qualify the pinned assembled reference with the FIN-04 results ledger when it matches the exact reference revision, fixture/configuration versions, state modes, and client matrix. If any input differs, run only the affected final-suite scenarios against the reference and attach a distinct qualification run; do not create candidate score entries.
2. Independently, maintain the reference repository's source manifest/provenance and reference snapshot history on the author side.
3. Do not send expected source hashes, implementation file lists, or reference code to candidate-facing tasks/evaluators.
4. Publish separate results: (a) behavioral reference qualification, (b) author-side reference integrity/provenance. Never substitute (b) for (a).

