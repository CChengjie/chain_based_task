# OPS-QUIESCENT-BASELINE-006

唯一补充索引：006。补充文件为 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md` 的3.1–3.4，以及 `specification-first/episodes/C311-REF-OPS/annexes/operations-delivery-contract.md` 的1.14–1.15、3.15–3.19、3.23–3.24。本文件明确评测夹具的稳定基线边界，不修改客户要求，不将准备动作计作产品PASS。

| 原要求 | 对应DAG节点 / observable | 判断方式与期望 |
| --- | --- | --- |
| 3.2：accepted public dataset仅初始化一次 | `LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE` / `late-10_ops-cumulative-seed-migrate.seed.observable` | Exact + Relational：实际供给的seed/timezone身份保持一致；普通异步夹具准备完成后捕获完整业务状态，重复真实provision不得增加或丢失已接受业务数据。此断言仍不认证全部公共种子条目的语义完整性。 |
| 3.3：迁移保留accepted identifiers与records | 同节点 / `.migration.observable` | Relational：在稳定基线后重做真实已声明启动迁移；普通业务读取和完整PostgreSQL业务投影均保持一致。 |
| 3.4：仅重启application保留持久存储状态 | 同节点 / `.restart.observable` | Relational：保留真实数据库和附件卷，仅重启应用；就绪后业务读取及严格SQL投影保持一致。 |

## 为什么需要这个边界

第八轮完整运行的seed/migrate/restart三条关系断言均FAIL，restore八条和outage两条均PASS。保存的seed-before私有profile中存在一个真实 `record.created` 待处理AUT事件，其目标为本次通过普通CMP FILE API准备的真实记录。AUT后台按供给的 `SCHEDULER_TICK_SECONDS=1` 正常消费该事件。把“刚创建记录、事件尚未消费”的SQL当作之后必须逐字相同的基线，会把正常后台推进误计为重启或迁移破坏。

独立复现使用第八轮真实PostgreSQL/附件归档，在新隔离项目中恢复，并重建该seed-before完整业务快照；重建结果逐字段与原业务投影一致。保持原Go源码和正常AUT worker，观察到一个既有 `record.created` 事件被消费，`values` 中一个 `aut.event.<key>` 删除，单调时钟正常推进；其它业务字段不变，公开seed身份不变。事件与真实FILE记录关联已核对。归档SHA256为 `44482a0c6dea683198ba288e9bda5972c96fcef39d8452fc7c8da7ee6d08bcdb`；安全诊断为 `/tmp/ops-cumulative-seed-real-diagnosis.json`，无业务原文或凭据，产品源码未改、独立资源cleanup=0。复现缺少原外部provider，不是正式evaluation成绩；它确认了待处理事件消费这一具体差异，不能据此断言原三次比较的全部操作数均成功。

## 稳定基线的规则

通过普通产品API创建accepted记录、附件、workflow和恢复关系后，让正常后台worker完成已就绪的夹具事件。准备工具只能读取本次owned PostgreSQL，不能删除事件、改写业务状态、停止调度，或制造仅供评测使用的产品成功接口。

稳定等待应有单调总预算20秒，单次SQL读取最多2秒；轮询间隔0.25秒。在全部 `aut.event.*` inbox为空，且现有 `BUSINESS_SQL` 投影连续完全相等至少3秒后，再捕获用于后续关系比较的基线。初始operational baseline与后续archive baseline分别独立有界观察；20秒是夹具准备预算，不是产品SLA。超预算、SQL不可用或状态持续变化时保留FixtureBlocked，不能跳过检查后仍算PASS。实现与回归证据由新的来源冻结及运行报告核验；本文件本身不证明工具已经实现。阶段观察另记录control退出码、health状态、普通表示相等与SQL相等的独立布尔结果，以及基线间差异的字段类别、类型和计数；动态ID仅保留SHA，不保存业务原文或凭据。原seed/migration/restart合取判断条件保持不变。

2099未来队列、提醒和外部映射继续原样保留，不能把未来待恢复工作当作必须消费的事件。后续provision/migrate/restart、backup/restore和outage仍使用严格 `BUSINESS_SQL` 比较。归一化集合保持OPS-OWNED-STORE-OBSERVATION-004所列的sessions/session_times/fed_issued/fed_activity及 `aut.clock.server_high_water`，不忽略AUT事件、业务计数器、邮件、records、audit或其它业务字段。后续观察到真实变化仍FAIL。

回归应覆盖：正常worker消费真实FILE创建事件后形成稳定基线；持续未消费事件在预算内不能获得基线；短暂无事件但SQL继续变化不能获得基线；2099未来队列/提醒不被消费或剔除；取得基线后人为业务变化仍被严格比较发现。准备与稳定等待没有业务PASS信用，最终通过率只来自同一冻结版本的正式完整执行。

## 实际累计夹具的helper验证

实现后的 `ops_quiescent_baseline.py` 已在上述真实累积归档重建的独立PG/app上验证。原seed-before业务投影精确一致且存在1个pending事件，保持正常AUT tick=1；helper执行9次实际SQL读取，总耗时4.533秒，连续严格稳定3.244秒后返回，pending事件数为0。返回baseline与紧接着的第二次实际SQL一致；原1个未来queue和2个reminders逐字保留，其它非values业务字段不变。只观察到正常worker消费一个 `record.created` 和单调时钟推进，没有由观察器删除或改写事件。安全结果 `/tmp/ops-cumulative-quiescent-helper-real-result.json`，源码未改、真实restore与独立cleanup退出均0。

这证明helper在真实累计数据上执行了规定的有界稳定观察；不证明下一轮正式full已经通过，也不为该诊断提供业务PASS信用。正式成绩仍需新的完整ref及B旧scope证据。
