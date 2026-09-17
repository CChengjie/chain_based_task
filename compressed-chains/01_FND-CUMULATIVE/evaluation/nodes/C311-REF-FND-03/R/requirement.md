# C311-REF-FND-03 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/01_FND-CUMULATIVE/evaluation/nodes/C311-REF-FND-03/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`13.1.3`、`13.2.1`、`13.2.3`、`6.5.4`、`14.2.3`、`14.2.4`、`3.3.5`。

> 13.1.3 /healthz 端点必须：
> (a) 在120 seconds启动之内，返回包含status=ok和database=ok的HTTP 200和JSON；和
> (b) 当所需的迁移或数据库连接不可用时返回非 200 状态。

> 13.2.1 该实现必须接受并应用表 13.2.1-A 中的公共运行时配置输入。
> 表 13.2.1-A ：所需的公共配置
> 多变的
> 目的
> APP_BASE_URL
> 外部可访问的应用程序源。
> DATABASE_URL
> PostgreSQL 连接字符串。
> SESSION_SECRET
> 应用程序会话签名/加密秘密。
> BENCHMARK_TIMEZONE
> 美国/纽约。
> BENCHMARK_NOW
> 预定行为的确定性固定时刻。
> BENCHMARK_SEED
> 确定性种子标识符。
> CIVICWORKS_*
> CivicWorks 发现、令牌、Webhook 机密和运行标识符。
> MAP_*
> 映射装置发现和令牌。
> MAIL_*
> SMTP 和 capture-API 发现和凭据。
> OIDC_* / SAML_*
> 身份提供者发现和客户端配置。
> CRM_API_CLIENT_ID / CRM_API_CLIENT_SECRET
> 公共固定客户端用于获取范围内的 CRM API 代币。
> WORKFLOW_*
> OAuth 工作流目标发现和客户端凭据。

> 13.2.3 应用程序必须从提供的运行时配置中获取公共设备主机名、端口、令牌和机密。

> 6.5.4 秘密必须从运行时配置中获取，并仅限于服务器端运行时。

> 14.2.3 评估可以检查公共 API 响应、浏览器可见状态、邮件和映射装置记录、CivicWorks 记录和回调、通过支持的应用程序界面的 PostgreSQL 持久应用程序状态以及声明的日志。

> 14.2.4 每个控制或端点必须产生可观察的域状态和适用条款定义的所需副作用。

> 3.3.5 现有的 API 客户端必须继续接收未更改的基线端点的有效身份验证和权限行为。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | NO DIRECT SOURCE CLAUSE | AUTHOR-DERIVED | Structured log schema, metrics names/endpoint, request-correlation header, typed error enum, and exact diagnostic text are not specified as product outcomes. | FND03-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

