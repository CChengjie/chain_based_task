# C311-REF-DATA-01 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/03_DATA-CUMULATIVE/evaluation/nodes/C311-REF-DATA-01/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`3.3.3`、`3.3.4`、`6.1.2`、`13.3.1`、`13.3.2`、`14.2.1`、`14.2.3`、`14.2.4`。

> 3.3.3 授权人员仍必须能够查找、打开、创建和更新基线组成和服务请求记录。

> 3.3.4 现有附件、历史条目、所有权、部门成员身份和稳定记录标识符必须与其记录保持关联。

> 6.1.2 运行时数据和依赖要求如下：
> (a) 应用程序状态必须驻留在提供的 PostgreSQL 数据库和声明的持久存储中；和
> (b) 每个必需的托管依赖项必须在任务运行时声明。

> 13.3.1 PostgreSQL 数据和上传的附件字节必须使用声明的持久卷。

> 13.3.2 仅重新启动应用程序容器必须保留帐户、请求、草稿、工作流定义、审核条目、文件元数据和集成恢复状态。

> 14.2.1 评估可能会启动一个干净的基线，迁移现有的基线数据库，重新启动应用程序，然后重复启动以验证第 3 章。

> 14.2.3 评估可以检查公共 API 响应、浏览器可见状态、邮件和映射装置记录、CivicWorks 记录和回调、通过支持的应用程序界面的 PostgreSQL 持久应用程序状态以及声明的日志。

> 14.2.4 每个控制或端点必须产生可观察的域状态和适用条款定义的所需副作用。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | SOURCE GAP | SOURCE GAP | The source does not identify the baseline route/control used to find, open, create, or update these records; bind the checks to the supplied product's supported surface before freezing automation. | DATA01-BEH-01, DATA01-BEH-02 |
> | NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | DAL connection/driver/model abstractions, generic schema alteration, storage engine internals, and a generic record-value API are not independently specified. | DATA01-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

