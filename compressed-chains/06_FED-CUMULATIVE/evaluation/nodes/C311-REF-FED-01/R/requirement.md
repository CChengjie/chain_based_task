# C311-REF-FED-01 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/06_FED-CUMULATIVE/evaluation/nodes/C311-REF-FED-01/source-clauses.md`（仅用于定位条款和标注来源缺口）

> 注意：source-clauses 明确标注本节点没有直接的 City311 客户条款。下面的引用仅用于说明被继承或另有归属的要求，不构成本节点新增需求。

## 主规范原文摘录

本节点追溯到的条款编号：`7.5.1`、`7.5.4`、`11.3.2`、`11.3.8`、`4.3.3`、`6.5.1`。

> 7.5.1 员工必须能够通过提供的 OpenID Connect 提供商和 SAML 2.0 提供商登录。

> 7.5.4 联合会话结果如下：
> (a) 联合注销必须终止本地会话；和
> (b) 身份提供者错误 必须将用户返回到登录界面并提供可恢复的解释。

> 11.3.2 OIDC 交互式登录必须使用 PKCE 的授权代码，验证发行者、受众、签名、到期日、随机数和状态，并请求范围 openid 配置文件电子邮件。

> 11.3.8 联合本地会话的管理如下：
> (a) 会话在 30 minutes 不活动后或发出后八小时后过期，以先发生者为准；和
> (b) 成功的身份提供者注销必须立即使会话无效。

> 4.3.3 表 4.1.1-A 中的角色和记录范围权限模型必须管理 UI 路由和相应的服务操作，并针对超出范围的尝试提供用户可读的访问拒绝状态。
> 5 项指导原则
> 原始关联 4.2.5：能够创建专业的用户界面
> 这些原则规定了后面章节中的具体要求，并通过这些编号的条款来应用。

> 6.5.1 每个服务器操作都必须独立于客户端接口强制执行身份验证和授权。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | none for Corteza federation-node registration/trust | NO DIRECT SOURCE CLAUSE | City311 spec does not require Corteza-to-Corteza federation nodes, trust handshakes, or federation node permissions. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

