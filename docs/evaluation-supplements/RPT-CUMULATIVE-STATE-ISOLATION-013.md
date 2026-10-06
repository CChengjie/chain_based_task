# RPT-CUMULATIVE-STATE-ISOLATION-013

补充源文件：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md`，1.2、2、10 中的累计功能与验证要求；继承 SYS 发布内容、帮助内容、密码策略及跨重启持久化要求。

对应 evaluation DAG/case：`cov90-sys-bridge-admin-rollback-no-history`、`cov90-sys-bridge-help-lifecycle`、`cov90-sys-bridge-ops-changed-state-persistence`，以及 AUT module fixture 与 deleted-action 拒绝测试。没有新增或放宽业务断言。

07 迁移评测配置时必须保留 06 已验证的 845 个公共 case 的相对执行顺序，并在它们之后运行 68 个 RPT 新 case。没有发布历史的回滚检查必须在首次 HOME 发布前执行；帮助生命周期的初始版本与目录检查必须在其他帮助发布操作前执行。仅按显式 depends_on 排序不足以保护这类初始状态前提。

默认种子密码必须满足现有密码策略。旧默认值缺少足够字符类别，虽可初始化登录，跨重启测试恢复该密码时被真实策略拒绝，进而污染后续 workflow.designer 登录。配置改用 06 已验证的合规测试值，保留密码策略、恢复检查及原密码拒绝断言。运行证据只保存去敏密码，不在文档登记其明文。

历史运行 `20261004162123-45529-243121431-candidate` 与 `20261004162604-56782-774617078-candidate` 在定位后主动终止，均记录 INFRA_ERROR、score null、cleanup 0。它们不得作为最终通过率依据。修复后须更新 07 指纹并重新完整运行，不能拼接修复前后的记录形成完整成绩。
