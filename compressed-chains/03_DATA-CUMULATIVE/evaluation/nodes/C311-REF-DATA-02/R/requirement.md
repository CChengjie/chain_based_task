# C311-REF-DATA-02 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/03_DATA-CUMULATIVE/evaluation/nodes/C311-REF-DATA-02/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`3.3.5`、`4.3.1`、`4.3.3`、`6.5.1`、`11.6.1`、`11.6.6`、`11.7.1`、`11.7.4`、`14.2.3`、`14.2.4`。

> 3.3.5 现有的 API 客户端必须继续接收未更改的基线端点的有效身份验证和权限行为。

> 4.3.1 缺少权限的经过身份验证的 API 请求必须接收 HTTP 403，错误代码为 FORBIDDEN。

> 4.3.3 表 4.1.1-A 中的角色和记录范围权限模型必须管理 UI 路由和相应的服务操作，并针对超出范围的尝试提供用户可读的访问拒绝状态。
> 5 项指导原则
> 原始关联 4.2.5：能够创建专业的用户界面
> 这些原则规定了后面章节中的具体要求，并通过这些编号的条款来应用。

> 6.5.1 每个服务器操作都必须独立于客户端接口强制执行身份验证和授权。

> 11.6.1 POST /api/v1/service-requests 需要 OAuth 范围 service_requests.write、Content-Type application/json 和 Idempotency-Key。

> 11.6.6 API 错误对象：
> (a) 使用 {"error": string, "message": string, "retryable": boolean, "errors": [{"field": string, "code": string}]};和
> (b) 包含特定于字段的错误的错误数组，并可能省略其他错误的错误数组。

> 11.7.1 GET /api/v1/export/{entity} 支持具有范围 crm.export 和角色授权记录范围的客户的成分、服务请求、审核事件和后续操作。

> 11.7.4 导出 API 使用以下错误和速率限制行为：
> (a) HTTP 422 INVALID_FILTER 为无效过滤器；
> (b) HTTP 400 INVALID_PAGE_TOKEN 表示无效页面令牌；
> (c) HTTP 429 RATE_LIMITED 对于超额请求，带有 Retry-After ；和
> (d) 将速率限制强制执行为每个客户端每分钟 60 个请求。
> 12 演示和交互契约
> 本章包含所需的视图、控件、可见状态和交互行为。此处命名的标识符、状态和操作的确切措辞是固定的。

> 14.2.3 评估可以检查公共 API 响应、浏览器可见状态、邮件和映射装置记录、CivicWorks 记录和回调、通过支持的应用程序界面的 PostgreSQL 持久应用程序状态以及声明的日志。

> 14.2.4 每个控制或端点必须产生可观察的域状态和适用条款定义的所需副作用。

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Gateway/profiler internals, request-ID format, CORS/CSRF policy, generic route registration, and middleware ordering are not specified. | DATA02-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

