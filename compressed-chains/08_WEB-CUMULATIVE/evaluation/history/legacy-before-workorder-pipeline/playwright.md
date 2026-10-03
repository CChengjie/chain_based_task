<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-01/playwright.md -->
# WEB-01 Playwright plan

**WEB01-UI-01:** Anonymous visitor navigates between the named public surfaces (12.1.1), switches language before sign-in, follows keyboard focus, and changes language while a valid form value exists. Then sign in as a seeded constituent, switch language, refresh, and reopen on another supported context. Assert page/state/input and language persistence per 6.7/7.2/8.4.

**WEB01-UI-02:** Run source-named login and status journey with keyboard only; force one validation failure and one async status/error. Assert labels, error association/summary, visible focus, announcement semantics, route-change focus, and no viewport overflow at supported widths. Automated accessibility scans supplement but do not replace manual WCAG checks. Do not infer shared component internals.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-02/playwright.md -->
# WEB-02 Playwright plan

**WEB02-UI-01:** Sign in as platform administrator using supplied credentials; edit one branding field and one named content object. Preview without publishing and verify public visitor still sees prior published version; publish, verify public change; roll back and verify prior version restored. Verify logo alternative text/contrast and admin-only access.

**WEB02-UI-02:** Use the supplied OIDC staff/member and SAML staff providers for valid sign-in, verified-email account-link confirmation, invalid claims and logout. Observe account/session behavior, not provider internals. Any identity-provider configuration screen not specified by the source is not scored. Use actual app navigation, not invented routes. APIRequestContext only for public source-defined auth/service APIs; no auth-admin endpoint is named in the spec.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-03/playwright.md -->
# WEB-03 Playwright plan

**WEB03-UI-01:** Anonymous resident submits a valid request through named public form; assert exactly one `SUBMITTED` request number and confirmation. Repeat status lookup with matching credentials and then mismatch each credential; mismatch outcomes must be identical generic not-found/empty detail. Add invalid attachment and map failure controls, preserving valid form values.

**WEB03-UI-02:** Authorized staff opens queue/detail, triages/assigns, adds collaborator/note/reminder, transitions through valid states, and attempts an invalid transition. Assert visible available actions by role and resulting status/history/audit/notifications. Use APIRequestContext only for source-defined public request API; no Compose internal record route is an oracle. Runtime fixture side effects are listed in check-flow.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-04/playwright.md -->
# WEB-04 Playwright plan

**WEB04-WF-01:** Authorized workflow designer creates, saves inactive, activates, runs and deactivates a request workflow; observes history including version/trigger/result/actions/time/error. Verify unauthorized staff cannot perform admin action or inspect restricted execution.

**WEB04-WF-02:** Configure the source-defined OAuth workflow target using supplied fixture credentials; trigger authenticated HTTP action; assert fixture acceptance/log status. Revoke/replace connection as authorized admin and verify saved secret is masked. Exercise fixture error outcomes via documented target API only. No browser journey is assigned to generic Discovery features; no such City311 surface is named.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-05/playwright.md -->
# WEB-05 Playwright plan

**WEB05-UI-01:** Run final supported public and staff journeys against the delivered browser application at viewport boundaries 360/767/768/1023/1024/1920. Verify same server-visible outcome across the browser matrix in 6.3.1; viewports remain within device width and controls operate by keyboard, pointer and touch as applicable. Include published brand, locale and exact source status labels.

**WEB05-UI-02:** As admin preview branding/content at mobile/tablet/desktop, publish then verify public live output and rollback. Validate language fallback and all 15.1.1 vocabulary render/API values. Production asset build/static delivery mechanics are Runtime/build checks, not Playwright customer oracles; use `APP_BASE_URL`, not guessed asset paths.

## 本包已物化的轻量 UI 验证

`node evaluation/run-ui-playwright.mjs` 使用真实 Chromium `page.goto('/')`：B 应返回 404；ref-answer 应呈现公共服务首页，支持中文切换、有效凭据登录和请求状态查询。结果写入 `evaluation/artifacts/web-cumulative-ui-results.json`。该 UI 是 WEB 链的可观察验收面，不等同于完整 Corteza Vue 前端。
