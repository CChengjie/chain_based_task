# FND-CUMULATIVE 需求细则表

> 本文根据 `CRM-Software-RFP-requirements.docx` 与 `implementer-specification-draft-2026-08-23.docx` 整理。
> 实施规格条款是当前可执行需求的主来源；RFP 条目用于客户背景和需求映射。RFP 中的 Y/Z/M/N/T 是既有代码分析结论，不等同于本任务的验收通过状态。

## Chain 范围

| 项目 | 内容 |
| --- | --- |
| Chain | FND-CUMULATIVE |
| 节点 | FND-01..05 |
| 能力范围 | 仓库、容器、运行时配置、存储、迁移、生成定义和基础构建 |
| 需求主来源 | 实施规格 Chapter 1-15 |
| 客户背景来源 | RFP Chapter 4.1-4.3 |

## 需求细则总表

| 节点/责任范围 | 实施规格条款编号 | 需求细则 | RFP 对应条目 | Chain Relation |
| --- | --- | --- | --- | --- |
| FND-01 | 1.1-1.2, 3.1-3.4 | 建立可构建、可启动的 Greenfield 基线，保留后续 Brownfield 所需的规范、回归和数据边界 | 4.1.13-4.1.14 | INTRODUCES |
| FND-02 | 6.1, 13.1-13.3 | 容器化启动，PostgreSQL/持久卷/readiness，重启后保留服务器状态 | 4.1.13-4.1.14, 4.3.31 | INTRODUCES |
| FND-03 | 6.5, 13.2 | 运行时配置、错误和秘密边界；配置缺失时诊断失败且不泄露秘密 | 4.1.22, 4.3.27-4.3.30 | INTRODUCES |
| FND-04 | 3.2-3.4, 9.7, 10.7 | 可重复迁移、稳定标识、事务/并发、审计和持久化 | 4.2.57, 4.3.19, 4.3.31 | INTRODUCES |
| FND-05 | 1.1.5, 6.7, 15.1, 15.4 | 生成结果稳定，多语言/帮助词汇可回退，固定公共词汇和帮助键可追踪 | 4.1.54-4.1.59 | INTRODUCES |

## RFP 对应条目原文

> 以下内容逐条誊录自 `CRM-Software-RFP-requirements.docx` 的 RFP 分析表。Requirement 列为原文；Verdict 和 Analysis 列保留该分析文档中的判断，不把它们提升为实施规格 MUST。

| RFP 编号 | Requirement 原文 | RFP 分析判定 | RFP 分析说明 |
| --- | --- | --- | --- |
| 4.1.13 | Run in a virtual environment if on premises | Y | E16 的 Dockerfile/容器可运行于虚拟机或容器平台。 |
| 4.1.14 | Run in a cloud environment | Y | E16 可容器化部署；云服务商和 SaaS 运维不在仓库内。 |
| 4.1.22 | Consistent date formats | Y | E2/E13 使用统一日期格式化和 locale；需统一 Buffalo 时区。 |
| 4.3.27 | City customizes notification wording/content/logo/fonts/colors | Z | E7 HTML email、E2/E16 branding、E13 翻译可组合；需集中通知模板资源。 |
| 4.3.28 | City selectively activates/deactivates notifications | Z | E6 可用设置/条件控制发送；无统一通知目录和渠道开关页。 |
| 4.3.29 | Multi-language messaging by customer preference | Z | E13 preferredLanguage/翻译 + E6 语言模板选择；不含机器翻译。 |
| 4.3.30 | Test environment before production changes | Z | 可用 E16 独立实例/数据库做 staging；无环境晋级、配置 diff 或审批产品能力。 |
| 4.3.31 | Robust backup process | T | README 只有备份运维入口，代码无完整数据库备份编排；需数据库/对象存储供应商和运维方案。 |

## 实施规格原文与规范强度

> 以下按节点整理实施规格的直接原文。原文来自 `original-requirements.md` 的原始规格部分；规范强度保留原文中的 `MUST`、`SHOULD`、`MAY`。没有直接规格条款的实现前置项明确标记，不将其伪装成客户要求。

### FND-01

| Source ID | Chain Relation | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 13.1.1 | DEPENDS_ON | MUST | 13.1.1	From the repository root, the single command docker compose up --build -d MUST launch the application and its declared database dependencies. | From repository root, the specified Compose command starts the application and declared database services. |
| 13.5.2 | DEPENDS_ON | MUST | 13.5.2	Every runtime dependency MUST be declared and available in the supplied evaluation environment. | Every required runtime dependency is declared and available in the evaluation environment. |
| 14.3.2 | DEPENDS_ON | MUST | 14.3.2	Delivery notes MUST demonstrate required behavior through public product surfaces and the declared launch, health, migration, and test operations. | Delivery must demonstrate required behavior using public product surfaces and declared startup/health/migration/test operations. |

### FND-02

| Source ID | Chain Relation | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 6.1.1 | INTRODUCES | MUST | 6.1.1	The solution MUST run in the containerised cloud-style environment defined in Chapter 13. | The solution runs in the containerized cloud environment defined in Chapter 13. |
| 6.1.2(a)-(b) | INTRODUCES | MUST | 6.1.2	The runtime data and dependency requirements are as follows:<br>	(a)	application state MUST reside in the supplied PostgreSQL database and declared persistent storage; and<br>	(b)	every required hosted dependency MUST be declared in the task runtime. | App state resides in supplied PostgreSQL and declared persistent storage; required hosted dependencies are declared in the runtime. |
| 13.1.1 | INTRODUCES | MUST | 13.1.1	From the repository root, the single command docker compose up --build -d MUST launch the application and its declared database dependencies. | The repository-root Compose command starts the app and declared database services. |
| 13.1.2 | INTRODUCES | MUST | 13.1.2	The application MUST:<br>	(a)	be reachable at APP_BASE_URL; and<br>	(b)	expose GET /healthz as a public health endpoint. | The app is reachable at configured `APP_BASE_URL`. |
| 13.1.3 | INTRODUCES | MUST | 13.1.3	The /healthz endpoint MUST:<br>	(a)	within 120 seconds of launch, return HTTP 200 and JSON containing status=ok and database=ok; and<br>	(b)	return a non-200 status while required migrations or database connectivity are unavailable. | `/healthz` returns HTTP 200 JSON with `status=ok` and `database=ok` only when dependencies and required migrations are usable; otherwise it is non-200. |
| 13.1.4 | INTRODUCES | MUST | 13.1.4	The application MUST apply required migrations automatically or through a documented non-interactive startup step invoked by the compose configuration. | Required migrations are applied automatically or by a documented non-interactive Compose startup step. |
| 13.2.1-13.2.3, Table 13.2.1-A | INTRODUCES | MUST | 13.2.1	The implementation MUST accept and apply the public runtime configuration inputs in Table 13.2.1-A.<br>Table 13.2.1-A : Required public configuration<br>Variable<br>Purpose<br>APP_BASE_URL<br>Externally reachable application origin.<br>DATABASE_URL<br>PostgreSQL connection string.<br>SESSION_SECRET<br>Application session signing/encryption secret.<br>BENCHMARK_TIMEZONE<br>America/New_York.<br>BENCHMARK_NOW<br>Deterministic fixture instant for scheduled behavior.<br>BENCHMARK_SEED<br>Deterministic seed identifier.<br>CIVICWORKS_*<br>CivicWorks discovery, token, webhook secret, and run identifier.<br>MAP_*<br>Mapping fixture discovery and token.<br>MAIL_*<br>SMTP and capture-API discovery and credentials.<br>OIDC_* / SAML_*<br>Identity-provider discovery and client configuration.<br>CRM_API_CLIENT_ID / CRM_API_CLIENT_SECRET<br>Public fixture client used to obtain scoped CRM API tokens.<br>WORKFLOW_*<br>OAuth workflow-target discovery and client credentials.<br><br>13.2.2	The implementation MUST:<br>	(a)	read the public configuration inputs at runtime; and<br>	(b)	fail health readiness with a diagnostic when a required value is absent or malformed.<br><br>13.2.3	The application MUST obtain public fixture hostnames, ports, tokens, and secrets from the supplied runtime configuration. | Public runtime configuration inputs are accepted/applied; required config errors prevent readiness with a diagnostic; fixture hosts/ports/tokens/secrets are read from the declared runtime configuration vocabulary. |
| 13.3.1 | INTRODUCES | MUST | 13.3.1	PostgreSQL data and uploaded attachment bytes MUST use declared persistent volumes. | PostgreSQL data and uploaded attachment bytes use declared persistent volumes. |
| 13.3.2 | INTRODUCES | MUST | 13.3.2	Restarting only the application container MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state. | App-container-only restart preserves the enumerated server state, including accounts, requests, drafts, workflows, audits, file metadata and integration recovery state. |
| 13.5.1-13.5.2 | INTRODUCES | MUST, MAY | 13.5.1	The runtime MAY include the application, PostgreSQL, worker, queue, and declared static-file service containers.<br><br>13.5.2	Every runtime dependency MUST be declared and available in the supplied evaluation environment. | Runtime may use the listed service types; every required dependency is declared and available. |
| 3.4.2 | INTRODUCES | MUST | 3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained. | With database and persistent volumes retained, server-saved changes survive browser refresh and app-container restart. |
| 14.2.1 | INHERITS | 未直接规定 | 14.2.1	Evaluation may launch a clean baseline, migrate an existing baseline database, restart the application, and repeat startup to verify Chapter 3. | Evaluation may use clean startup, migrate an existing baseline database, restart, and repeat startup to check regression. |

### FND-03

| Source ID | Chain Relation | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 13.1.3 | INTRODUCES | MUST | 13.1.3	The /healthz endpoint MUST:<br>	(a)	within 120 seconds of launch, return HTTP 200 and JSON containing status=ok and database=ok; and<br>	(b)	return a non-200 status while required migrations or database connectivity are unavailable. | Health reports ready only when required dependencies and migrations are usable; otherwise non-200. |
| 13.2.1-13.2.3 | INTRODUCES | MUST | 13.2.1	The implementation MUST accept and apply the public runtime configuration inputs in Table 13.2.1-A.<br>Table 13.2.1-A : Required public configuration<br>Variable<br>Purpose<br>APP_BASE_URL<br>Externally reachable application origin.<br>DATABASE_URL<br>PostgreSQL connection string.<br>SESSION_SECRET<br>Application session signing/encryption secret.<br>BENCHMARK_TIMEZONE<br>America/New_York.<br>BENCHMARK_NOW<br>Deterministic fixture instant for scheduled behavior.<br>BENCHMARK_SEED<br>Deterministic seed identifier.<br>CIVICWORKS_*<br>CivicWorks discovery, token, webhook secret, and run identifier.<br>MAP_*<br>Mapping fixture discovery and token.<br>MAIL_*<br>SMTP and capture-API discovery and credentials.<br>OIDC_* / SAML_*<br>Identity-provider discovery and client configuration.<br>CRM_API_CLIENT_ID / CRM_API_CLIENT_SECRET<br>Public fixture client used to obtain scoped CRM API tokens.<br>WORKFLOW_*<br>OAuth workflow-target discovery and client credentials.<br><br>13.2.2	The implementation MUST:<br>	(a)	read the public configuration inputs at runtime; and<br>	(b)	fail health readiness with a diagnostic when a required value is absent or malformed.<br><br>13.2.3	The application MUST obtain public fixture hostnames, ports, tokens, and secrets from the supplied runtime configuration. | Public runtime config inputs are applied; missing/invalid required values prevent readiness with a diagnostic; public fixture connection inputs come from runtime configuration. |
| 6.5.4 | INTRODUCES | MUST | 6.5.4	Secrets MUST be obtained from runtime configuration and remain confined to the server-side runtime. | Secrets are obtained from runtime config and limited to server-side runtime. |
| 14.2.3-14.2.4 | INTRODUCES | MUST | 14.2.3	Evaluation may inspect public API responses, browser-visible state, mail and mapping fixture records, CivicWorks records and callbacks, PostgreSQL-persisted application state through supported application surfaces, and declared logs.<br><br>14.2.4	Each control or endpoint MUST produce the observable domain state and required side effects defined by the applicable provisions. | Evaluation may inspect public API/browser results, declared fixture records and logs; each control/endpoint produces required observable domain state and side effects. |
| 3.3.5 | INHERITS | MUST | 3.3.5	Existing API clients MUST continue to receive valid authentication and permission behavior for unchanged baseline endpoints. | Existing API clients retain authentication/permission behavior for unchanged baseline endpoints. |

### FND-04

| Source ID | Chain Relation | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 3.1.3 | INTRODUCES | MUST | 3.1.3	Seeded organisations, users, roles, constituents, requests, workflow definitions, and audit records MUST remain addressable after migrations. | Seed orgs/users/roles/constituents/requests/workflow definitions/audit records remain addressable after migration. |
| 3.2.2-3.2.3 | INTRODUCES | MUST | 3.2.2	The implementation MUST extend the baseline and continue to use its persisted records, authentication, and permission model.<br><br>3.2.3	Migration code MUST be repeatable: applying migrations to an already migrated database MUST preserve the existing record set and identifiers. | Extend baseline and keep its persistent records, authentication and permission model; reapplying migrations preserves existing record set and identifiers. |
| 3.3.1, 3.3.4 | INTRODUCES | MUST | 3.3.1	The baseline launch command MUST continue to start the application with a clean database and with an existing migrated database.<br><br>3.3.4	Existing attachments, history entries, ownership, department membership, and stable record identifiers MUST remain associated with their records. | Clean and existing-migration databases start; existing attachments, history, ownership, department membership and stable IDs remain associated. |
| 3.4.2 | INHERITS | MUST | 3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained. | Server-saved changes survive refresh and app-container restart while DB/volumes are retained. |
| 9.7.2 | INTRODUCES | MUST | 9.7.2	Each audit event MUST contain entity type and identifier, event type, actor type and identifier, UTC timestamp, source channel, and before and after values for changed fields. | Audit entries expose required identifiers, event/actor/time and before/after values as applicable. |
| 10.7.1-10.7.2 | INTRODUCES | MUST | 10.7.1	Mutable service-request, workflow, branding, content, and custom-field resources MUST expose a version or updated_at value used for optimistic concurrency.<br><br>10.7.2	An update based on a stale version MUST:<br>	(a)	return HTTP 409, error code VERSION_CONFLICT, and the current version; and<br>	(b)	retain the current version and its values in the persisted resource. | Mutable resources expose version/updated time; stale update returns HTTP 409 `VERSION_CONFLICT` with current version and does not roll back the persisted object. |
| 13.1.4 | INTRODUCES | MUST | 13.1.4	The application MUST apply required migrations automatically or through a documented non-interactive startup step invoked by the compose configuration. | Required migrations run automatically or via documented non-interactive startup. |
| 14.2.1 | INTRODUCES | 未直接规定 | 14.2.1	Evaluation may launch a clean baseline, migrate an existing baseline database, restart the application, and repeat startup to verify Chapter 3. | Evaluation may migrate existing baseline DB, restart app, and repeat startup. |

### FND-05

| Source ID | Chain Relation | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| 5.3.1 | INTRODUCES | INHERITS | 5.3.1	The same status, date, actor, and source vocabulary SHOULD be used across detail views, search, reports, exports, and integrations. | Detail, search, reports, exports and integrations use consistent status/date/participant/source vocabulary. |
| 6.7.1-6.7.3 | INTRODUCES | MUST | 6.7.1	The public-portal language requirements are as follows:<br>	(a)	the portal MUST support English, Spanish, and Vietnamese; and<br>	(b)	English is the default and fallback language.<br><br>6.7.2	The language selector MUST:<br>	(a)	be available before and after sign-in;<br>	(b)	persist the selection for the browser session; and<br>	(c)	persist the selection to the account of an authenticated constituent.<br><br>6.7.3	The translation-catalogue requirements are as follows:<br>	(a)	the supplied catalogue owns labels, validation messages, status labels, static content, and contextual help covered by this task; and<br>	(b)	a missing translation MUST render the corresponding English fallback text. | Public portal supports English/Spanish/Vietnamese with English default/fallback; language choice and translation catalog behavior are specified. |
| 7.13.2 | INTRODUCES | MUST | 7.13.2	Help content MUST be administrator-managed, versioned, localised through the supplied catalogue, and addressed by stable public help keys listed in Appendix 15.4. | Help content is admin-managed, versioned, localized through supplied catalog, and keyed per Appendix 15.4. |
| 15.1.1 and referenced table 15.1.1-A rows | INTRODUCES | MUST | 15.1.1	The controlled vocabularies MUST use the values in Table 15.1.1-A.<br>Table 15.1.1-A : Controlled vocabularies<br>Vocabulary<br>Values<br>Service-request status<br>DRAFT, SUBMITTED, TRIAGED, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED, REOPENED<br>Source channel<br>PORTAL_ANONYMOUS, PORTAL_AUTHENTICATED, STAFF_IN_PERSON, API<br>Origin class<br>EXTERNAL, INTERNAL<br>Constituent relationship<br>PRIMARY_REQUESTER, AFFECTED_RESIDENT, PROPERTY_OWNER, REPORTER, ORGANISATION_CONTACT<br>Reminder status<br>SCHEDULED, SNOOZED, COMPLETED, CANCELLED<br>Reminder channel<br>EMAIL, IN_APP<br>Language<br>EN, ES, VI<br>Custom-field type<br>TEXT, INTEGER, DECIMAL, DATE, DATETIME, BOOLEAN, SINGLE_CHOICE, MULTI_CHOICE | Controlled vocabulary uses the listed values. |
| 15.4.1 and referenced table 15.4.1-A rows | INTRODUCES | MUST | 15.4.1	The implementation MUST provide contextual help for the keys, surfaces, and initial English content in Table 15.4.1-A.<br>Table 15.4.1-A : Required help keys<br>Key<br>Surface<br>Initial English content<br>public.request.submit<br>Public request submission<br>Describe the issue, choose its type, and provide the location where City service is needed.<br>public.request.lookup<br>Anonymous status lookup<br>Enter the request number and the email used when the request was submitted.<br>staff.request.triage<br>Staff triage<br>Confirm the service type, owning department, location, priority, and possible duplicate group.<br>staff.request.reassign<br>Reassignment<br>Choose an authorised primary assignee and explain why responsibility is changing.<br>staff.request.bulk-update<br>Bulk update<br>Review the selected requests and confirm that the same change should apply to every eligible record.<br>admin.workflow.author<br>Workflow authoring<br>Choose a trigger, add conditions and actions, test the workflow, then activate it.<br>staff.report.create<br>Report creation<br>Choose a report, apply filters, grouping, and sorting, then save or export the result.<br>admin.branding.publish<br>Branding publication<br>Preview mobile, tablet, and desktop views before publishing the new brand version. | Required help keys, surfaces and initial English content are provided. |
| 7.1.2 | DEPENDS_ON | MUST | 7.1.2	The public font catalogue MUST contain System Sans, Inter, and Source Sans 3. | Public font catalog includes System Sans, Inter, and Source Sans 3. |
| 6.7.3, 7.13.2 | INHERITS | MUST | 6.7.3	The translation-catalogue requirements are as follows:<br>	(a)	the supplied catalogue owns labels, validation messages, status labels, static content, and contextual help covered by this task; and<br>	(b)	a missing translation MUST render the corresponding English fallback text.<br><br>7.13.2	Help content MUST be administrator-managed, versioned, localised through the supplied catalogue, and addressed by stable public help keys listed in Appendix 15.4. | Later translated public/help surfaces must preserve supported locale and safe English fallback. |

## RFP 与实施规格映射

> RFP 原文表达客户能力目标；实施规格原文表达当前任务的可执行行为和验收约束。下表沿用上方节点总表的责任边界，RFP 条目与实施规格条款是多对多关系，不把 RFP 的 Y/Z/M/N/T 提升为实施规格规范强度。

| 映射层级 | RFP 条目 | 实施规格条款 | 关系说明 |
| --- | --- | --- | --- |
| FND-01 | 4.1.13-4.1.14 | 1.1-1.2, 3.1-3.4 | 建立可构建、可启动的 Greenfield 基线，保留后续 Brownfield 所需的规范、回归和数据边界；Chain Relation：INTRODUCES |
| FND-02 | 4.1.13-4.1.14, 4.3.31 | 6.1, 13.1-13.3 | 容器化启动，PostgreSQL/持久卷/readiness，重启后保留服务器状态；Chain Relation：INTRODUCES |
| FND-03 | 4.1.22, 4.3.27-4.3.30 | 6.5, 13.2 | 运行时配置、错误和秘密边界；配置缺失时诊断失败且不泄露秘密；Chain Relation：INTRODUCES |
| FND-04 | 4.2.57, 4.3.19, 4.3.31 | 3.2-3.4, 9.7, 10.7 | 可重复迁移、稳定标识、事务/并发、审计和持久化；Chain Relation：INTRODUCES |
| FND-05 | 4.1.54-4.1.59 | 1.1.5, 6.7, 15.1, 15.4 | 生成结果稳定，多语言/帮助词汇可回退，固定公共词汇和帮助键可追踪；Chain Relation：INTRODUCES |

## 合并节点 C311-REF-FND 的条款落位

> `specification-first/episodes/C311-REF-FND/` 把 FND-01..05 合并为一个候选节点。下表说明本链每条实施规格条款在该节点中的落位：`已落实` 指由该节点的工作指令条款承担；`延后` 指依赖的产品面在该节点尚不存在，条款仍由 `project-contract/` 保持生效，等待引入该产品面的交付。工作指令条款号见 `specification-first/episodes/C311-REF-FND/R/work-order.md`。

| 链节点 | 实施规格条款 | 落位 | 工作指令条款或延后理由 |
| --- | --- | --- | --- |
| FND-01 | 13.1.1 | 已落实 | 3.1–3.4 |
| FND-01 | 13.5.2 | 已落实 | 1.3, 3.1–3.4, 10.3 |
| FND-01 | 14.3.2 | 已落实 | 13.1–13.9 |
| FND-01 | 1.1–1.2, 3.1–3.4 (range) | 按适用范围落实 | 1.1–1.5 and 13.3; 3.x regression clauses as rows below |
| FND-02 | 6.1.1 | 已落实 | 3.1–3.9 |
| FND-02 | 6.1.2(a)–(b) | 已落实 | 11.1; 3.4, 10.3 |
| FND-02 | 13.1.2 | 已落实 | 3.12, 5.1 |
| FND-02 | 13.1.3 | 已落实 | 5.2–5.5, 5.8, 11.8 |
| FND-02 | 13.1.4 | 已落实 | 11.3 |
| FND-02 | 13.2.1–13.2.3 | 部分落实 | 4.1–4.5 for inputs active at FND; later inputs follow R 4.1.3 activation points and 5.6 |
| FND-02 | 13.3.1 | 部分落实 | 3.5 for PostgreSQL; attachment volume deferred to the first attachment delivery |
| FND-02 | 13.3.2 | 部分落实 | 10.1, 11.7; accounts, requests, drafts, workflows, and audit deferred to their deliveries |
| FND-02 | 13.5.1–13.5.2 | 已落实 | 3.4 selects the permitted subset |
| FND-02 | 3.4.2 | 已落实 | 10.1, 11.7 |
| FND-02 | 14.2.1 | 仅观察 | Evaluation relaunch, restart, and clean start |
| FND-03 | 6.5.4 | 已落实 | 2.6, 4.5, 6.4, 7.6, 8.9, 10.2 |
| FND-03 | 14.2.3–14.2.4 | 仅观察 | — |
| FND-03 | 3.3.5 | 延后 | No API client or authenticated endpoint exists at FND |
| FND-04 | 3.1.3 | 延后 | Seeded organisations, users, roles, constituents, requests, workflows, and audit arrive with SYS and later chains; S 3.3.2 applies then |
| FND-04 | 3.2.2 | 已落实 | 11.1–11.2 |
| FND-04 | 3.2.3 | 已落实 | 11.4 |
| FND-04 | 3.3.1 | 已落实 | 11.5 |
| FND-04 | 3.3.4 | 延后 | Attachments, history, ownership, and memberships do not exist at FND; R 5.2.3 applies then |
| FND-04 | 9.7.2 | 延后 | No audited business event or audit read surface exists at FND; D 9.1.1 applies then |
| FND-04 | 10.7.1 | 已落实（帮助内容） | 12.5(f)–(g) expose `version` and `updated_at` on the first versioned resource |
| FND-04 | 10.7.2 | 延后 | No public mutation of a versioned resource exists at FND; H 3.2.3–3.2.5 applies with administrative help and later resources |
| FND-05 | 5.3.1 | 已落实（作为唯一来源） | 12.10–12.13 publish the shared vocabulary |
| FND-05 | 6.7.1 | 已落实 | 12.2–12.3 |
| FND-05 | 6.7.2 | 部分落实 | 12.19–12.21 cover pre-sign-in availability and browser-session persistence; account persistence is deferred to accounts |
| FND-05 | 6.7.3 | 已落实 | 12.1, 12.6, 12.13, 12.18 |
| FND-05 | 7.13.2 | 部分落实 | 12.4–12.7 cover stable keys, localisation, and versioned published help; administrator management and version history are deferred to administration |
| FND-05 | 15.1.1 | 已落实 | 12.10 |
| FND-05 | 15.4.1 | 已落实 | 12.4, 12.6, 11.6 |
| FND-05 | 7.1.2 | 延后 | Font catalogue belongs to branding |

## 来源与边界

- RFP 原文与判定：`CRM-Software-RFP-requirements.docx`；Requirement 列为 RFP 条目原文，Y/Z/M/N/T 是既有分析判断。
- 实施规格原文：`implementer-specification-draft-2026-08-23.docx`，通过本链 `original-requirements.md` 的原始规格部分整理；`MUST/SHOULD/MAY` 原样保留。
- `source-clauses.md` 只作为节点范围、适用性和行为映射索引；其摘要不替代实施规格原文。
- `INTRODUCES`、`INHERITS`、`EXTENDS`、`SUPERSEDES`、`DEPENDS_ON`、`INTEGRATES`、`REGRESSION_GATE`、`FINAL_GATE` 是 chain relation，不是 RFP 原文中的规范强度。
- 本文是需求整理与来源追踪文档，不代表对应链已经完成实现或通过验收。
