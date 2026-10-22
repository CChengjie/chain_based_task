# 02 剩余 MUST 验证缺口（只读审计）

当前库存为 **177 个历史 Contract、172 个适用 Contract、5 个替代节点**。JSON 逐项列出 Contract、observable、现有断言、部分证据和具体下一步。产品与 evaluator 源码、配置、DAG 均保持冻结。

29 组具体证据缺口涉及 129 个适用 Contract；另外 43 个正在当前冻结版本专门校准流程中。此分类不是最终 active 数量，也不表示产品失败。

- **账户和权限**：canonical 完整账户记录、角色组合、部门/地区交叉范围、已建立会话的即时权限变更，需要受控状态适配和完整矩阵。
- **身份**：OIDC 每个密码学条件和 required claim、SAML 每个属性与 persistent NameID，应分别构造独立缺陷，并证明账户、绑定、session 没有提前变化。
- **审计和导出**：所有要求的事件类型、字段差值、真实作用域、完整拒绝角色与允许的元数据表示仍有缺口。
- **邮件**：已有真实三语通知、TLS/AUTH、净化、幂等和重试；SMTP 接受与数据库终态提交之间的崩溃窗口、缺译回退及全部角色尚未完整证明。
- **附件和预置**：短时回执及合法 alternate route 已有真实正反例。仍须补无残留存储、动态失权下载、首次 seed 独立健康门禁和 canonical 精确一次预置。
- **长时及不同实现**：两轮真实 15 分钟、30 分钟、1 小时、8 小时期限制及期间重启未由短时测试替代；完整不同内部数据库布局的合规实现尚未完成全部评测。

publication 已补齐的记录时间、历史和管理操作错误信封没有重新列成旧缺口；identity 对居民的全部操作拒绝、邮件缺字段负例和附件回执入口也已按最新源码修正判断。

现有 Go/race、真实 PostgreSQL 和局部 Docker 正反例是有效部分证据。只有具体缺口均有对应观察、核心反例及当前源码绑定，才能声明全部 02 work-order 已完成。

## Shutdown supplementary experiment

See shutdown-namespace-experiment-20261014/README.md and recommendation.json. Frozen runtime is unchanged; draft is only in /tmp.
