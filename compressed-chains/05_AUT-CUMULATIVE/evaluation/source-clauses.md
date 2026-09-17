<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-01/source-clauses.md -->
# AUT-01 source clauses

Node increment: event types, trigger registration, script loading and permission checks.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1 | DELTA only if exposed as City311 workflow behavior | A workflow designer can create a workflow triggered by service-request creation or status change; the corresponding workflow action occurs only for the specified event. |
| 7.3.2(a)-(b) | MAY, not scored as a MUST | Conditions and assignment/notification/field-update/authenticated-HTTP actions are optional. If present, test their declared externally visible result. |
| 4.3.3, 6.5.1 | INHERITED security constraint | UI visibility does not substitute for server-side authorization; unauthorized service operations are denied. |
| Event registry, script loading, generic script permission model | PREREQUISITE / NO DIRECT SOURCE CLAUSE | The City311 spec does not require these internal platform mechanisms or prescribe a script API. |

No requirement is inferred from the node's internal implementation labels. Final-ref membership: workflow behavior from 7.3.1 and authorization regression only; no points for generic event/script machinery.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-02/source-clauses.md -->
# AUT-02 source clauses

Node increment: workflow definitions, graph validation, execution, sessions and persistence.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.1, 7.3.3(a)-(c) | DELTA | Designer can create request-created/status-changed workflows; definition has no effect before explicit activation, can later be deactivated, and execution history remains after deactivation. |
| 7.3.4 | DELTA | Each execution exposes workflow version, trigger, evaluated outcome, attempted actions, success/failure, time and error detail to authorized designers. |
| 7.3.2(a)-(b) | MAY | Conditions/action families are optional; if provided, only their public effect is testable. |
| 3.4.2, 13.3.2 | INHERITED when definitions/history are introduced | Server-saved workflow definitions and audit/execution state persist across refresh and app-only restart. |
| Workflow graph representation, sessions/engine internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No source-defined graph schema, session protocol, or validation error code. |

No internal graph, storage, or workflow route is an oracle. Final-ref membership: `Customer-system integrations`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-03/source-clauses.md -->
# AUT-03 source clauses

Node increment: JavaScript automation runtime, expression functions, scheduler and delayed jobs.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 10.4.1(a)-(d), 10.4.2(a)-(b) | DELTA where reminder scheduling is first delivered | New reminders start SCHEDULED; snooze moves due time later while preserving old due time/history; SNOOZED remains until the new due time; complete/cancel are terminal and repeated transitions are idempotent. |
| 10.4.3(a)-(b), 13.4.1(a)-(b) | DELTA for scheduled effects | Due EMAIL/IN_APP reminders produce exactly one respective effect, including retry; scheduling uses `BENCHMARK_NOW` and user display uses America/New_York. |
| 10.6.1-10.6.3 | DELTA only if mail retry worker is introduced here | Immediate attempt, retries at 1s and 5s after retryable failure, max three; termination and one captured message rules. |
| JS runtime, expression library, generic delayed-job engine | PREREQUISITE / NO DIRECT SOURCE CLAUSE | Source specifies outcomes, not engine/language/functions. |

Final-ref: `Staff request lifecycle`, `Customer-system integrations`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-04/source-clauses.md -->
# AUT-04 source clauses

Node increment: workflow REST APIs, automation management and operational execution inspection.

| Source ID | Applicability | Normative behavior / observable result |
|---|---|---|
| 7.3.3-7.3.5 | DELTA | Workflow definitions activate/deactivate with history retained; every execution exposes the required version/trigger/evaluation/actions/outcome/time/error to authorized designer; authenticated HTTP action uses configured OAuth client credentials and reports target status/failure. |
| 12.2.1 | DELTA | Staff app provides workflow definition/execution views. |
| 4.3.1-4.3.3, 6.5.1 | INHERITED | Service operations and UI routes enforce role/scope; API error codes for missing auth/permission are fixed. |
| Generic workflow REST route schema, automation management endpoint names | NO DIRECT SOURCE CLAUSE | City311 spec specifies public target contract in 11.4, not Corteza internal workflow CRUD API routes. |

The OAuth workflow target fixture is not the CRM's workflow-management API. Final-ref: `Customer-system integrations`, `Authentication and role scope`.

