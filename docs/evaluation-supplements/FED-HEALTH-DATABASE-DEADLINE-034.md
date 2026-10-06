# FED-HEALTH-DATABASE-DEADLINE-034

来源：继承 FND/SYS/DATA/AUT work-order 的 2.6 健康检查与依赖异常去敏；对应 AUT 17.10 数据库恢复。Case `cov90-aut-database-recovery`，DAG `COV90-COV90-AUT-DATABASE-RECOVERY`，断言 `cov90.aut.database.outage-secrets.602` 与 `cov90.aut.database.recovered.603`。

v14 完整 ref 运行数据库停止后，健康检查使用无 deadline 的数据库 Ping，真实请求 15 秒超时，无响应证据，判 ERROR。产品改为以实际 HTTP 请求 context 为父 context、最多两秒的 PingContext；依赖未就绪或超时返回 503 TEMPORARILY_UNAVAILABLE，错误正文不复制 DSN、密码或具体地址。两秒是本索引明确的响应边界，不是原 work-order 固定时限。未延长 evaluator 的等待预算，也未把超时算 PASS。

`health_deadline_test.go` 启动真实 TCP 接受连接但不响应 PostgreSQL 握手，使用实际 pgx 连接与真实 HTTP 健康请求，验证三秒内 503、无秘密与地址泄露。实际回归 PASS，数据库恢复仍由原真实停机/恢复 case 验证。05 ref 和 06 ref 使用同一修复，并按继承关系同步后续 B；这不认证其他任意数据库操作的超时边界。

最终边界增强：v15 完整评测暴露数据库写入者持有状态锁时，健康检查尚未进入 PingContext 就可能等待超时。现将同一两秒 deadline 同时覆盖状态锁获取和数据库 Ping，锁通过 TryLock 与有界短间隔等待获取；任一阶段超时均返回去敏 503。另有真实持锁 HTTP 回归验证三秒内结束。对应新增定位为 `cov90-sys-bridge-ops-database-outage.outcome`；原数据库停止与恢复断言保留。
