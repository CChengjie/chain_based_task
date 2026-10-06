# WEB-HEALTH-CONTRACT-007

来源：`compressed-chains/08_WEB-CUMULATIVE/R/work-order.md` 10.3、10.5；继承 `01_FND-CUMULATIVE/R/work-order.md` 5.3–5.4。DAG：`LATE-LATE-WEB-HEALTH`；case：`late-web-health`；assertion：`late.web.health`。

原 WEB 判据使用 `.db=="ok"`，与继承 FND 明确的健康 JSON 字段 `database` 冲突。WEB 10.3 要求区分数据库可用与不可用，没有把字段重命名为 db；10.5 允许未固定的实现选择。此处修正错误字段引用为 `.status=="ok" and .database=="ok"`，同时更新生成源、case、DAG 的观察说明及投影。保留 invariant 的两个条件与原声明编号、数量，不接受缺字段或错误值，也不向产品增加评测专用字段。

数据库故障的反面条件仍由累计 case `base-database-down`、`cov90-aut-database-recovery` 及相关恢复 case 执行：真实停止数据库后不得返回成功健康；503 可重试结构、敏感信息排除以及恢复健康分别验证。单次健康成功不能证明全部 10.3。产品已有真实数据库 PingContext 的有界等待，`health_deadline_test.go` 与 `health_middleware_lock_test.go` 检查超时、锁竞争和故障响应。

历史诊断 `20261005022349-77801-251131225-candidate` 保留原错误判据 FAIL；修订后须重新执行，新结果不得替代或拼接旧分数。
