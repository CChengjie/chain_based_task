<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-01/playwright.md -->
# AUT-01 Playwright plan

**Scenario AUT01-WF-01 (DELTA, conditional).** Actor: workflow designer; seed: one authorized designer and one disposable service request. Through the workflow-definition surface named in 12.2.1, configure a request-created or status-changed trigger and an observable action permitted by 7.3.2, explicitly activate it, then perform the matching public request operation. Assert the exposed execution/result and resulting request-visible state, not a registry name or script file.

If the workflow surface/action is not yet present at this node, mark the browser scenario deferred; do not invent a setup page or route. APIRequestContext may call only a documented public operation. No City311 workflow-definition endpoint is specified here.

## Executable UI verification

`node evaluation/run-ui-playwright.mjs` starts both packages with an installed
Chrome binary. It uses `page.goto('/')` and accessible controls to verify the
baseline banner plus 404 AUT boundary in B, then creates, activates, triggers a
workflow and schedules a reminder through the ref-answer UI. The script exits
non-zero on any failed assertion.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-02/playwright.md -->
# AUT-02 Playwright plan

**AUT02-WF-01:** As an authorized workflow designer, create a request-created workflow, save it inactive, cause the trigger, and confirm no configured effect; activate it and repeat, then deactivate and repeat. Use only the workflow definition and request surfaces named by 12.2.1 / 7.3.1. Assert activation gating and the visible domain result.

**AUT02-WF-02:** Open execution history as authorized designer and verify the source-required fields in 7.3.4; after deactivation, verify prior history remains. Attempt access as unauthorized staff and expect access denial per 4.3.3. Do not assume a particular graph editor, endpoint, execution ID format, or error code. Restart persistence is a runtime check, not a browser-only assertion.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-03/playwright.md -->
# AUT-03 Playwright plan

**AUT03-REM-01:** Authorized staff create a reminder with EMAIL or IN_APP recipient/channel and a due time around injected `BENCHMARK_NOW`. Snooze it to a later time, inspect history, then advance deterministic time; verify state and exactly one channel effect. Complete/cancel and repeat the same terminal action; assert no duplicate effect.

**AUT03-MAIL-01:** Cause a source-defined mail action against the local mail fixture configured for retryable failure, then recovery. Observe the public delivery status/message capture and bounded attempts; never call an invented CRM endpoint or inspect worker internals. UI steps use the reminder/communication surface; if not present in this node, retain a runtime-fixture scenario and defer UI realization.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-AUT-04/playwright.md -->
# AUT-04 Playwright plan

**AUT04-WF-01:** Authorized designer uses the staff workflow definition/execution views (12.2.1) to create, activate, deactivate and inspect an execution. Trigger a request-created/status-changed event and assert the 7.3.4 execution record; verify prior executions remain after deactivation.

**APIRequestContext:** No generic Corteza workflow CRUD/API routes are specified, so do not invent them. For the external OAuth target use only the source-defined `POST /api/v1/actions` fixture contract (11.4.3) and token/error contract (11.4.2/11.4.4); assert the CRM execution log exposes status/failure per 7.3.5. Unauthorized CRM service requests must follow 4.3.1-4.3.2.
