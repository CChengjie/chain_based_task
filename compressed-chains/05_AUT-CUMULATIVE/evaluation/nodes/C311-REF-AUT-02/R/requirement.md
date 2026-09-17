# C311-REF-AUT-02 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/05_AUT-CUMULATIVE/evaluation/nodes/C311-REF-AUT-02/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`7.3.1`、`7.3.3`、`7.3.4`、`7.3.2`、`3.4.2`、`13.3.2`。

> 7.3.1 工作流设计者必须能够创建由服务请求创建或状态更改触发的工作流。

> 7.3.3 工作流程定义必须：
> (a) 在影响记录之前明确激活；
> (b) 支持稍后停用；和
> (c) 停用后保留其执行历史记录。

> 7.3.4 每次执行必须记录授权工作流设计者可见的工作流版本、触发器、评估结果、尝试的操作、成功或失败、时间和错误详细信息。

> 7.3.2 工作流程可以：
> (a) 使用字段值和演员角色条件；和
> (b) 执行分配、通知、字段更新或经过身份验证的 HTTP 操作。

> 3.4.2 当保留数据库和持久卷时，服务器保存的更改必须在浏览器刷新和应用程序容器重新启动时持续存在。
> 4 参与者、角色和权限

> 13.3.2 仅重新启动应用程序容器必须保留帐户、请求、草稿、工作流定义、审核条目、文件元数据和集成恢复状态。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | Workflow graph representation, sessions/engine internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | No source-defined graph schema, session protocol, or validation error code. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

