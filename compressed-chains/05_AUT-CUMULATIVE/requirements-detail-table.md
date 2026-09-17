# AUT-CUMULATIVE 需求细则表

> 本文根据 `CRM-Software-RFP-requirements.docx` 与 `implementer-specification-draft-2026-08-23.docx` 整理。
> 实施规格条款是当前可执行需求的主来源；RFP 条目用于客户背景和需求映射。RFP 中的 Y/Z/M/N/T 是既有代码分析结论，不等同于本任务的验收通过状态。

## Chain 范围

| 项目 | 内容 |
| --- | --- |
| Chain | AUT-CUMULATIVE |
| 节点 | AUT-01..04 |
| 能力范围 | 事件、脚本、工作流、表达式、Corredor、调度和自动化管理 |
| 需求主来源 | 实施规格 Chapter 1-15 |
| 客户背景来源 | RFP Chapter 4.1-4.3 |

## 需求细则总表

| 节点/责任范围 | 实施规格条款编号 | 需求细则 | RFP 对应条目 | 处理属性 |
| --- | --- | --- | --- | --- |
| AUT-01 | 6.5.1, 7.3, 10.2, 11.4 | 事件、触发器、脚本和工作流动作受调用者权限约束 | 4.1.16, 4.2.3-4.2.4 | DELTA |
| AUT-02 | 7.3, 10.1-10.3 | 工作流定义、图校验、执行/session、状态和持久化 | 4.2.3-4.2.4, 4.2.36-4.2.43 | DELTA |
| AUT-03 | 10.4, 10.7, 13.4 | JavaScript/表达式运行时、调度、延迟任务、重试边界和确定性时间 | 4.2.42-4.2.43, 4.2.58 | DELTA |
| AUT-04 | 7.3, 11.4, 12.2, 14.1 | 工作流 REST、管理和执行结果受权限控制且可观察 | 4.1.16, 4.2.4, 4.2.40-4.2.43 | DELTA |

## RFP 对应条目原文

> 以下内容逐条誊录自 `CRM-Software-RFP-requirements.docx` 的 RFP 分析表。Requirement 列为原文；Verdict 和 Analysis 列保留该分析文档中的判断，不把它们提升为实施规格 MUST。

| RFP 编号 | Requirement 原文 | RFP 分析判定 | RFP 分析说明 |
| --- | --- | --- | --- |
| 4.1.16 | Codeless integrations | Z | E6 的 HTTP/OAuth/队列/脚本工作流可做低代码集成，但字段映射仍需配置或脚本。 |
| 4.2.3 | Add business processes | Y | E1/E2/E6 支持模块、页面和工作流扩展业务过程。 |
| 4.2.4 | Custom workflow creation | Y | E6 有 Workflow Editor、触发器和执行 API。 |
| 4.2.20 | Notify public user of updates/messages by email | Z | E6 事件 + E7 HTML email 可实现；需状态机、模板和收件人配置。 |
| 4.2.21 | Notify by automated phone call | T | 无语音呼叫服务；需第三方。 |
| 4.2.22 | Notify by SMS | T | 无 SMS provider；需第三方。 |
| 4.2.23 | Bulk/individual physical acknowledgement letters | Z | E3 批量查询、E6 脚本、E12/E16 PDF 基础可生成文件；打印/邮寄流程需配置或外部服务。 |
| 4.2.24 | Bulk/individual email acknowledgement | Z | E6/E7 支持 HTML 邮件和批量脚本；需创建事件、模板、重试/退信处理。 |
| 4.2.40 | Workflow converts cases into work order assignments | Z | E6 可创建/更新 E1 记录；需 Service Request/Work Order 两模块和状态映射。 |
| 4.2.41 | Work order status automatically updates customer | Z | E6 可监听记录事件并调用 E7 email；外部工单状态需先接入。 |
| 4.2.42 | Contextual notification by location/time/day | Z | E6 条件 + E9 Geometry + E11 定时可作规则输入；无现成规则 UI。 |
| 4.2.43 | Automate public status/completion communications | Z | E6/E7 支持状态事件和自动邮件；SMS/电话仍为 T。 |
| 4.2.58 | Scheduled/recurring work orders and regeneration | Z | E6/E11 定时触发、提醒和记录创建可实现；需 recurring 规则、实例和补偿。 |
| 4.3.18 | Contact completed/response sent | Z | 用状态、完成时间和 E6/E7 发送事件实现；需业务状态机。 |
| 4.3.27 | City customizes notification wording/content/logo/fonts/colors | Z | E7 HTML email、E2/E16 branding、E13 翻译可组合；需集中通知模板资源。 |
| 4.3.28 | City selectively activates/deactivates notifications | Z | E6 可用设置/条件控制发送；无统一通知目录和渠道开关页。 |
| 4.3.29 | Multi-language messaging by customer preference | Z | E13 preferredLanguage/翻译 + E6 语言模板选择；不含机器翻译。 |

## 实施规格原文与规范强度

> 以下按节点整理实施规格的直接原文。原文来自 `original-requirements.md` 的原始规格部分；规范强度保留原文中的 `MUST`、`SHOULD`、`MAY`。没有直接规格条款的实现前置项明确标记，不将其伪装成客户要求。

### AUT-01

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 7.3.1 | DELTA only if exposed as City311 workflow behavior | MUST | 7.3.1	A workflow designer MUST be able to create workflows triggered by service-request creation or status change. | A workflow designer can create a workflow triggered by service-request creation or status change; the corresponding workflow action occurs only for the specified event. |
| 7.3.2(a)-(b) | MAY, not scored as a MUST | MAY | 7.3.2	A workflow MAY:<br>	(a)	use field-value and actor-role conditions; and<br>	(b)	perform assignment, notification, field-update, or authenticated HTTP actions. | Conditions and assignment/notification/field-update/authenticated-HTTP actions are optional. If present, test their declared externally visible result. |
| 4.3.3, 6.5.1 | INHERITED security constraint | MUST | 4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.<br><br>6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface. | UI visibility does not substitute for server-side authorization; unauthorized service operations are denied. |
| Event registry, script loading, generic script permission model | PREREQUISITE / NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | The City311 spec does not require these internal platform mechanisms or prescribe a script API. |

### AUT-02

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 7.3.1, 7.3.3(a)-(c) | DELTA | MUST | 7.3.1	A workflow designer MUST be able to create workflows triggered by service-request creation or status change.<br><br>7.3.3	A workflow definition MUST:<br>	(a)	be explicitly activated before it affects records;<br>	(b)	support later deactivation; and<br>	(c)	preserve its execution history after deactivation. | Designer can create request-created/status-changed workflows; definition has no effect before explicit activation, can later be deactivated, and execution history remains after deactivation. |
| 7.3.4 | DELTA | MUST | 7.3.4	Every execution MUST record workflow version, trigger, evaluated outcome, actions attempted, success or failure, time, and error details visible to authorised workflow designers. | Each execution exposes workflow version, trigger, evaluated outcome, attempted actions, success/failure, time and error detail to authorized designers. |
| 7.3.2(a)-(b) | MAY | MAY | 7.3.2	A workflow MAY:<br>	(a)	use field-value and actor-role conditions; and<br>	(b)	perform assignment, notification, field-update, or authenticated HTTP actions. | Conditions/action families are optional; if provided, only their public effect is testable. |
| 3.4.2, 13.3.2 | INHERITED when definitions/history are introduced | MUST | 3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained.<br><br>13.3.2	Restarting only the application container MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state. | Server-saved workflow definitions and audit/execution state persist across refresh and app-only restart. |
| Workflow graph representation, sessions/engine internals | PREREQUISITE / NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | No source-defined graph schema, session protocol, or validation error code. |

### AUT-03

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 10.4.1(a)-(d), 10.4.2(a)-(b) | DELTA where reminder scheduling is first delivered | MUST | 10.4.1	The reminder creation and snooze transitions are as follows:<br>	(a)	a new reminder enters SCHEDULED;<br>	(b)	snooze MUST replace due_at with a later instant;<br>	(c)	snooze MUST preserve the previous due time in history; and<br>	(d)	snooze MUST set status SNOOZED until the new due time.<br><br>10.4.2	Reminder completion and cancellation are governed as follows:<br>	(a)	complete and cancel are terminal transitions; and<br>	(b)	repeating either transition MUST be idempotent. | New reminders start SCHEDULED; snooze moves due time later while preserving old due time/history; SNOOZED remains until the new due time; complete/cancel are terminal and repeated transitions are idempotent. |
| 10.4.3(a)-(b), 13.4.1(a)-(b) | DELTA for scheduled effects | MUST | 10.4.3	Across the original attempt and any retries:<br>	(a)	each due EMAIL reminder MUST produce exactly one mail delivery; and<br>	(b)	each due IN_APP reminder MUST produce exactly one visible notification.<br><br>13.4.1	Scheduled behavior and its presentation are governed as follows:<br>	(a)	scheduled behavior MUST use BENCHMARK_NOW when supplied by the runtime; and<br>	(b)	user-visible conversion follows America/New_York. | Due EMAIL/IN_APP reminders produce exactly one respective effect, including retry; scheduling uses `BENCHMARK_NOW` and user display uses America/New_York. |
| 10.6.1-10.6.3 | DELTA only if mail retry worker is introduced here | MUST | 10.6.1	Application mail delivery MUST attempt immediately, then one second and five seconds after retryable failures, up to a total of three attempts.<br><br>10.6.2	Mail retry termination is determined as follows:<br>	(a)	a successful fixture acceptance terminates retries;<br>	(b)	a permanent 4xx rejection terminates retries immediately; and<br>	(c)	exhausted retries MUST create a visible terminal-failure delivery record.<br><br>10.6.3	Re-running a user action after an uncertain response MUST reuse the delivery idempotency key and result in exactly one captured message. | Immediate attempt, retries at 1s and 5s after retryable failure, max three; termination and one captured message rules. |
| JS runtime, expression library, generic delayed-job engine | PREREQUISITE / NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | Source specifies outcomes, not engine/language/functions. |

### AUT-04

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 7.3.3-7.3.5 | DELTA | MUST | 7.3.3	A workflow definition MUST:<br>	(a)	be explicitly activated before it affects records;<br>	(b)	support later deactivation; and<br>	(c)	preserve its execution history after deactivation.<br><br>7.3.4	Every execution MUST record workflow version, trigger, evaluated outcome, actions attempted, success or failure, time, and error details visible to authorised workflow designers.<br><br>7.3.5	An authenticated HTTP workflow action MUST:<br>	(a)	use an administrator-configured OAuth 2.0 client-credentials connection; and<br>	(b)	expose the response status or connection failure in the execution log. | Workflow definitions activate/deactivate with history retained; every execution exposes the required version/trigger/evaluation/actions/outcome/time/error to authorized designer; authenticated HTTP action uses configured OAuth client credentials and reports target status/failure. |
| 12.2.1 | DELTA | MUST | 12.2.1	The staff application MUST provide request queue, request detail, constituent search/detail, workflow definitions/executions, report catalogue/builder, and administration views for branding, content, help, categories, custom fields, identity, and integrations. | Staff app provides workflow definition/execution views. |
| 4.3.1-4.3.3, 6.5.1 | INHERITED | MUST | 4.3.1	An authenticated API request lacking permission MUST receive HTTP 403 with error code FORBIDDEN.<br><br>4.3.2	An unauthenticated protected API request MUST receive HTTP 401 with error code UNAUTHENTICATED.<br><br>4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.<br><br>6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface. | Service operations and UI routes enforce role/scope; API error codes for missing auth/permission are fixed. |
| Generic workflow REST route schema, automation management endpoint names | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | City311 spec specifies public target contract in 11.4, not Corteza internal workflow CRUD API routes. |

## RFP 与实施规格映射

> RFP 原文表达客户能力目标；实施规格原文表达当前任务的可执行行为和验收约束。下表沿用上方节点总表的责任边界，RFP 条目与实施规格条款是多对多关系，不把 RFP 的 Y/Z/M/N/T 提升为实施规格规范强度。

| 映射层级 | RFP 条目 | 实施规格条款 | 关系说明 |
| --- | --- | --- | --- |
| AUT-01 | 4.1.16, 4.2.3-4.2.4 | 6.5.1, 7.3, 10.2, 11.4 | 事件、触发器、脚本和工作流动作受调用者权限约束；处理属性：DELTA |
| AUT-02 | 4.2.3-4.2.4, 4.2.36-4.2.43 | 7.3, 10.1-10.3 | 工作流定义、图校验、执行/session、状态和持久化；处理属性：DELTA |
| AUT-03 | 4.2.42-4.2.43, 4.2.58 | 10.4, 10.7, 13.4 | JavaScript/表达式运行时、调度、延迟任务、重试边界和确定性时间；处理属性：DELTA |
| AUT-04 | 4.1.16, 4.2.4, 4.2.40-4.2.43 | 7.3, 11.4, 12.2, 14.1 | 工作流 REST、管理和执行结果受权限控制且可观察；处理属性：DELTA |

## 来源与边界

- RFP 原文与判定：`CRM-Software-RFP-requirements.docx`；Requirement 列为 RFP 条目原文，Y/Z/M/N/T 是既有分析判断。
- 实施规格原文：`implementer-specification-draft-2026-08-23.docx`，通过本链 `original-requirements.md` 的原始规格部分整理；`MUST/SHOULD/MAY` 原样保留。
- `source-clauses.md` 只作为节点范围、适用性和行为映射索引；其摘要不替代实施规格原文。
- `DELTA`、`INHERITED`、`PREREQUISITE`、`AUTHOR-DERIVED` 等是链条处理属性，不是 RFP 原文中的规范强度。
- 本文是需求整理与来源追踪文档，不代表对应链已经完成实现或通过验收。
