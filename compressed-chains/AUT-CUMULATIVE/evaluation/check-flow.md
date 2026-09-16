<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-01/check-flow.md -->
# AUT-01 check flow

## AUT01-WF-01 — event-triggered behavior
- **Source/status:** 7.3.1 DELTA if introduced here; 7.3.2 MAY; server authorization 4.3.3/6.5.1 INHERITED.
- **Actor/seed:** workflow designer; one disposable request in a valid state; fixed benchmark time and isolated fixture.
- **Precondition/action:** use the named workflow surface to create and explicitly activate a trigger; perform the public request creation/status action once, then perform a non-matching action as control.
- **Oracle:** only matching event causes the configured externally visible operation. A denied role cannot cause the operation through a direct service/API attempt.
- **Side effects/atomicity:** compare one execution/one configured effect; do not infer a required execution schema unless exposed by 7.3.4. No duplicate is expected from a single event, but replay idempotency is not sourced by this node.
- **Cleanup:** deactivate/delete disposable workflow through supported surface; reset only run fixture.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope` when applicable.

## AUT01-PREREQ-01 — platform event/script mechanism
- **Status:** PREREQUISITE / NO DIRECT SOURCE CLAUSE. No customer score; record build/runtime availability only. Do not assert internal function names, event catalog contents, or script route behavior.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-02/check-flow.md -->
# AUT-02 check flow

## AUT02-WF-01 — explicit activation/deactivation
- **Source/status:** 7.3.1, 7.3.3(a)-(b) DELTA; 7.3.2 MAY.
- **Actor/seed:** workflow designer; isolated request and harmless observable action; deterministic time.
- **Actions:** create/save inactive; trigger once; activate; trigger once; deactivate; trigger once.
- **Oracle:** first and last trigger do not affect records; active trigger performs exactly the configured action. Compare domain state and permitted public history, not engine internals.
- **Negative/side effects:** ordinary staff cannot activate if not authorized; no effect outside active interval. Do not invent idempotency guarantees beyond applicable clauses.
- **Cleanup:** disable/remove disposable workflow and reset fixture-created request.
- **Final ref:** `Customer-system integrations`.

## AUT02-WF-02 / AUT02-RT-01 — execution history and persistence
- **Source/status:** 7.3.4 DELTA; 7.3.3(c), 3.4.2/13.3.2 INHERITED as workflow surface becomes available.
- **Actor/seed:** authorized designer and one workflow with one success plus one controlled failure.
- **Actions/oracle:** inspect authorized execution history for version, trigger, evaluated outcome, attempted actions, outcome, time and error details; deactivate workflow and re-open history. Refresh and app-only restart with volumes retained; confirm definition/history remain available.
- **Negative:** unauthorized user cannot inspect restricted workflow history; deactivation must not erase prior executions.
- **Cleanup:** isolated run only. Final ref: `Customer-system integrations`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-03/check-flow.md -->
# AUT-03 check flow

## AUT03-REM-01 — reminder lifecycle and deterministic time
- **Source/status:** 10.4.1-10.4.3, 13.4.1 DELTA; reminder authorization inherited from 4.3.
- **Actor/seed:** authorized staff; seeded visible request; fixed `BENCHMARK_NOW`; local mail/in-app fixture.
- **Actions:** create one reminder, snooze to later due_at, inspect history; advance fixture time to old then new due time; complete/cancel and repeat terminal action.
- **Oracle:** due time/history/state match 10.4; no premature notice; at due time exactly one email capture or in-app notice despite retries; repeated complete/cancel is idempotent.
- **Negative/side effects:** unauthorized staff cannot mutate; one reminder cannot create multiple effects. Ensure test clock is deterministic.
- **Cleanup:** reset only isolated reminders and fixture messages. Final ref: `Staff request lifecycle`, `Runtime and preservation`.

## AUT03-MAIL-01 — bounded mail retry (if first implemented here)
- **Source/status:** 10.6.1-10.6.3 DELTA; 11.5.3-11.5.6 INHERITED/fixture contract.
- **Actions/oracle:** fixture returns retryable then accepts; observe immediate attempt, attempts after 1 and 5 seconds, no fourth attempt, one capture with stable delivery key. Permanent fixture response terminates immediately; exhaustion leaves visible terminal-failure record.
- **No invented route.** Use configured mail fixture and public communication surface; cleanup fixture run. Final ref: `Customer-system integrations`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-04/check-flow.md -->
# AUT-04 check flow

## AUT04-WF-01 — workflow operations and execution inspection
- **Source/status:** 7.3.3-7.3.5 and 12.2.1 DELTA; 4.3.1-4.3.3/6.5.1 INHERITED.
- **Actor/seed:** workflow designer; non-designer control; disposable request and local OAuth target fixture.
- **Actions:** create inactive workflow, activate, trigger, inspect execution, deactivate, inspect history again. Cause valid/invalid target responses using fixture-supported controls.
- **Oracle:** active-only effect; retained history with all 7.3.4 fields; target response status or connection failure in log; auth enforced at UI and service layer. When testing fixture itself, exact 202/401/403/503 results are those in 11.4.2-11.4.4.
- **Side effects/atomicity:** one controlled execution per trigger; no secrets in UI/log; cleanup test workflow, request, fixture state.
- **Final ref:** `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

## AUT04-API-PREREQ-01 — generic workflow CRUD route
No customer-source endpoint is specified. Do not assert guessed route, JSON shape, or API version; document public API availability only as an author-derived platform prerequisite.

