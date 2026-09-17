# C311-REF-WEB-04 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/08_WEB-CUMULATIVE/evaluation/nodes/C311-REF-WEB-04/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`7.3.1`、`7.3.3`、`7.3.5`、`12.2.1`、`12.4.3`、`11.4.1`、`11.4.5`、`4.3.3`、`6.5.1`。

> 7.3.1 工作流设计者必须能够创建由服务请求创建或状态更改触发的工作流。

> 7.3.3 工作流程定义必须：
> (a) 在影响记录之前明确激活；
> (b) 支持稍后停用；和
> (c) 停用后保留其执行历史记录。

> 7.3.5 经过身份验证的 HTTP 工作流程操作必须：
> (a) 使用管理员配置的 OAuth 2.0 客户端凭证连接；和
> (b) 在执行日志中公开响应状态或连接失败。

> 12.2.1 员工应用程序必须提供请求队列、请求详细信息、成分搜索/详细信息、工作流定义/执行、报告目录/构建器以及品牌、内容、帮助、类别、自定义字段、身份和集成的管理视图。

> 12.4.3 上下文帮助必须在相关表单或工作流程步骤附近或从相关表单或工作流程步骤打开，保留用户当前的工作，并提供将焦点返回到调用元素的关闭控件。

> 11.4.1 该夹具提供 WORKFLOW_OAUTH_TOKEN_URL、WORKFLOW_API_BASE_URL、WORKFLOW_CLIENT_ID 和 WORKFLOW_CLIENT_SECRET。

> 11.4.5 配置的工作流客户端连接必须支持：
> (a) 管理人撤销和更换；和
> (b) 保存后隐藏秘密。

> 4.3.3 表 4.1.1-A 中的角色和记录范围权限模型必须管理 UI 路由和相应的服务操作，并针对超出范围的尝试提供用户可读的访问拒绝状态。
> 5 项指导原则
> 原始关联 4.2.5：能够创建专业的用户界面
> 这些原则规定了后面章节中的具体要求，并通过这些编号的条款来应用。

> 6.5.1 每个服务器操作都必须独立于客户端接口强制执行身份验证和授权。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | Generic Discovery application/feed/search | NO DIRECT SOURCE CLAUSE | City311 request queue/status search does not imply a generic Corteza discovery application. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

