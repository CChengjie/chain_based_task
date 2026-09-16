<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-01/expected-results.md -->
# AUT-01 expected results

| Scenario | Pass | Fail / scoring boundary |
|---|---|---|
| AUT01-WF-01 | A workflow can be triggered by the source-named request event and cause its configured observable action; unauthorized operations remain denied. | Matching event has no effect, non-matching event causes it, or server authorization is bypassed. Do not require a specific UI, route, script language, event ID, or unmentioned action type. |
| AUT01-PREREQ-01 | Platform prerequisite is separately recorded. | Never award City311 requirement coverage for event registration, script loading, or generic permission internals alone. |

`7.3.2` is MAY and is not a mandatory capability unless another node elects to implement it; `4.3.3` / `6.5.1` remain inherited constraints. A public workflow trigger/action may be deferred until a supported surface exists. Final-ref member: `Customer-system integrations` only for source-backed behavior.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-02/expected-results.md -->
# AUT-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| AUT02-WF-01 | Workflow behavior is gated by explicit activation; later deactivation stops its effects. | Inactive workflow changes a request or active workflow never executes. |
| AUT02-WF-02 | Authorized designer sees all 7.3.4 fields; history persists after deactivation and app-only restart. | Required execution evidence missing, history erased, or unauthorized access succeeds. |

Source does not prescribe graph-editing UX, workflow DSL, execution endpoint, or error codes. A lower-level graph parser/session test is `PREREQUISITE`, not a customer score. Conditional actions are `MAY`. Include behaviors in `Customer-system integrations`; persistence in `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-03/expected-results.md -->
# AUT-03 expected results

| Scenario | Pass | Fail |
|---|---|---|
| AUT03-REM-01 | Reminder state/time/history follows 10.4 and 13.4; each due channel yields exactly one effect across retries; terminal replay is idempotent. | Early/missing/duplicate effect, lost prior due time, wrong terminal behavior, or schedule ignores supplied clock. |
| AUT03-MAIL-01 | Attempts follow 10.6 timing/count and stop rules; uncertain replay reuses delivery key and yields one captured message. | Wrong retry timing/count, retry after permanent rejection, duplicate message, or no visible terminal failure after exhaustion. |

Timing should be measured against fixture-controlled time and bounded runner tolerance; do not use host wall clock as oracle. Generic JS, expression semantics, queue technology and scheduler internals have no direct source clause. `Staff request lifecycle`, `Customer-system integrations`, `Runtime and preservation` are final members.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-04/expected-results.md -->
# AUT-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| AUT04-WF-01 | Workflow definition/execution views expose source-required behavior and fields; active/inactive gating and authorization hold; target status/failure visible. | Missing execution detail/history, inactive workflow effect, unauthorized access, or credential leak. |
| AUT04-API-PREREQ-01 | Generic workflow API internals are not assigned City311 score. | Invented route/JSON schema used as a MUST oracle. |

11.4's `/api/v1/actions` belongs to the external workflow-target fixture. Do not confuse it with the CRM's unspecified workflow REST API. Exact UI error text and internal endpoint names remain unspecified. Final ref membership: `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

