# FED-AUT-CLOCK-HTTP-002：累计 AUT 时钟回退与真实 HTTP 边界

唯一索引：`FED-AUT-CLOCK-HTTP-002`。

补充对象：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md`；由 `06_FED-CUMULATIVE` 继承。要求没有放宽。

| 原文定位 | DAG / evaluation 节点或 case | 判断方式与边界 |
| --- | --- | --- |
| 13.9、13.9(a) | `COV90-COV90-AUT-CLOCK-ROLLBACK-STARTUP` / `cov90-aut-clock-rollback-startup` | Relational：产品已经存储的服务端时钟读数，重启时 `BENCHMARK_NOW` 早于它则在监听前输出 `config_invalid`、`input=BENCHMARK_NOW` 并非零退出。相等、等价时区和更晚时间可启动。 |
| 13.9(b) | 同一时钟合同；`TestAUTClockChecksLegacyGeneratedMetadataNotBusinessDates` | Invariant：未来 schedule 日期、record 中的用户日期不能导致时钟回退拒绝。历史 snapshot 只读取明确服务端生成的 workflow 创建/更新、execution 开始/结束时间；不递归扫描业务 JSON。 |
| 13.8；FND 5.7、11.9 | `TestAUTClockPreflightWorksWithoutDatabaseAndBeforeRestore` | 空 `BENCHMARK_NOW` 视为未设置。独立原子持久时钟水位保留在产品数据卷，即使数据库暂时不可用也能先检查；历史 DB 查询最长 2 秒，数据库恢复和 health 503 流程保持异步。 |
| 11.8–11.12、12.11、12.15(b)、10.12、10.15 | `cov90-aut-http-outage` / `TestAUTHTTPOutageBudgetTimingAndDurableHistory` | Relational：真实 HTTP 503 `TEMPORARILY_UNAVAILABLE` 最多三次，间隔至少 1 秒、5 秒；三个请求共用非空 idempotency；OAuth 获取一次；重载产品持久状态后仍是 FAILED、3 次、真实错误和结束时间。 |
| 12.8、12.9、12.16(b)、11.13、12.18 | `cov90-aut-http-invalid-client`、`cov90-aut-http-insufficient-scope`、`cov90-aut-http-unclassified-400`、`cov90-aut-http-unclassified-500`、`cov90-aut-http-redirect` | Exact + Relational：终止类 HTTP 响应实际只发一次；302 不跟随；保留 INVALID_CLIENT/INSUFFICIENT_SCOPE，其余非约定状态归 HTTP_REJECTED。 |

实现放在 05/ref 和 06/ref 的 `cmd/app/aut_clock.go`。`main.go` 在打开 HTTP listener 前执行有界预检查，每次真实状态提交前记录服务端业务时钟水位。水位文件使用 0600、同步、原子重命名；写入错误保留为实际状态错误，不伪造提交成功。

本轮证据定位：全量 `20261003180518-41266-214634405-candidate` 中 AUT HTTP observation FAIL 主要是上游认证前置失败：同 case 中 create、activate、history 均 SKIPPED，observer 仍读取空 calls。修复前置后须重新执行全链，不能用新增 Go 单元测试代替全量 evaluator 得分，也不能把这些 SKIPPED 计为通过。

新增真实 HTTP 回归是产品测试，未改变 evaluation 断言或将失败状态转为 PASS。历史快照缺少独立水位且数据库和旧 JSON 同时不可访问时，无法从无证据推断它过去的服务端读数；新版本会在每次存储变更时同时保留卷上的时钟水位。

另修复真实缺口：token endpoint 的连接失败原来直接终止，违反 11.16(a)、12.18。现在 token 连接失败与 target 连接失败共享整个 action 的两次重试预算，按 1 秒、5 秒重试；token 获取请求永远不计入 `attempts`。已收到的 OAuth 401/403 等 HTTP 响应不重试。`TestAUTTokenConnectionFailuresShareActionRetryBudget` 用真实服务端断开连接两次，第三次获得 token，target 再返回 503；验证 3 次 token 请求、只有 1 次 target 请求且终止，不额外扩大预算。

验证：05/ref 与 06/ref 的全部 `TestAUT` 均通过 `go test -race`（各约 18 秒），包括原有条件/写入/循环依赖/执行调度/版本/dedup 和本轮新增真实 HTTP、时钟测试。外部 mock 专用测试未指定 URL，因此按原约定未执行；它不作为本轮全量分数的证据。
