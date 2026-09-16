# CMP 累计验证报告

执行器：`evaluation/run-playwright.mjs`。B 为 SYS ref 的前序基线，ref-answer 在其上增加 CMP 需求行为。

| ID | 条款范围 | 预期 | B | ref |
|---|---|---|---|---|
| CMP-B-01 | CMP-05 API 前置行为 | 未实现 CMP 路由返回 404 | 404 PASS | - |
| CMP-R-01 | 11.6 服务请求必填幂等键 | 422 + VALIDATION_ERROR | - | 422 PASS |
| CMP-R-02 | 11.6 创建与唯一性 | 201，含 id/request_number/status/channel/origin | - | 201 PASS |
| CMP-R-03 | 9.6 自定义字段定义 | 200，返回 fields 集合 | - | 200 PASS |

## 浏览器 UI 验证（新增）

执行器：`evaluation/run-ui-playwright.mjs`，采用真实 Chromium `page.goto` 与表单操作。

| ID | 可观察行为 | 预期输出 | 实际结果 |
|---|---|---|---|
| CMP-B-UI-01 | 打开基线 Compose 工作区，并请求 CMP 服务请求接口 | 工作区页面可打开；新增接口为 HTTP 404 | PASS |
| CMP-UI-01 | 打开 ref 工作区并检查命名空间、服务类型、摘要、描述、邮箱控件 | 所有控件存在且可交互 | PASS |
| CMP-UI-02 | 通过 UI 提交服务请求并刷新列表 | HTTP 201；结果区显示确认；请求表出现 request number/status/channel | PASS |
| CMP-UI-03 | 切换自定义字段视图，保存必填 TEXT 字段 | HTTP 201；保存字段名称和类型在页面可见 | PASS |

本次 UI 证据仍是压缩链的可运行验收界面，不宣称完整 Corteza Vue 前端或完整 WCAG 2.2 AA。CMP-01～04 中附件、地理编码、员工队列、状态流转和辅助技术审查仍需在真实门户/员工应用物化后补充。
