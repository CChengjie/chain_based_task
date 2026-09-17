# WEB-CUMULATIVE

本包以 FED 累计运行快照作为链式起点，提供可独立构建、启动的 B/ref-answer。`evaluation/run-playwright.mjs` 使用 Playwright APIRequestContext 检查运行可达性，并明确记录真实 City311 公共/员工/管理 UI、OIDC/SAML provider fixture 未在该压缩包中物化，不能将 adapter 启动结果冒充 UI 通过。

ref-answer 现提供可观察的轻量浏览器首页（`/`），包含公共服务导航、中文切换、SYS 登录和请求状态查询；B 按 brownfield 规则保持该新增 UI 不可用。运行 `node evaluation/run-ui-playwright.mjs` 可逐条执行 UI 验证，结果写入 `evaluation/artifacts/web-cumulative-ui-results.json`。这不是完整 Corteza Vue 前端的替代品，完整前端依赖仍需单独物化。
