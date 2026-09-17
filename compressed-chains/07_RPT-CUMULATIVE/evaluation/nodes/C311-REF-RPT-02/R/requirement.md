# C311-REF-RPT-02 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/07_RPT-CUMULATIVE/evaluation/nodes/C311-REF-RPT-02/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`9.7.5`、`9.7.4`、`9.7.1`、`9.7.3`。

> 9.7.5 用户请求的帐户删除必须匿名登录凭据和当前配置文件值，同时通过非识别性逻辑删除保留请求、审核和合法保留引用。

> 9.7.4 保留要求如下：
> (a) 服务请求、审计条目和相关历史记录必须自关闭后保留七年；和
> (b) 在基准运行期间，实施必须保留保留元数据并保留这些记录。

> 9.7.1 审计事件必须涵盖创建、更新、状态转换、分配、协作者更改、注释、附件、提醒、类别更改、自定义字段定义、工作流激活和执行、身份链接、标识符更改、密码重置、源类覆盖、电子邮件发送、报告导出和数据导出。

> 9.7.3 审计条目访问规则如下：
> (a) 审核条目必须通过应用程序和公共 API 保持不变；
> (b) 部门经理可以查看和导出其部门范围内的条目；
> (c) 平台管理员可以查看和导出所有条目；和
> (d) 部门经理和平台管理员不得编辑审核条目。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | Generic privacy request/export portal, legal-hold workflow | NO DIRECT SOURCE CLAUSE | The spec does not prescribe a DSAR request process, export bundle, legal-hold UI, or hold transitions. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

