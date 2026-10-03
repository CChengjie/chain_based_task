<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-01/expected-results.md -->
# WEB-01 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB01-UI-01 | All named surfaces navigate; locale and refresh continuity match clauses; missing translation uses English; unsaved-edit warning semantics preserve/discard correctly. | Lost session/route/saved state or valid input; wrong language persistence; stale/deleted route displays unrelated content. |
| WEB01-UI-02 | Named journey is keyboard-operable, visibly focused, labeled, errors are associated/summarized, async status announced, route focus moves to main landmark, and viewport remains within supported width. | Keyboard trap/unreachable control, missing focus/error semantics, unannounced change, or horizontal document overflow. |

WCAG 2.2 AA is the normative target; an automated scan alone is insufficient evidence. Do not impose an unmentioned framework, route pattern, component library, or pixel-perfect layout. Browser/OS minimum matrix is 6.3.1 and must be verified across supported clients in final suite. Final-ref: `Browser compatibility`, `Browser compatibility`, `Runtime and preservation`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-02/expected-results.md -->
# WEB-02 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB02-ADMIN-01 | Platform-admin can preview/save/manage named objects; public view changes only after publish; history/rollback and responsive previews work; non-admin is denied. | Draft leaks, publish has no effect, rollback not restored, required object unsupported, or unauthorized access succeeds. |
| WEB02-ID-01 | OIDC/SAML outcomes follow 7.5/11.3; email-match linking waits for explicit confirmation; invalid claims do not create/change accounts; logout ends local session. | Silent account linking, invalid identity creates account, logout leaves session valid, or wrong role/scope outcome. |

Do not score generic Corteza API-gateway configuration, screen names, provider setup UI, or internal role storage absent a source clause. Exact admin credentials come from the task runtime; do not hardcode assumed values. Final-ref: `Configuration and administration`, `Authentication and role scope`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-03/expected-results.md -->
# WEB-03 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB03-PORTAL-01 | Form exposes required controls; successful submit yields exactly one request/number/confirmation; lookup privacy behavior identical for mismatches; attachment/geocode failures preserve data and have no partial request. | Duplicate create, mismatched lookup reveals whether ID/email matched, invalid attachment creates a request, or failed geocode clears valid entries. |
| WEB03-STAFF-01 | Queue filters and detail reflect role/scope; valid action updates specified state/history/audit/notification; invalid state transition leaves request unchanged. | Unauthorized control/action succeeds, state/history diverge, or invalid action partially mutates. |

Check every exact field/status/error against cited clauses; do not add unsourced validation rules, record routes, builder widgets, or chart types. External fixture messages/orders and durable state are part of the oracle; UI toast alone is insufficient. Final-ref: `Resident request lifecycle`, `Resident request lifecycle`, `Staff request lifecycle`, `Authentication and role scope`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-04/expected-results.md -->
# WEB-04 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB04-WF-01 | Named workflow view supports required authoring/activation/history and preserves history; access follows role. | No activation gating, missing required execution fields, history erased, or unauthorized workflow access. |
| WEB04-WF-02 | Authorized HTTP action uses configured OAuth connection, target accepts when valid, execution log exposes status/failure, secret stays masked, admin can revoke/replace. | No target effect/log, wrong auth outcome, secret disclosed, or non-admin can replace connection. |
| WEB04-PREREQ-01 | Generic Discovery is excluded from City311 score. | Assigning source coverage to invented discovery surface. |

Exact target results use 11.4.4 (403/401/503) and 11.4.3 (202), not guessed workflow endpoint behavior. Conditional workflow action families in 7.3.2 are MAY. Final suite: `Customer-system integrations`, `Authentication and role scope`, `Reports, exports, audit and privacy`.

<!-- source: /Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde-push/benchmark/authoring/ref-reconstruction/behavior-validation-v1/nodes/C311-REF-WEB-05/expected-results.md -->
# WEB-05 expected results

| Scenario | Pass oracle | Fail oracle |
|---|---|---|
| WEB05-UI-01 | Supported clients complete same supported workflows with equivalent server-visible outcomes; viewport/keyboard constraints hold; fixed labels and vocabulary match. | Any client cannot complete workflow, server result diverges, overflow/hide blocks action, or status/API values differ. |
| WEB05-UI-02 | Brand/content preview-publish-rollback and language behavior match source; required translations/fallback and status values correct. | Draft leaks live, rollback fails, missing translation has no English fallback, or wrong source-fixed label. |
| WEB05-RT-01 | App is publicly reachable after declared startup and required health contract passes. | Browser app unavailable or readiness false. Bundler/assets topology alone is not scored. |

Do not claim matrix coverage for browsers/devices not actually executed. Newer browser compatibility in 6.3.3 is SHOULD. No particular static server, console branding, font rendering engine, build identity, or file path is mandated. Final ref: `Browser compatibility`, `Configuration and administration`, `Browser compatibility`, `Runtime and preservation`.
# UI 验收（run-ui-playwright.mjs）

| 候选系统 | 条目 | 预期 |
|---|---|---|
| B | WEB-CUM-UI-01 | 根路径 HTTP 404，表示 WEB UI 尚未加入 B |
| ref-answer | WEB-CUM-UI-01 | `/` HTTP 200，出现 Corteza City311 和公共服务导航 |
| ref-answer | WEB-CUM-UI-02 | 点击中文后 `lang=zh-CN`，标题变为“提交公共服务请求” |
| ref-answer | WEB-CUM-UI-03 | 使用 `staff@example.test` / `correct-password` 登录，显示“登录成功” |
| ref-answer | WEB-CUM-UI-04 | 查询 `SR-2026-00041` 显示已找到请求 |

