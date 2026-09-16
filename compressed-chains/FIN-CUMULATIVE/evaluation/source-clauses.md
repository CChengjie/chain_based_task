<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-01/source-clauses.md -->
# FIN-01 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.1.1 | Supplied checked-out revision is authoritative; local history and task manifest identify it. | Direct provenance/manifest obligation. |
| 14.3.1-14.3.2 | Delivery notes identify launch/health/migration/config/tests; required behavior is demonstrated through public surfaces and declared operations. | 14.3.1 is SHOULD; 14.3.2 is MUST. |

Exact manifest algorithm/exclusions and byte-for-byte tree matching are benchmark-authoring choices, not customer behavior. Keep them author-side and separate from product scoring.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-02/source-clauses.md -->
# FIN-02 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 6.7.1-6.7.3 | Public portal language set/default/fallback, selectable language, preference continuity, and translations/fallback are observable. | DELTA for resulting user-visible translations. |
| 7.1.1-7.1.6 | Branding/content preview, publication, history, rollback, and public visibility behave as specified. | INHERITED from admin/content nodes. |
| 7.13.1-7.13.2; 15.4.1 | Contextual help keys/surfaces/localized content remain available as specified. | INHERITED from `C311-REF-FND-05` / `FND05-LOC-02`; FIN-02 reuses that result and does not award a second score. |
| 11.6-11.7 | Published API contracts produce the specified public outcomes. | INHERITED API behavior. |

Generated source files, codegen command names, locale-file layout, and byte-identical generated assets are not source-defined customer behavior. They belong to author-side reproducibility checks, not this node's customer behavior score.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-03/source-clauses.md -->
# FIN-03 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.2.3-3.4.2 | Repeatable migration, baseline records preserved, server-saved updates persist with retained DB/volume. | INHERITED final deployment gate. |
| 6.1.1-6.1.2 | Containerized runtime, PostgreSQL state, declared dependencies. | INHERITED. |
| 13.1.1-13.1.4 | Clean documented Compose launch, reachable app, readiness, migrations. | INHERITED. |
| 13.2.1-13.2.3 | Required configuration inputs are applied and diagnostics fail readiness when invalid. | INHERITED. |
| 13.3.1-13.3.3 | Persistent volumes, app restart retention, exact-once/idempotent seed. | INHERITED. |
| 14.2.1-14.2.4 | Full regression launches clean/migrated DBs, restarts app, repeats startup, and observes product/fixture/persisted outcomes. | DELTA: assembled-tree integration. |

This node checks observable deployment and integration. Exact source-tree equality is not included.


<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-04/source-clauses.md -->
# FIN-04 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| 1.1.1 | All applicable MUST provisions and the Chapter 3 regression surface are dispositioned and evidenced or explicitly blocked. | Final source-coverage gate; process/coverage evidence only, not an independent product behavior score. |
| 1.1.5 | Tests and delivery notes cite stable source provision numbers. | Final traceability gate; no independent product behavior score. |
| 1.2.1, 1.2.3 | Preserve normative distinction: MUST is mandatory; MAY remains optional and is never a mandatory pass condition. | Final normative-strength gate; no independent product behavior score. |
| --- | --- | --- |
| All applicable MUST provisions in §§3-15 | Each required behavior, permission boundary, state transition, external side effect, and runtime constraint has a passing observable oracle. | DELTA as completeness/orchestration gate only; underlying contracts retain their owner and delta/inherited attribution. Not a second/additive behavior score. |
| 14.1.1 and Table 14.1.1-A | Every listed public operation exposes the corresponding observable outcome. | Direct final completeness gate; each operation's behavior is scored once under its stable scenario ID. |
| 14.2.1-14.2.4 | Clean/migrated startup, restart, cross-scope users, declared observations, and domain side effects are exercised. | Direct final regression completeness gate; inherited outcomes are not counted again as new features. |
| 14.3.2 | Required behavior is demonstrated through public product surfaces and declared launch/health/migration/test operations. | Direct delivery evidence gate, not an independent product-behavior point. |

The CI platform, job names, test framework, and coverage percentage are not customer-defined acceptance criteria. §2.3.3 excludes long-duration 24x7 uptime.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-FIN-05/source-clauses.md -->
# FIN-05 Source-Clause Mapping

| Source | Meaning | Status |
| --- | --- | --- |
| Paper §2.2.1-2.2.5 | The reference repository is an authoring artifact for snapshots, requirements, and validators; candidates do not receive it and evaluators do not compare candidate source code to it. | Governing benchmark method; not a customer product requirement. |
| Implementer specification §3.1.1, §14.3 | Pin the supplied baseline revision and provide delivery evidence. | Provenance/delivery requirements only. |
| Node plan FIN-05 | Exact source-tree equivalence. | AUTHOR-DERIVED release/provenance gate; conflicts with using code equality as candidate evaluation. Keep outside behavior score. |


