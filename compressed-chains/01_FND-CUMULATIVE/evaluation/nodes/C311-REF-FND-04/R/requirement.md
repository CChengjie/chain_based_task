# C311-REF-FND-04 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/01_FND-CUMULATIVE/evaluation/nodes/C311-REF-FND-04/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`3.1.3`、`3.2.2`、`3.2.3`、`3.3.1`、`3.3.4`、`3.4.2`、`9.7.2`、`10.7.1`、`10.7.2`、`13.1.4`、`14.2.1`。

> 3.1.3 种子组织、用户、角色、成分、请求、工作流程定义和审计记录必须在迁移后保持可寻址。

> 3.2.2 该实现必须扩展基线并继续使用其持久记录、身份验证和权限模型。

> 3.2.3 迁移代码必须是可重复的：将迁移应用到已迁移的数据库必须保留现有的记录集和标识符。

> 3.3.1 基线启动命令必须继续使用干净的数据库和现有的迁移数据库启动应用程序。

> 3.3.4 现有附件、历史条目、所有权、部门成员身份和稳定记录标识符必须与其记录保持关联。

> 3.4.2 当保留数据库和持久卷时，服务器保存的更改必须在浏览器刷新和应用程序容器重新启动时持续存在。
> 4 参与者、角色和权限

> 9.7.2 每个审计事件必须包含实体类型和标识符、事件类型、参与者类型和标识符、UTC 时间戳、源通道以及更改字段的前后值。

> 10.7.1 可变服务请求、工作流程、品牌、内容和自定义字段资源必须公开用于乐观并发的版本或updated_at值。

> 10.7.2 基于过时版本的更新必须：
> (a)返回HTTP 409，错误代码VERSION_CONFLICT，以及当前版本；和
> (b) 在持久化资源中保留当前版本及其值。
> 11 外部系统合约
> 公共固定装置合同的存在是为了使所需的集成可重复。特定于运行时的主机名和机密是通过环境变量提供的。

> 13.1.4 应用程序必须自动应用所需的迁移，或者通过由 compose 配置调用的记录的非交互式启动步骤来应用所需的迁移。

> 14.2.1 评估可能会启动一个干净的基线，迁移现有的基线数据库，重新启动应用程序，然后重复启动以验证第 3 章。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | SQL adapter interfaces, a generic transaction demonstration route, test database lifecycle API, and a global promise that every error path is atomic are not independently specified. | FND04-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

