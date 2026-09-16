# WEB/C311/RPT/OPS/FIN 外部 Mock 对接审计

审计对象：各累计链 `ref-answer/customer-system` 与仓库内
`external-customer-mock` 的行为契约（CivicWorks 工单、callback、legacy 边界）。

## 方法与证据边界

- 对五个 ref-answer 分别执行 `go test ./...`，结果均为通过（仅表示 Go 包可编译，目录中没有产品行为单元测试）。
- 执行各链 `evaluation/run-playwright.mjs`，记录真实 HTTP 状态和响应体。
- 静态检查 `cmd/app` 是否存在外部 HTTP client、可配置的 Mock base URL、Bearer/run-id 注入和 HMAC callback 处理。
- 不把 `reference-slice` 中的 Corteza 源码、内部 staged 路由或测试脚本当作外部系统交互证据。

## 结果汇总

| 链 | 可启动/脚本结果 | 与 external-customer-mock 的真实出站调用 | 结论 |
|---|---|---|---|
| WEB | runtime PASS；UI_NOT_AVAILABLE | 未发现 `http.Client`/`NewRequest`/Mock URL；仅内部 recovery callback | 部分满足。真实公共/员工 UI、OIDC/SAML 和 CivicWorks 均未验证 |
| C311 | ref staged 场景可运行；脚本固定 500ms 等待可能 ECONNREFUSED | `/api/v1/civicworks/assign` 直接构造 `WO-<request_id>`，没有调用 Mock 工单 API，也没有验证 callback | 缺失外部对接 |
| RPT | RPT 脚本 4/4 PASS（空报告和空 CSV） | 报告数据由本地状态返回；没有 CivicWorks/邮件/地图出站调用 | 仅报告骨架通过，外部一致性未满足 |
| OPS | ref OPS-CUM-01..07 7/7 staged PASS | `/api/v1/ops/recovery/callback` 是内部接收路由；无 Mock callback 投递、重试、delivery/redelivery 对接 | 部分满足，恢复语义未闭环 |
| FIN | smoke 200（request/automation/report） | FIN-CUM 标记 `CODE_NOT_MATERIALIZED`；无外部 Mock 调用或组合工作流验证 | 未满足最终验收 |

## 关键证据

- C311/RPT/FIN 的 `cmd/app/11_data.go`：`/api/v1/civicworks/assign` 返回 `201 {"status":"ASSIGNED","work_order_id":"WO-..."}`，未读取 `CIVICWORKS_BASE_URL` 等配置。
- WEB/OPS 的 `cmd/app/10_ops.go`：`/api/v1/ops/recovery/callback` 仅在本地 `state.values` 去重并记录 audit，不产生对外请求。
- CivicWorks Mock 契约要求调用方提供 Bearer token、`X-Benchmark-Run-Id`、幂等键，处理 `409 IDEMPOTENCY_CONFLICT`、`503 TEMPORARILY_UNAVAILABLE`，并验证 callback 的 HMAC、event/version 和重试。上述字段在五链 ref-answer 的出站代码中均不存在。
- RPT artifact：`RPT-CUMULATIVE/evaluation/artifacts/rpt-results.json` 实际 `items=[]`、CSV 仅表头，不能证明跨系统数据一致性。
- FIN artifact：`FIN-CUMULATIVE/evaluation/verification-report.zh-CN.md` 明确仅 staged smoke；`MATERIALIZATION-BLOCKED.md` 状态为 `CODE_NOT_MATERIALIZED`。

## 必须修补的行为

1. 为 C311 及后续组合链增加 `CIVICWORKS_BASE_URL`、token、run-id、webhook secret 配置，并通过真实 HTTP client 调用 `/api/v1/work-orders`；将外部 `work_order_id/status/version` 持久化到请求历史。
2. 实现 callback receiver：校验 exact body 的 HMAC-SHA256、event_id/version 单调性和重复事件幂等；记录 delivery attempt，并让 2xx/4xx/5xx 结果可由 evaluator 观察。
3. 将地图、邮件、legacy（IPS/Treekeeper/User Fee/MUNIS）调用改为可注入 base URL；当前本地返回值只能作为离线单元 fixture，不能替代外部 Mock 合约。
4. 将 RPT/FIN 的空数据 smoke 扩展为“创建请求 -> CivicWorks 工单 -> callback/状态映射 -> 报表/CSV”闭环，并保存 Playwright 原始响应和 fixture snapshot。
5. 修复 C311 `run-playwright.mjs` 的固定 `sleep(500)`，改为轮询 `/healthz`，避免启动竞态造成假性连接拒绝。

在完成上述修补并通过真实双进程（ref-answer + external-customer-mock）Playwright 验证前，五链只能标注为“可运行 staged adapter”，不可标注为满足外部客户系统需求。
