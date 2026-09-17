<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-01/source-clauses.md -->
# OPS-01 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 13.1.1-13.1.4 | Documented clean Compose startup, public health/readiness, migrations. | DELTA: clean operational start. |
| 13.2.1-13.2.3 | Runtime inputs are read/applied; malformed required inputs block readiness; fixture addresses/secrets come from runtime config. | DELTA where provisioning supplies config; exact fixture contracts remain separate. |
| 3.4.1(a)-(b), 13.3.3(a)-(b) | Each run starts from the public seed; seed application installs the §15.2 dataset once and is idempotent on rerun; product behavior derives from that seed and actions in that run. | DELTA. |
| 15.1.1 | Controlled vocabularies use the specified values. | DELTA for seeded vocabulary and externally visible selections. |
| 15.2.1(a)-(b), Tables 15.2.1-A and 15.2.1-B | Clean seed includes the exact department/service pairs and districts listed in both normative tables. | DELTA. |
| 15.2.2 | Seed includes an active account per staff role, two constituents, requests in each required non-draft status, a saved draft, and an audit trail. | DELTA. Credentials are runtime-supplied, not invented. |
| 15.2.3 | Next request number for the specified 2026 benchmark instant is `SR-2026-00041`. | DELTA. |
| 13.4.1-13.4.3 | Supplied `BENCHMARK_NOW` drives scheduled behavior; user-visible times use America/New_York; generated identifiers remain unique/stable; request numbers start at the seeded next value and are assigned transactionally under concurrent submissions. | INHERITED regression: scheduling is owned by AUT-03 and request-ID/number behavior by C311-02; OPS-01 checks only the seed's §15.2.3 starting-value consequence, not an additional feature score. |
| 14.1.1 / 14.2.3-14.2.4 | Evaluation can observe seed effects through public product/API/declared evidence surfaces. | INHERITED acceptance method. |

Provisioning internals/seed command layout are not source requirements. Score externally visible seeded records and exact values, not a particular loader implementation.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-02/source-clauses.md -->
# OPS-02 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 13.3.1-13.3.2 | Declared persistent volumes retain PostgreSQL data and uploaded attachment bytes; app-only restart preserves accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state. | INHERITED regression from FND-02 and each resource's introducing node; OPS-02 is the consolidated restart check, not an additional feature score. Exercise every introduced type or explicitly defer it to its owner and include it in FIN-04/FIN-05 final acceptance. |
| 3.4.2 | With DB and persistent volume retained, server-saved changes survive browser refresh and app-container restart. | DELTA. |
| 14.2.1-14.2.4 | Restart is an allowed regression surface; observable persisted state and side effects must match applicable clauses. | INHERITED final acceptance. |

The supplied specification does not mandate a particular backup product, backup format, restore CLI, RPO/RTO, or disaster-recovery interval. Those are AUTHOR-DERIVED unless separately specified. Do not score those details as customer requirements.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-03/source-clauses.md -->
# OPS-03 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 3.1.3 | Seeded baseline organizations/users/roles/constituents/requests/workflow definitions/audit records remain addressable after migrations. | INHERITED from FND-04; verify addressability here without awarding a second feature score. |
| 3.2.2-3.2.3 | Continue using baseline persisted records/auth/permissions; migrations are repeatable and preserve record set/IDs. | DELTA for migration/repeatability; the preserved domain/auth behaviors remain attributed to their introducing nodes. |
| 3.3.1 | Baseline launch works against both clean and already-migrated databases. | DELTA for the documented migration/startup path. |
| 3.3.2-3.3.6 | Seeded sign-in/out, constituent/request find/open/create/update, attachment/history/ownership/departments/stable IDs, unchanged API-client auth/permissions, and department/district boundaries remain. | INHERITED regression from the owning baseline/auth/data nodes; verify on migrated state, do not rescore each preserved capability. |
| 13.1.4 | Required migrations run automatically or as documented non-interactive startup. | DELTA. |
| 15.2.3 | Public seed's next request number in 2026 is fixed. | INHERITED seed invariant; verify it is not reset/corrupted by upgrade. |
| 14.2.1-14.2.2 | Evaluator may launch clean baseline, migrate existing DB, restart/repeat startup, and test cross-department/district actors. | INHERITED acceptance surface. |

Migration framework choice, table layout, SQL sequence, or version numbering is not a customer behavior oracle.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-04/source-clauses.md -->
# OPS-04 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 5.3.2-5.3.3 | Recoverable external failures preserve user work and expose retry/resumption; integrations receive the data explicitly required by their contract. | DELTA across applicable integrations. |
| 10.2.4-10.2.5 | CivicWorks event signature/version/idempotency produce exactly one corresponding CRM transition and side-effect set; indeterminate create is recoverable without duplicate. | DELTA; protocol details require companion contract cited by §11.1.1. |
| 10.6.1-10.6.3; 11.5.5-11.5.8 | Mail delivery/capture, retry classes, idempotency, sanitization, and attachment constraints follow the named fixture contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed preservation/recovery evidence under 5.3.2. The 10.6.2/11.5.6 wording conflict remains tracked in `critical-review-findings.md`. |
| 11.2.1-11.2.4; 15.3.1-15.3.2 | Map authentication, fixed geocode responses, normalization, and failure classes follow the named fixture contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed preservation/recovery evidence under 5.3.2. |
| 11.3.5-11.3.9 | Federated claim validation, account/session lifecycle, logout, and API-client scope behavior. | INHERITED from C311-04; no identity component behavior is independently scored in OPS-04. |
| 11.4.1-11.4.5 | Workflow OAuth target behavior, error outcomes, credential replacement, and secret masking follow the named contract. | INHERITED from C311-07 for component behavior; OPS-04 adds only composed recovery evidence under 5.3.2. |
| 14.1.1 table; 14.2.3-14.2.4 | External fixture records/callbacks and domain side effects are valid observation surfaces. | INHERITED. |

Fault injection varies one external condition at a time. Unspecified retry counts, timeout thresholds, or error codes are not inferred. Component contract outcomes are reused from their owner nodes; this node scores only user-work preservation/recovery and any distinct composed CRM/fixture consistency contract.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-OPS-05/source-clauses.md -->
# OPS-05 Source-Clause Mapping

| Source clause | Observable obligation | Status |
| --- | --- | --- |
| 6.2.1-6.2.5 | Required viewport classes, no document overflow, usable controls/actions, server-saved account/records/drafts across supported devices, responsive web delivery. | INHERITED browser behavior from C311-11/CMP-03; verify it in the release matrix without rescoring the behavior. |
| 6.3.1-6.3.2 | Listed minimum browser families/versions complete same workflows with equivalent server-visible outcomes. | INHERITED final compatibility gate from C311-11/WEB-05; the matrix/report is evaluation evidence, not a new customer feature score. |
| 6.3.3 | Newer family versions SHOULD remain compatible. | SHOULD; report separately. |
| 6.4.1-6.4.4 | Four named journeys meet WCAG 2.2 AA keyboard, labels/errors, focus, and announcements. | INHERITED from C311-11/CMP-03; record final evidence against the owning behavior contracts. |
| 12.5.1-12.5.3 | Named controls are keyboard-operable; dialog focus and route-change focus behavior. | INHERITED from WEB-01/CMP-03; not a second score in OPS-05. |
| 14.2.1-14.2.4 / 14.3.2 | Regression and public operations are repeatably executed and evidenced. | INHERITED. |
| 2.3.3 | Long-duration 24x7 availability measurement is explicitly out of scope. | Boundary: do not add uptime score. |

CI vendor, workflow syntax, test framework version, and screenshot styling are not customer requirements. Playwright WebKit alone does not prove Safari/iOS support.

