# FED-HEALTH-METRICS-LOCK-045

补充文件：`compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 2.6、17.10，继承 FND/SYS 健康检查与指标契约。对应 DAG `COV90-COV90-AUT-DATABASE-RECOVERY`，case `cov90-aut-database-recovery`，断言 `cov90.aut.database.outage-secrets.602`、`cov90.aut.database.recovered.603`；另覆盖 `cov90-sys-bridge-ops-database-outage.outcome`。

v16 完整 ref 为 3403 PASS，但 B 旧功能为 3367 PASS /1 ERROR：真实停 PostgreSQL 后的 /healthz 请求 15 秒无响应。健康 handler 的锁与 Ping 均已有两秒 deadline，剩余阻塞出在外层 metrics 计数器仍无界获取业务状态锁；小响应直到整个 middleware 结束才发送。Cookie 不是根因。

产品为 metrics 计数和读取使用独立互斥锁，保留计数内容、鉴权与业务状态逻辑。真实 HTTP 回归使用交付的完整 middleware、Cookie 和持续持有的业务锁：旧版三秒 client 超时 FAIL，修后健康 503 在 2.5 秒内、无秘密；同一持锁期间真实认证 /metrics 为 200，且 health 503 计数为 1。针对健康检查的 race 回归通过。两秒与 2.5 秒回归上界是本索引补充边界，不冒充原 workorder 固定时限。

修改 05 ref /06 ref，按 lineage v17 同步 06 B /07 B；v16 原始 B 产品树和评分保留历史。单测不能替代正式 case，最终成绩由 v17 完整 run.sh 确认。
