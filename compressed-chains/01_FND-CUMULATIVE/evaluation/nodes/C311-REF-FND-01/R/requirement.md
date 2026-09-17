# C311-REF-FND-01 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/01_FND-CUMULATIVE/evaluation/nodes/C311-REF-FND-01/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`13.1.1`、`13.5.2`、`14.3.2`。

> 13.1.1 从存储库根目录，单个命令 docker compose up --build -d 必须启动应用程序及其声明的数据库依赖项。

> 13.5.2 每个运行时依赖项都必须在提供的评估环境中声明并可用。
> 14 可观察的接受面和回归面
> 评估可以使用下面的公共操作并观察生成的用户可见、API-visible、外部夹具和持久状态。

> 14.3.2 交付说明必须通过公共产品表面和声明的启动、运行状况、迁移和测试操作来证明所需的行为。
> 15 附录
> 附录为引用它们的编号条款提供了公共参考值。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Monorepo layout, Go/Node workspace arrangement, Make target names, and exposing a release/build identity are not specified outcomes. They receive no customer-requirement points. | FND01-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

