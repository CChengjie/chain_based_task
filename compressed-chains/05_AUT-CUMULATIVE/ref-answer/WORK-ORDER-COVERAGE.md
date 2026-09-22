# AUT Work-order Coverage

逐条以 `specification-first/episodes/C311-REF-AUT/R/work-order.md` 为准；代码注释标明对应条款。未实现的完整 workflow graph、scheduler 和 execution history 不作虚假 PASS。

| 条款 | 结果 | 证据 |
| --- | --- | --- |
| 1.1-1.3, 2.1-2.27 | PARTIAL | 继承基础服务并保留错误/权限边界；完整 automation graph 仍待实现。 |
| 3.1-3.6 | PASS | 启动前校验 `WORKFLOW_OAUTH_TOKEN_URL`、`WORKFLOW_API_BASE_URL`、client id/secret、`SCHEDULER_TICK_SECONDS`、`BENCHMARK_NOW`；外部不可达不阻止监听。 |
| 4.1-4.16 | PARTIAL | 工作流创建/显式激活/停用/触发已实现；事件日志、触发 authority snapshot、unresolvable trigger 尚未完整实现。 |
| 5.1-5.21, 6.1-6.19 | PARTIAL | 基础 workflow validation、重复句柄和状态门控已实现；条件表达式、动作图校验、cycle detection 尚未完整实现。 |
| 7.1-7.18 | PARTIAL | inactive/active gate、版本计数和持久化已实现；完整 active_version、If-Match、审计和并发语义尚未实现。 |
| 8.1-8.21, 9.1-9.12 | PARTIAL | OAuth HTTP action 与基础 reminder action 已实现；五类动作、表达式沙箱和逐 action execution record 尚未完整实现。 |
| 10.1-10.17 | PARTIAL | 触发执行计数持久化；规范要求的 execution representation/history 尚未完整提供。 |
| 11.1-11.20 | FAIL | 当前 reminder 是同步 API，尚无持久 scheduler、overlap claim、retry timing 和 restart catch-up。 |
| 12.1-12.22 | PASS（集成边界） | 使用 `client_credentials`、`workflow.execute`、配置 token URL/base URL；提供 mock token compatibility override，集成测试通过。 |
| 13.1-13.9 | PARTIAL | `BENCHMARK_NOW` 解析并用于 reminder 判断；全局单时钟和 startup clock check 尚未完整实现。 |
| 14.1-14.24 | PARTIAL | workflow create/get/activate/deactivate/trigger/reminder 路由可用；完整 automation boundary/list/test/filter contract 尚未实现。 |
| 15.1-15.3 | PASS | clean process 不预置 workflow/trigger，workflow 仅由 POST 创建。 |
| 16.1-16.11 | PARTIAL | 覆盖文件和外部集成脚本已补充；交付说明 YAML 尚待补齐。 |

## 验证

```text
(cd ref-answer/customer-system && go test ./...)
node evaluation/run-external-integration.mjs
node --check evaluation/run-playwright.mjs
```

外部集成已通过：OAuth token endpoint、workflow target 和 mail fixture 均使用运行时地址；凭据不写入 workflow 响应或执行结果。
