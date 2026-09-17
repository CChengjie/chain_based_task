# RPT-CUMULATIVE 需求细则表

> 本文根据 `CRM-Software-RFP-requirements.docx` 与 `implementer-specification-draft-2026-08-23.docx` 整理。
> 实施规格条款是当前可执行需求的主来源；RFP 条目用于客户背景和需求映射。RFP 中的 Y/Z/M/N/T 是既有代码分析结论，不等同于本任务的验收通过状态。

## Chain 范围

| 项目 | 内容 |
| --- | --- |
| Chain | RPT-CUMULATIVE |
| 节点 | RPT-01..03 |
| 能力范围 | 报表、渲染、隐私、导出、reporter 前端和权限范围 |
| 需求主来源 | 实施规格 Chapter 1-15 |
| 客户背景来源 | RFP Chapter 4.1-4.3 |

## 需求细则总表

| 节点/责任范围 | 实施规格条款编号 | 需求细则 | RFP 对应条目 | 处理属性 |
| --- | --- | --- | --- | --- |
| RPT-01 | 7.10, 7.12, 9.8 | 报表定义、数据源、筛选/分组/排序、渲染和分享范围 | 4.2.54, 4.2.57-4.2.65, 4.3.20-4.3.23 | DELTA |
| RPT-02 | 9.7-9.8, 14.1 | 隐私请求、导出、删除、legal hold 和审计保留 | 4.2.57, 4.3.20-4.3.23, 4.3.31 | DELTA |
| RPT-03 | 12.2-12.4, 14.1 | reporter/privacy 前端和后端合同一致，导出不越权 | 4.3.20-4.3.23, 4.3.31 | DELTA |

## RFP 对应条目原文

> 以下内容逐条誊录自 `CRM-Software-RFP-requirements.docx` 的 RFP 分析表。Requirement 列为原文；Verdict 和 Analysis 列保留该分析文档中的判断，不把它们提升为实施规格 MUST。

| RFP 编号 | Requirement 原文 | RFP 分析判定 | RFP 分析说明 |
| --- | --- | --- | --- |
| 4.2.54 | Bulk close/update reports of same issue | Y | E3 有批量修改 API，E6 可按查询批处理；需业务去重条件。 |
| 4.2.57 | Audit trail for CRM updates and requests | Y | E10 提供记录修订和 action log；需在目标模块启用和定义保留策略。 |
| 4.2.58 | Scheduled/recurring work orders and regeneration | Z | E6/E11 定时触发、提醒和记录创建可实现；需 recurring 规则、实例和补偿。 |
| 4.2.59 | Distinguish external vs internal requests for reports | Y | E1 来源/可见性字段 + E12 报表可实现；需配置字段字典。 |
| 4.2.60 | Email templates by case type | Z | E7 HTML email + E6 分支选择模板可实现；需模板资源和变量约定。 |
| 4.2.61 | Rich HTML email | Y | E7 SendEmail 支持 ContentHTML、纯文本回退和附件。 |
| 4.2.62 | Extract email addresses from CRM | Y | E1/E3 Email 字段、用户查询和导出 API 可提取地址，受权限/隐私约束。 |
| 4.2.63 | Constituent email opt-in/opt-out by interest | Z | E1 兴趣/订阅字段 + E6 发送前过滤；无现成订阅中心和退订审计。 |
| 4.2.64 | Targeted emails to topic-tag interests | Z | E1 label/Select + E6 查询 + E7 批量邮件可组合；需标签治理和退订。 |
| 4.2.65 | Forward staff email into CRM preserving original submitter | Z | E7 sink 接收 RFC822；需解析 From/Reply-To、线程、附件并映射原始联系人。 |
| 4.3.12 | Store/monitor/report real-time customer data | Z | E1/E3/E12 可存储/查询/报告；跨渠道实时监控需 E6 和外部事件。 |
| 4.3.20 | Create custom reports | Y | E12 Reporter/Chart 和记录聚合接口已实现。 |
| 4.3.21 | Add/report on custom fields | Y | E1 自定义字段，E12 报表查询使用模块字段。 |
| 4.3.22 | Export reports via Excel, PDF, etc. | Z | E3/E15 有 CSV/数据导出，E12/E16 有 PDF 基础；未发现原生 XLSX 报表导出。 |
| 4.3.23 | Unfettered raw data access via API/interface | Y | E3 记录 API、批量导入导出和分页查询；实际访问受 E5、隐私和部署策略限制。 |
| 4.3.26 | Contact analytics from anonymous customers | Z | E12 可统计匿名记录，E1 需保存匿名来源/会话标识；无专用 analytics。 |
| 4.3.27 | City customizes notification wording/content/logo/fonts/colors | Z | E7 HTML email、E2/E16 branding、E13 翻译可组合；需集中通知模板资源。 |
| 4.3.28 | City selectively activates/deactivates notifications | Z | E6 可用设置/条件控制发送；无统一通知目录和渠道开关页。 |
| 4.3.29 | Multi-language messaging by customer preference | Z | E13 preferredLanguage/翻译 + E6 语言模板选择；不含机器翻译。 |
| 4.3.31 | Robust backup process | T | README 只有备份运维入口，代码无完整数据库备份编排；需数据库/对象存储供应商和运维方案。 |

## 实施规格原文与规范强度

> 以下按节点整理实施规格的直接原文。原文来自 `original-requirements.md` 的原始规格部分；规范强度保留原文中的 `MUST`、`SHOULD`、`MAY`。没有直接规格条款的实现前置项明确标记，不将其伪装成客户要求。

### RPT-01

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 7.12.1, 9.8.1-9.8.3, 9.8.6 | DELTA | MUST, MAY | 7.12.1	The system MUST provide the minimum reports listed in Chapter 9 with saved filters, grouping, sorting, CSV export, and role-based access.<br><br>9.8.1	The implementation MUST provide the minimum report catalogue in Table 9.8.1-A.<br>Table 9.8.1-A : Minimum reports<br>Report<br>Required fields and operations<br>Request volume<br>Count by created date, service type, department, district, source channel, and origin class.<br>Request status and age<br>Request number, service type, department, status, created time, last update, and age.<br>Assignment workload<br>Primary assignee, collaborator count, active request count, overdue reminder count.<br>Resolution performance<br>Request number, service type, submitted time, resolved time, elapsed duration, reopened flag.<br>Follow-up activity<br>Request number, action type, actor, time, visibility, and department.<br><br>9.8.2	Reports MUST support date-range and relevant vocabulary filters, multi-column sorting, one grouping dimension, saved report definitions, and UTF-8 CSV export.<br><br>9.8.3	Saved reports belong to their creator and MAY be shared with roles whose record scope is equal to or narrower than the creator's current scope.<br><br>9.8.6	The report builder MUST support service requests, constituents, and follow-up actions; all built-in fields and active custom fields for the selected entity; up to 20 output columns; the filters in the minimum reports; one grouping field; and ascending or descending sort on up to three fields. | Required report catalogue and fields; date/vocabulary filters, multi-column sort, one group, saved definitions, UTF-8 CSV; owner and role-scope sharing; builder entities/fields/column and sort limits. |
| 7.10.4, 9.8.4-9.8.5 | DELTA | MUST | 7.10.4	Authorised managers MUST be able to export eligible contact email addresses using the filters and CSV contract in Chapter 9.<br><br>9.8.4	Contact-email export MUST:<br>	(a)	include email, display_name, primary_category, preferred_language, and opt_out; and<br>	(b)	include only records with a verified email and opt_out=false.<br><br>9.8.5	CSV files MUST use UTF-8 with a header row, comma delimiter, RFC 4180 quoting, CRLF line endings, and ISO 8601 timestamp values. | Authorized manager exports only verified, non-opt-out contact addresses; CSV has exact header/comma/RFC4180/CRLF/UTF-8/ISO timestamp properties. |
| 7.12.3, 11.7.1-11.7.4 | DELTA | MUST | 7.12.3	Authorised integration clients MUST be able to export CRM data through the authenticated, paginated, filtered API in Chapter 11.<br><br>11.7.1	GET /api/v1/export/{entity} supports constituents, service-requests, audit-events, and follow-up-actions for clients with scope crm.export and role-authorised record scope.<br><br>11.7.2	The export API MUST:<br>	(a)	support page_size from 1 to 100 with default 50, opaque page_token, updated_since, and entity-relevant filters; and<br>	(b)	return results in stable ascending identifier order within each page.<br><br>11.7.3	A successful export response:<br>	(a)	contains items, next_page_token or null, and generated_at; and<br>	(b)	uses the Chapter 9 item fields, including active custom fields.<br><br>11.7.4	The export API uses the following error and rate-limit behavior:<br>	(a)	HTTP 422 INVALID_FILTER for invalid filters;<br>	(b)	HTTP 400 INVALID_PAGE_TOKEN for an invalid page token;<br>	(c)	HTTP 429 RATE_LIMITED with Retry-After for excess requests; and<br>	(d)	rate-limit enforcement at 60 requests per client per minute. | Authorized integration client paginates filtered scoped export API with stable ordering and prescribed errors/rate limit. |
| 4.2.3, 4.3.3, 6.5.1 | INHERITED | MUST | 4.2.3	Cross-boundary records MUST:<br>	(a)	be omitted from lists and search results; and<br>	(b)	return a permission error when directly addressed.<br><br>4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.<br><br>6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface. | Export/report rows remain within role/department/district scope; unauthorized API receives required denial. |
| Renderer technology, report-definition storage schema | PREREQUISITE / NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | Only observable report content/behavior is scored. |

### RPT-02

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 9.7.5 | DELTA | MUST | 9.7.5	User-requested account deletion MUST anonymise login credentials and current profile values while preserving request, audit, and legal-retention references through a non-identifying tombstone. | User-requested account deletion anonymizes login credentials and current profile values, while requests/audits/legal-retention references remain through non-identifying soft deletion. |
| 9.7.4(a)-(b) | DELTA only for retention outcome | MUST | 9.7.4	The retention requirements are as follows:<br>	(a)	service requests, audit entries, and related history MUST be retained for seven years from closure; and<br>	(b)	during a benchmark run, the implementation MUST preserve retention metadata and retain these records. | Requests, audit and related history remain seven years after closure; benchmark run retains retention metadata/records. |
| 9.7.1-9.7.3 | INHERITED audit obligations | MUST | 9.7.1	Audit events MUST cover create, update, status transition, assignment, collaborator change, note, attachment, reminder, category change, custom-field definition, workflow activation and execution, identity link, identifier change, password reset, origin-class override, email send, report export, and data export.<br><br>9.7.2	Each audit event MUST contain entity type and identifier, event type, actor type and identifier, UTC timestamp, source channel, and before and after values for changed fields.<br><br>9.7.3	The audit-entry access rules are as follows:<br>	(a)	audit entries MUST be immutable through application and public APIs;<br>	(b)	department managers may view and export entries within their department scope;<br>	(c)	platform administrators may view and export all entries; and<br>	(d)	department managers and platform administrators may not edit audit entries. | Enumerated events are immutable through app/API; role-scoped read/export; managers/admins cannot edit. |
| Generic privacy request/export portal, legal-hold workflow | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | The spec does not prescribe a DSAR request process, export bundle, legal-hold UI, or hold transitions. |

### RPT-03

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 12.2.1, 7.12.1, 9.8.1-9.8.6 | DELTA for browser report catalogue/builder | MUST, MAY | 12.2.1	The staff application MUST provide request queue, request detail, constituent search/detail, workflow definitions/executions, report catalogue/builder, and administration views for branding, content, help, categories, custom fields, identity, and integrations.<br><br>7.12.1	The system MUST provide the minimum reports listed in Chapter 9 with saved filters, grouping, sorting, CSV export, and role-based access.<br><br>9.8.1	The implementation MUST provide the minimum report catalogue in Table 9.8.1-A.<br>Table 9.8.1-A : Minimum reports<br>Report<br>Required fields and operations<br>Request volume<br>Count by created date, service type, department, district, source channel, and origin class.<br>Request status and age<br>Request number, service type, department, status, created time, last update, and age.<br>Assignment workload<br>Primary assignee, collaborator count, active request count, overdue reminder count.<br>Resolution performance<br>Request number, service type, submitted time, resolved time, elapsed duration, reopened flag.<br>Follow-up activity<br>Request number, action type, actor, time, visibility, and department.<br><br>9.8.2	Reports MUST support date-range and relevant vocabulary filters, multi-column sorting, one grouping dimension, saved report definitions, and UTF-8 CSV export.<br><br>9.8.3	Saved reports belong to their creator and MAY be shared with roles whose record scope is equal to or narrower than the creator's current scope.<br><br>9.8.4	Contact-email export MUST:<br>	(a)	include email, display_name, primary_category, preferred_language, and opt_out; and<br>	(b)	include only records with a verified email and opt_out=false.<br><br>9.8.5	CSV files MUST use UTF-8 with a header row, comma delimiter, RFC 4180 quoting, CRLF line endings, and ISO 8601 timestamp values.<br><br>9.8.6	The report builder MUST support service requests, constituents, and follow-up actions; all built-in fields and active custom fields for the selected entity; up to 20 output columns; the filters in the minimum reports; one grouping field; and ascending or descending sort on up to three fields. | Required report views, filters/grouping/sorting/saved ownership/export and stable CSV. |
| 7.10.1, 9.7.1-9.7.3 | DELTA for audit view | MUST | 7.10.1	The system MUST create immutable audit entries for the events listed in Chapter 9 and let authorised staff filter and export them.<br><br>9.7.1	Audit events MUST cover create, update, status transition, assignment, collaborator change, note, attachment, reminder, category change, custom-field definition, workflow activation and execution, identity link, identifier change, password reset, origin-class override, email send, report export, and data export.<br><br>9.7.2	Each audit event MUST contain entity type and identifier, event type, actor type and identifier, UTC timestamp, source channel, and before and after values for changed fields.<br><br>9.7.3	The audit-entry access rules are as follows:<br>	(a)	audit entries MUST be immutable through application and public APIs;<br>	(b)	department managers may view and export entries within their department scope;<br>	(c)	platform administrators may view and export all entries; and<br>	(d)	department managers and platform administrators may not edit audit entries. | Authorized staff filter/export immutable audit; department and platform scopes; no edit. |
| 9.7.5 | DELTA only for source-required account deletion outcome | MUST | 9.7.5	User-requested account deletion MUST anonymise login credentials and current profile values while preserving request, audit, and legal-retention references through a non-identifying tombstone. | User-requested deletion anonymizes account/profile values while retained records remain non-identifying; no required privacy portal is named. |
| Generic reporter product or privacy-request application | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | Spec names a report catalogue/builder and deletion outcome, not separate Corteza Reporter or privacy application architecture. |

## RFP 与实施规格映射

> RFP 原文表达客户能力目标；实施规格原文表达当前任务的可执行行为和验收约束。下表沿用上方节点总表的责任边界，RFP 条目与实施规格条款是多对多关系，不把 RFP 的 Y/Z/M/N/T 提升为实施规格规范强度。

| 映射层级 | RFP 条目 | 实施规格条款 | 关系说明 |
| --- | --- | --- | --- |
| RPT-01 | 4.2.54, 4.2.57-4.2.65, 4.3.20-4.3.23 | 7.10, 7.12, 9.8 | 报表定义、数据源、筛选/分组/排序、渲染和分享范围；处理属性：DELTA |
| RPT-02 | 4.2.57, 4.3.20-4.3.23, 4.3.31 | 9.7-9.8, 14.1 | 隐私请求、导出、删除、legal hold 和审计保留；处理属性：DELTA |
| RPT-03 | 4.3.20-4.3.23, 4.3.31 | 12.2-12.4, 14.1 | reporter/privacy 前端和后端合同一致，导出不越权；处理属性：DELTA |

## 来源与边界

- RFP 原文与判定：`CRM-Software-RFP-requirements.docx`；Requirement 列为 RFP 条目原文，Y/Z/M/N/T 是既有分析判断。
- 实施规格原文：`implementer-specification-draft-2026-08-23.docx`，通过本链 `original-requirements.md` 的原始规格部分整理；`MUST/SHOULD/MAY` 原样保留。
- `source-clauses.md` 只作为节点范围、适用性和行为映射索引；其摘要不替代实施规格原文。
- `DELTA`、`INHERITED`、`PREREQUISITE`、`AUTHOR-DERIVED` 等是链条处理属性，不是 RFP 原文中的规范强度。
- 本文是需求整理与来源追踪文档，不代表对应链已经完成实现或通过验收。
