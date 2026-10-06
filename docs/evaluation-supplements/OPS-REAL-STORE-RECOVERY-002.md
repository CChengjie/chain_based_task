# OPS-REAL-STORE-RECOVERY-002：真实存储恢复与边界索引

本索引补充测试程序和参考实现选择，不改变客户要求。适用文件为 `specification-first/episodes/C311-REF-OPS/R/work-order.md` 以及 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md`；附件为 `specification-first/episodes/C311-REF-OPS/annexes/operations-delivery-contract.md`。DAG 为 `compressed-chains/10_OPS-CUMULATIVE/R/contract-dag.yaml`。下面编号在本文件中唯一，DAG source-obligation 使用 `10_OPS-CUMULATIVE#定位`。

| 唯一编号 | Workorder 定位 | DAG 执行节点 / assertion | 补充观察与期望 | 判断方式 |
| --- | --- | --- | --- | --- |
| OPS-REAL-STORE-RECOVERY-002-01 | 3.7、3.11(b)；附件3.9 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP / postgres；LATE-LATE-10_OPS-CUMULATIVE-RESTORE / records | 必须真正从 PostgreSQL 导出并恢复全部产品表。不能将旧JSON文件改名postgres便认为是数据库备份。具体格式保持开放；reference选择PG custom dump，fixture通过真实目标恢复后比较语义。 | Relational / Normalized |
| OPS-REAL-STORE-RECOVERY-002-02 | 3.8、3.11(c) | 同上 / attachments | 实际上传文件 bytes 与 metadata 均恢复。参考实现备份真实挂载附件目录，metadata随PG恢复；不得只看归档中是否有目录名。 | Exact / Relational |
| OPS-REAL-STORE-RECOVERY-002-03 | 3.9、3.11(e)、3.11(f) | 同上 / recovery、workflows | PostgreSQL内实际队列、提醒、workflow、integration mapping关系恢复；单独recovery/state.json只作为独立索引，不能替代真实PG恢复。 | Relational |
| OPS-REAL-STORE-RECOVERY-002-04 | 3.10 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP / secrets | 全部解压成员及嵌套存储归档不得含runtime-only真实canary。备份不包含Compose env/config；PG持久password hash和产品session属于敏感产品状态，不能据此误判runtime-only泄露。 | Invariant |
| OPS-REAL-STORE-RECOVERY-002-05 | 3.12 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP / failure | 缺失/不可用真实store时非零且不新建完成归档；必须检查最终目的文件。参考实现使用private temporary+atomic rename，失败仍恢复原产品应用。 | Exact / Invariant |
| OPS-REAL-STORE-RECOVERY-002-06 | 3.13 | LATE-LATE-10_OPS-CUMULATIVE-RESTORE / failure | 坏gzip、manifest被篡改、重复/未知成员、unsafe附件路径或symlink均拒绝；另测有效manifest和PGDMP头但损坏PG内容，由真实pg_restore拒绝，产品保持停止，不能报告ready。该分区属于观察程序，不规定所有实现的错误码。 | Invariant / Relational |
| OPS-REAL-STORE-RECOVERY-002-07 | 3.6、3.11；附件1.15、3.17 | LATE-LATE-10_OPS-CUMULATIVE-RESTORE / command、accounts、records、audit | 只能在明确隔离干净目标恢复，真实账号ID、业务ID、audit fact、文件byte和恢复关系跨store对比。参考实现选择拒绝已存在PG表或附件的目标，属于实现策略，不把这一约束添加给其它候选。 | Relational |

参考实现入口：10 `ref-answer/customer-system/backup`、`restore` 和 `verification/ops_archive.py`。独立真实存储回归：`python3 verification/test_ops_archive.py`，只创建唯一隔离Compose项目，最终删除自己创建的项目及卷。回归使用真正PostgreSQL和挂载文件，不伪造docker执行结果；它验证命令实现，不能代替本节点完整产品API评价。

等待120秒是本地回归单条操作停止预算，不是新增客户SLA。参考实现备份时停应用，以冻结跨PG和文件的snapshot；恢复跨PG和附件失败后不启动应用。跨主机存储、独立外部对象存储以及中途断电恢复仍在DELIVERY-NOTES限制中记录；本轮不声称覆盖所有可能故障语义。

## 受控业务时钟补充

**OPS-REAL-STORE-RECOVERY-002-08** 对应 workorder 3.4、3.11、3.13，DAG `LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE` 的 restart 与 `LATE-LATE-10_OPS-CUMULATIVE-RESTORE` 的 command/accounts/workflows：实际运行的业务时钟会前进，重启不能重用比已提交状态更早的固定启动时间。参考运维命令在有效 supplied `BENCHMARK_NOW` 下读取真实 PostgreSQL 的 server/session high-water、workflow 与 execution 时间，通过本地 monotonic elapsed 推进；使用私有 Compose override 仅重建应用，不改源配置。未提供受控时钟则继续真实host clock。恢复输入明确早于归档记录的原启动baseline、或格式无效，仍必须拒绝。该程序属于时钟连续性观察与实现策略，不新增业务时区或客户SLA；不能取消普通产品启动的rollback检查。

实际产品回归 `verification/test_ops_archive_product.py` 使用普通API创建真实workflow，再备份、验证源重新可读、恢复到新PG/卷，持原账号session验证目标账户及workflow。判断方式为 Relational，并以 Exact 判断故意无效/早期输入非零。数据库 RFC3339Nano 向Python微秒转换采用向上舍入，避免人为退回已提交instant。该回归补充先前只有host-clock存储验证的缺口。
