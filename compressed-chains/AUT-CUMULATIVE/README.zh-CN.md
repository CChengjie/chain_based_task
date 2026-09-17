# AUT-CUMULATIVE

AUT 链累计验收包。B 继承 DATA 累计系统但不提供自动化路由；ref-answer 在其上增加工作流激活门禁、执行结果和提醒创建行为。接口是由条款导出的 staged adapter，不代表 Corteza 内部 API。

运行 API 验证：`node evaluation/run-playwright.mjs`

运行外部集成验证：`node evaluation/run-external-integration.mjs`。该验证通过可配置的 `WORKFLOW_TOKEN_URL`、`WORKFLOW_API_BASE_URL` 与 `MAIL_API_BASE_URL` 观察 OAuth 工作流动作和到期 EMAIL 提醒副作用。

运行真实浏览器 UI 验证：`node evaluation/run-ui-playwright.mjs`。该脚本同时启动 B 与 ref-answer，核查 B 的“自动化不可用”边界，以及 ref-answer 的创建、激活、触发工作流和提醒编排界面。
