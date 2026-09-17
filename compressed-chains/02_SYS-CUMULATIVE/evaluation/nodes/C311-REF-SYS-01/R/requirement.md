# C311-REF-SYS-01 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/02_SYS-CUMULATIVE/evaluation/nodes/C311-REF-SYS-01/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`4.1.1`、`Table 4.1.1-A`、`4.2.2`、`4.2.3`、`4.3.1`、`4.3.2`、`4.3.3`、`6.5.1`、`3.2.2`。

> 4.1.1 角色权限规则如下：
> (a) 公共角色和权限必须如表4.1.1-A中规定；
> (b) 权限仅在表格规定的情况下累积；和
> (c) 每一次尝试行动的结果必须符合行动者的角色和记录范围。
> 表 4.1.1-A ：公共角色和权限矩阵
> 角色
> 许可范围
> 主要能力
> 公众参观者
> 公开提交和查找范围
> 提交匿名请求；查找带有请求编号和提交的电子邮件的请求；访问登录、重置和公共内容。
> 组分
> 自己的帐户和链接的请求
> 提交请求；查看自己可见的历史记录；添加组成注释；维护个人资料和凭据。
> 服务代理
> 指定部门和允许的议会区
> 代表选民提出请求；分类、更新、评论、完成草稿并运行允许的报告。
> 导师
> 服务代理范围加上受监督的人员
> 重新分配请求；管理合作者；批量更新；重新开放；检查审计条目。
> 部门经理
> 本部门的所有记录
> 覆盖地区可见性；管理部门队列、类别、报告和导出。
> 平台管理员
> 所有租户、部门和地区
> 管理角色、品牌、内容、字段、工作流程、身份配置和词汇。
> 工作流程设计师
> 工作流程定义和执行日志
> 创建、测试、激活、停用和检查工作流程； CRM 记录访问遵循单独分配的角色权限。
> 集成客户端
> 授予其 OAuth 客户端或 API 代币的范围
> 在其授予的范围内使用已发布的集成和导出操作。

> 4.2.2 员工用户的部门成员资格和地区成员资格决定用户可以读取、写入或评论的记录。

> 4.2.3 跨境记录 必须:
> (a) 从列表和搜索结果中删除；和
> (b) 直接寻址时返回权限错误。

> 4.3.1 缺少权限的经过身份验证的 API 请求必须接收 HTTP 403，错误代码为 FORBIDDEN。

> 4.3.2 未经身份验证的受保护 API 请求必须接收带有错误代码 UNAUTHENTICATED 的 HTTP 401。

> 4.3.3 表 4.1.1-A 中的角色和记录范围权限模型必须管理 UI 路由和相应的服务操作，并针对超出范围的尝试提供用户可读的访问拒绝状态。
> 5 项指导原则
> 原始关联 4.2.5：能够创建专业的用户界面
> 这些原则规定了后面章节中的具体要求，并通过这些编号的条款来应用。

> 6.5.1 每个服务器操作都必须独立于客户端接口强制执行身份验证和授权。

> 3.2.2 该实现必须扩展基线并继续使用其持久记录、身份验证和权限模型。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> - `SOURCE GAP`: the source defines business-role capabilities and record scope, but does not define the platform permission vocabulary, admin UI routes, role-edit UI, token/session revocation protocol, or which operation is the minimal permission grant. These must be bound to the actual reference product before executable UI selectors are authored.

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

