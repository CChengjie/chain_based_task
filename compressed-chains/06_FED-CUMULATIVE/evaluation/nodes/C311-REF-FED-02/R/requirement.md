# C311-REF-FED-02 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/06_FED-CUMULATIVE/evaluation/nodes/C311-REF-FED-02/source-clauses.md`（仅用于定位条款和标注来源缺口）

> 注意：source-clauses 明确标注本节点没有直接的 City311 客户条款。下面的引用仅用于说明被继承或另有归属的要求，不构成本节点新增需求。

## 主规范原文摘录

本节点追溯到的条款编号：`3.4.2`、`13.3.2`、`4.2.3`、`4.3.3`、`6.5.1`。

> 3.4.2 当保留数据库和持久卷时，服务器保存的更改必须在浏览器刷新和应用程序容器重新启动时持续存在。
> 4 参与者、角色和权限

> 13.3.2 仅重新启动应用程序容器必须保留帐户、请求、草稿、工作流定义、审核条目、文件元数据和集成恢复状态。

> 4.2.3 跨境记录 必须:
> (a) 从列表和搜索结果中删除；和
> (b) 直接寻址时返回权限错误。

> 4.3.3 表 4.1.1-A 中的角色和记录范围权限模型必须管理 UI 路由和相应的服务操作，并针对超出范围的尝试提供用户可读的访问拒绝状态。
> 5 项指导原则
> 原始关联 4.2.5：能够创建专业的用户界面
> 这些原则规定了后面章节中的具体要求，并通过这些编号的条款来应用。

> 6.5.1 每个服务器操作都必须独立于客户端接口强制执行身份验证和授权。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | none for generic federated structure/data synchronization | NO DIRECT SOURCE CLAUSE | The City311 spec does not require cross-Corteza structure synchronization, inter-node record replication, federation conflicts, or resumable federation jobs. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

