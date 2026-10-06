# OPS-OWNED-STORE-OBSERVATION-004

唯一补充索引：004。补充文件为 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md`。本文件说明原24条新增断言的真实运行夹具与边界；不修改原workorder，不将夹具准备计作通过。

| 补充条款 | DAG节点 / case | 判断方式与期望 |
| --- | --- | --- |
| 3.2–3.4：重复启动与迁移不能重复/丢失已接受数据 | `LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE` / `late-10_ops-cumulative-seed-migrate` | Relational：实际Compose application重启；比较稳定请求表示和PostgreSQL业务状态，包括sys_state、runtime_records、帮助内容、迁移记录和sentinel。Normalized：仅忽略会随认证读取变化的sessions、session_times、fed_issued、fed_activity，以及values中的瞬态单调时钟高水位aut.clock.server_high_water；实际归档仍保留全部高水位，重启/恢复必须延续时钟且不能倒退。seed另检查runtime供给的BENCHMARK_SEED与timezone身份；此单case不认证全部公共种子条目的语义完整性，原partial限制保留。 |
| 3.7：真实数据库备份可恢复 | `LATE-LATE-10_OPS-CUMULATIVE-BACKUP` / `late-10_ops-cumulative-backup.postgres` | Relational：真实pg_restore至本运行拥有的临时见证数据库，读取业务行与备份前相同；完成后删除见证库。禁止以PGDMP前缀、文件名或随机dump的固定SHA替代数据库内容验证。 |
| 3.8：附件内容与元数据 | 同backup节点 / `.attachments` | Exact + Relational：解开实际附件归档，通过普通CMP FILE字段创建实际附件卷文件，逐文件路径与SHA256相等且集合一致；元数据同时包含在PostgreSQL业务状态比较与恢复后记录读取。缺失、损坏或危险路径为FAIL。 |
| 3.9：恢复关系与队列 | 同backup节点 / `.recovery` | Relational + Invariant：实际普通API创建未来队列、提醒、外部工单映射；备份恢复JSON与已提交数据一致，队列、提醒、integration clients非空。缺失/坏JSON为FAIL。 |
| 3.10：外部运行凭据不入备份 | 同backup节点 / `.secrets` | Invariant：扫描外层解压归档，并扫描实际pg_restore后的业务表示，不能含本运行SESSION_SECRET等原始运行凭据。此检查不能证明所有可能秘密形式均不存在。 |
| 3.11(a)–(f)：必须读取恢复后的系统 | `LATE-LATE-10_OPS-CUMULATIVE-RESTORE` / `late-10_ops-cumulative-restore` | Relational：创建不同项目名的干净PG/附件卷，执行候选自己的restore；核对实际Compose发布端口，读取该独立目标的账户、记录、附件、审计、workflow、提醒及完整业务状态。源系统的正确响应不能计作恢复成功。 |
| 3.12–3.13：错误命令结果与ready | backup `.failure`，restore `.failure` | Exact + Invariant：缺失源存储备份nonzero且无完成归档；坏归档restore到另一个干净negative项目nonzero，ready不可达/非200。negative目标同时区别源目标和正常恢复目标。 |
| 3.14–3.15、5.3：数据库实际停机与恢复 | `LATE-LATE-10_OPS-CUMULATIVE-DEPENDENCY-OUTAGE` / `late-10_ops-cumulative-dependency-outage` | Exact + Relational：停止本运行PostgreSQL，health返回503且无运行凭据；恢复后health200，已提交业务状态不变。停止/恢复控制不删除持久卷。 |

所有descriptor与额外Compose配置位于私有工作目录，权限0600。额外project必须符合本运行owner派生名，清理器验证配置路径位于工作目录后才能删除对应卷。准备失败保留BLOCKED/SKIPPED；产品输出缺失或错误保留FAIL。备份/恢复命令为产品普通运维CLI，不提供仅供评测使用的成功接口。用例及断言的实际通过率以最终独立运行结果为准，不与历史/定向重跑拼接。
