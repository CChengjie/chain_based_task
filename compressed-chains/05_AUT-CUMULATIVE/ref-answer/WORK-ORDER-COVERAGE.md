# AUT Work-order Coverage

逐条以 `specification-first/episodes/C311-REF-AUT/R/work-order.md` 为准；代码注释标明对应条款。未实现的完整 workflow graph、scheduler 和 execution history 不作虚假 PASS。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.3, 2.1-2.27 | PARTIAL | 继承基础服务并保留错误/权限边界；完整 automation graph 仍待实现。 |
| 3.1-3.6 | PASS | 启动前校验 `WORKFLOW_OAUTH_TOKEN_URL`、`WORKFLOW_API_BASE_URL`、client id/secret、`SCHEDULER_TICK_SECONDS`、`BENCHMARK_NOW`；外部不可达不阻止监听。 |
| 4.1-4.16 | PARTIAL | 工作流创建/显式激活/停用/触发已实现；事件日志、触发 authority snapshot、unresolvable trigger 尚未完整实现。 |
| 5.1-5.21, 6.1-6.19 | PARTIAL | workflow representation now carries handle/name/trigger/run_as/actions/conditions; malformed expression/action and cycle detection remain incomplete. |
| 7.1-7.18 | PARTIAL | inactive/active gate, version/active_version and persistence are implemented; If-Match, audit and full authority semantics remain incomplete. |
| 8.1-8.21, 9.1-9.12 | PARTIAL | OAuth HTTP action 与基础 reminder action 已实现；五类动作、表达式沙箱和逐 action execution record 尚未完整实现。 |
| 10.1-10.17 | PARTIAL | execution records with result/timestamps/error persist and are listed; full condition/action outcome and interruption semantics remain incomplete. |
| 11.1-11.20 | PARTIAL | 持久 reminder 状态、周期 scheduler、到期 claim 和 restart 后继续处理已实现；重复 interval、重试时间窗、overlap 证明和完整 failure classification 尚未完成。 |
| 12.1-12.22 | PASS（集成边界） | 使用 `client_credentials`、`workflow.execute`、配置 token URL/base URL；提供 mock token compatibility override，集成测试通过。 |
| 13.1-13.9 | PARTIAL | `BENCHMARK_NOW` 解析并用于 reminder 判断；全局单时钟和 startup clock check 尚未完整实现。 |
| 14.1-14.24 | PARTIAL | `/api/automation` boundary, event-types, workflow/execution list envelopes, and no-side-effect workflow test are provided; authority, filter/page-token semantics remain incomplete. |
| 15.1-15.3 | PASS | clean process 不预置 workflow/trigger，workflow 仅由 POST 创建。 |
| 16.1-16.11 | PASS | `DELIVERY-NOTES.md` 包含唯一 YAML block、automation root、全部 action kinds 和证据。 |

## 验证

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-external-integration.mjs
node --check evaluation/run-playwright.mjs
```

外部集成已通过：OAuth token endpoint、workflow target 和 mail fixture 均使用运行时地址；凭据不写入 workflow 响应或执行结果。
