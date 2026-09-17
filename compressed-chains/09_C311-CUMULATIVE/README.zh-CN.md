# C311-CUMULATIVE

C311 请求生命周期累计验收包。B 使用 AUT 累计前序能力但不暴露服务请求提交 API；ref-answer 增加认证、请求号/默认来源、幂等重放和读取投影。

运行 API 验证：`node evaluation/run-playwright.mjs`。运行浏览器 UI 验证：`node evaluation/run-ui-playwright.mjs`。

UI 提供公共服务请求提交和状态查询页面，使用稳定的 `data-c311-*` 选择器，并通过同一 HTTP 接口验证 B 的增量缺失与 ref-answer 的成功行为。该页面是压缩包中的可运行验收 UI；完整 Corteza Vue UI 仍需按依赖闭包单独构建。
