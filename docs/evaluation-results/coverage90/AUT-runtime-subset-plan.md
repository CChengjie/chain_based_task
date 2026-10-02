# AUT 必要诊断子集计划

这是 12 个 AUT 代表 case 加数据库恢复链和 capture 前置闭包，**不是全量校准**。目前尚未运行。

选择 19 个实际 case；未解析 capture 0 个。明确先 database-down，再立即 database-up，再验证 initial-health。

| Case | 用途 |
|---|---|
| cmp-namespace-admin-and-staff-api | 前置控制/namespace/module/capture fixture |
| control-automation-designer-session | 前置控制/namespace/module/capture fixture |
| base-alternate-listen | 监听地址 variant 后恢复默认 listener |
| base-database-down | 停止依赖数据库并验证 outage 响应 |
| base-database-up | 立即恢复数据库及 healthy 观察 |
| base-initial-health | 恢复后独立 healthy 断言 |
| cov90-aut-module-fixture | 前置控制/namespace/module/capture fixture |
| cov90-aut-live-create-record | 实际 CREATE_RECORD 副作用和 durable execution |
| cov90-aut-live-create-record-restart | 已完成 execution 重启后保持且不重发 |
| cov90-aut-http-accepted | 真实 token 获取、POST envelope、idempotency key 与外部观察 |
| cov90-aut-http-transient | 503 重试时序与单一逻辑 effect |
| cov90-aut-http-invalid-token-then-outage | INVALID_TOKEN 重获取不消耗 503 retry budget |
| cov90-aut-http-redirect | 跨 origin redirect 的授权泄漏边界 |
| cov90-aut-oauth-revoked | /_control 撤销导致 token 获取失败且无外部 POST |
| cov90-aut-event-created | 实际 record commit、snapshot、execution 和 restart 不重放 |
| cov90-aut-enabled-gate | inactive/disabled 事件不回补，当前 enabled gate 生效 |
| cov90-aut-inflight-interrupt | 处理中真实请求，重启后 INTERRUPTED/no resume |
| cov90-aut-clock-observation | known business-clock origin 与第二次写时钟推进 |
| cov90-aut-future-under-benchmark | 业务钟尚未到期但 host clock 已过去的 schedule 不触发 |

实际调用入口等待 `EVAL_CASE_IDS` 支持；子集执行必须记录最终定义 fingerprint 和 subset 列表。
