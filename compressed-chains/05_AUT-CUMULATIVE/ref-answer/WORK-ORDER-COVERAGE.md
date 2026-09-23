# AUT Work-order Coverage

逐条以 `specification-first/episodes/C311-REF-AUT/R/work-order.md` 为准；代码注释标明对应条款。未实现的完整 workflow graph、scheduler 和 execution history 不作虚假 PASS。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.3, 2.1-2.27 | PARTIAL | 继承基础服务并保留错误/权限边界；完整 automation graph 仍待实现。 |
| 3.1-3.6 | PARTIAL | 新增 WORKFLOW/scheduler/clock 输入在监听前校验，外部不可达不阻止监听；继承的 active inputs 尚未完整校验。 |
| 4.1-4.16 | PARTIAL | 工作流创建/显式激活/停用/触发已实现；事件日志、触发 authority snapshot、unresolvable trigger 尚未完整实现。 |
| 5.1-5.21, 6.1-6.19 | PARTIAL | workflow representation now carries handle/name/trigger/run_as/actions/conditions; malformed expression/action and cycle detection remain incomplete. |
| 7.1-7.18 | PARTIAL | inactive/active gate, version/active_version and persistence are implemented; If-Match, audit and full authority semantics remain incomplete. |
| 8.1-8.21, 9.1-9.12 | PARTIAL | OAuth HTTP action 与基础 reminder action 已实现；五类动作、表达式沙箱和逐 action execution record 尚未完整实现。 |
| 10.1-10.17 | PARTIAL | execution records with result/timestamps/error and `token_acquisition` persist and are listed; full condition/action outcome and interruption semantics remain incomplete. |
| 11.1-11.20 | PARTIAL | 到期 reminder 由单一持久 claim 流程处理，固定邮件幂等键防重复；并发/重载测试及下一 tick 集成检查通过。重复 interval、重试时间窗和完整 failure classification 尚未完成。 |
| 12.1-12.22 | PARTIAL | OAuth token 按 `expires_in` 缓存/到期重取；`INVALID_TOKEN` 触发一次重取和同键重发，第二次失效终止，重取失败不再调用目标；execution 记录 `REUSED`/`ACQUIRED`/`FAILED`。`client_credentials`+`workflow.execute`、稳定 `Idempotency-Key`、严格三字段请求体和禁止跨 origin redirect 已测试。尚缺按声明的 path/body 执行、完整响应/连接错误分类及 scheduler 重试预算，不能判 PASS。 |
| 13.1-13.9 | PARTIAL | `BENCHMARK_NOW` 解析并用于 reminder 判断；全局单时钟和 startup clock check 尚未完整实现。 |
| 14.1-14.24 | PARTIAL | `/api/automation` 仅向有 workflow 权限的会话开放 `event-types`，其他路径为 typed 404；列表改置于 `/api/v1/admin/...`。完整 CRUD、授权范围、过滤/分页和测试事件语义仍未完成。 |
| 15.1-15.3 | PASS | clean process 不预置 workflow/trigger，workflow 仅由 POST 创建。 |
| 16.1-16.11 | PARTIAL | `DELIVERY-NOTES.md` 有 YAML block，但 `action_kinds` 尚未列齐五种，active inputs 与实际 served roots 也未完整对应。 |
| 17.1-17.11 | UNVERIFIED | 仅运行了本地 OAuth/邮件 fixture，未执行完整 City services、PostgreSQL 恢复、证书信任和容器重建场景。 |

## 验证

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-external-integration.mjs
node --check evaluation/run-playwright.mjs
```

外部集成已通过：OAuth token endpoint、workflow target 和 mail fixture 均使用运行时地址；凭据不写入 workflow 响应或执行结果。

本轮增加 `go test ./cmd/app -race`：检查 OAuth token/幂等请求体、禁止带 token 跨 origin redirect、到期 reminder 并发/重载后只发送一次。外部集成额外等待一个 scheduler tick，确认不会再次送信。

续修验证：`go test ./cmd/app`、`go test -race ./cmd/app` 覆盖 token 复用、过期重取、`INVALID_TOKEN` 单次重发/二次终止、重取失败时不重复发送目标请求。第 12 节仍为 `PARTIAL`，因为目前 HTTP action 只调用固定 `/accepted` 路径，尚未消费 workflow action 的声明字段和完整重试语义。
