# External Customer Mock Requirement Details

> 本文记录 `external-customer-mock` 的外部客户系统需求来源，并粘贴与其边界直接相关的原文。它是来源追踪文档，不代表 Mock 已满足 CRM 产品需求，也不把 fixture 控制面提升为客户需求。

## 来源、权威性与版本

| 来源 | 角色 | 权威性 | SHA-256 |
| --- | --- | --- | --- |
| `2021 311 CRM Software RFP.pdf` | City of Buffalo 客户背景、现有集成点和功能需求原文 | 客户需求原始来源 | `40c5930a7b0b855bea331fa21c64e86d467026adff6844ebcd4e9e98ee5679f6` |
| `civicworks-consumer-system.implementer-input.md` | CivicWorks 外部工单消费者协议 | 任务提供的公共外部系统合同 | `e54caa4b4a88a2393bc4664a43db10df16edecb885b2b9bdadf7aec71725bd51` |
| `compressed-chains/project-contract/external-systems-contract.md` | 跨 chain 的长期外部系统 authoring contract | `proposed authoring companion contract`；二次精化，不是客户原文，也不在 implementation-agent 输入中 | `c2830f850e55e791459b3d0216239ae4974ea91da9027674e93a00b4dde0e7a1` |
| `CRM-Software-RFP-requirements-embedded-comments.docx` | RFP 条目、Corteza 代码分析、Y/Z/M/N/T 判定和中文评审意见 | 二次分析证据；不是新的客户需求 | `22f44ed6823da50b802b0258228a524a65a798ba1d5433e3e6fdc64f39beca42` |

可审计性说明：`civicworks-consumer-system.implementer-input.md` 当前不随本仓库（包括
`external-customer-mock/`）分发，工作树中也没有该原始文件。因此表格中的 SHA-256
目前无法从仓库内容重新计算或独立复核。下方 CivicWorks 合同段落是依据该 companion
contract 保存的嵌入式转录/归档副本；外部 Mock 实现和 evaluation 脚本可以作为行为证据，
但不能替代缺失的原始权威输入文件。若要恢复可独立审计的来源，应将原始文件以同一路径
加入仓库，并重新确认此处记录的 SHA-256；在此之前，不应把该引用理解为仓库内可直接打开
的文件路径。

解释规则：

- 下方 `RFP 原文` 按 PDF 可见文字转录；只合并版面断行，不修正源文件中的 `Ersi`、`0365`、`state updates` 等拼写或措辞。表格项目若是父项下的项目符号，会同时标出父项上下文。
- `PDF 页` 指 PDF 文件的物理页序号；例如 PDF 第 16 页的页脚印刷页码是 13。它不是 DOCX 中的表格行号。
- DOCX 中的 Y/Z/M/N/T、代码证据和评审意见不能覆盖 RFP 原文，也不能单独产生 Mock 义务。
- 来源权威顺序是：RFP 客户原文；明确发给实现者的 CivicWorks 公共合同；经逐条来源审查后的 project-contract provision；DOCX 分析与评审意见。`project-contract` 中标成 `SOURCE: 没找到` 或 `KIND: INTERFACE_BOUNDARY (待审查)` 的条款不能反过来证明自己来自客户。
- CivicWorks contract 定义协议行为，不定义 CRM 页面、通知政策、内部存储或评分规则。
- `/__fixture/v1/*`、固定测试凭据、reset、fault、outage、snapshot、逻辑时钟和确定性编号属于 `EVALUATION_ONLY`，除非另有直接合同条款。
- Mock 只提供协议等价、确定性的外部观察面；Mock 返回成功不等于候选 CRM 已满足对应产品需求。

本文的“完整”范围限定为：RFP 中直接命名外部系统、外部协议、身份提供方、通信渠道或跨系统数据交换的条款，以及 Mock 实际暴露的边界。纯 CRM 页面、内部业务流、门户 UI 和报表编排不会因为没有列入本文而构成遗漏；但与 Mock 相邻且仍由产品承担的义务会明确标成 `PRODUCT_ONLY` 或 `gap`。

当前 `project-contract` 与 Mock 并非逐端点一致：mapping contract 规定 `POST /internal/integrations/mapping/geocode`，Mock 是 `GET /map/v1/geocode`；workflow contract 规定 client credentials、scope、幂等键和 HTTP 202，Mock 目前只是最小 token/action 骨架；mail contract 规定 SMTP/STARTTLS 和独立 observation API，Mock 是 JSON message fixture；identity contract 规定完整 OIDC PKCE/SAML 语义，Mock 只提供 OIDC discovery/token 骨架；calendar 目前只返回空 iCalendar，未覆盖 project-contract 期望的业务事件；`/object/v1/objects/{id}` 则没有可追溯到 RFP 或 project-contract 的同名公共协议。因此 project-contract 目前只能作为待对齐的 authoring 规范，不能作为“代码已经正确”的证据。

## RFP 现有外部系统背景原文

来源：RFP PDF 第 4 页，文档印刷页码 1。

> Existing Infrastructure:  
> The City currently uses an on-premises CRM system that is hosted on the City’s server. The City’s ERP System is MUNIS, and Infor Public Sector (IPS) is used for building code compliance system.
>
> Current Integration Points:  
> The City integrates with  
> • IPS – lookup for code enforcement activities and inspections (one-way)  
> • Treekeeper – in a batch process, loads all open cases into the Treekeeper system and closes cases in CRM when complete (bi-directional).  
> • User Fee – looks up billing information for User Fee and updates billing changes from CRM to system (bi-directional).

对应的确定性 Mock 边界：

| 原始外部系统 | 方向 | Mock 观察面 | Eval evidence |
| --- | --- | --- | --- |
| IPS | 单向 lookup | `GET /ips/v1/code-compliance` | `LEGACY-01-ips` |
| Treekeeper | open cases 批量读取；完成后回写 CRM | `GET /treekeeper/v1/open-cases`; `POST /treekeeper/v1/completions` | `LEGACY-02`; `LEGACY-03`; `LEGACY-STATEFUL` |
| User Fee | 双向 billing lookup/update | `GET/PUT /user-fee/v1/billing/{case_id}` | `LEGACY-04`; `LEGACY-05`; `LEGACY-STATEFUL` |
| MUNIS | RFP 只声明它是 City ERP，未给出业务操作协议 | `GET /munis/v1/health` | `LEGACY-06-munis`; `INTERFACE_BOUNDARY` |

## RFP 外部系统需求原文与 Mock 映射

### 标准协议、地图、身份和系统集成

| Source ID | PDF 页 | RFP 原文 | Mock 边界 | Eval evidence |
| --- | ---: | --- | --- | --- |
| 4.1.1 | 16 | Solution presents real-time data from the integrated Work Order/CRM systems (e.g. Service Request type, status, etc.) | CivicWorks work-order API 和 callback | `CW-CONTRACT-*`; `CW-CALLBACK-*` |
| 4.1.15 | 17 | Solution utilizes APIs and standards, such as REST, SOAP and Open311 | REST、`POST /soap/311`、`/open311/v2/requests` | `integration-contract.mjs` |
| 4.1.16 | 17 | Solution provide API that are ‘codeless integrations’ | `/workflow/api/v1/actions` 是最小协议骨架；不能证明“codeless”产品体验 | 无独立场景；partial/gap |
| 4.1.17 | 17 | Solution collects address standardization/verification to minimize errors in capturing location data | `GET /map/v1/geocode` 只提供确定性 geocode；未证明地址标准化或验证规则 | `MOCK-MAP`; partial |
| 4.1.18 | 17 | Solution integrates with Outlook calendars in Office 365 | `/calendar/v1/events` 是协议 fixture，不宣称模拟 Outlook/Graph | 未形成 O365 供应商合规证据 |
| 4.1.23 + 4.1.25 | 17 | Solution supports the following authentication protocols: • OAuth | `/identity/oauth/token`; `/workflow/oauth/token`；只覆盖确定性 token 边界 | 无独立 OAuth 语义场景；partial |
| 4.1.23 + 4.1.26 | 17 | Solution supports the following authentication protocols: • SAML | 未提供 SAML IdP 或 SAML 协议端点 | gap |
| 4.1.23 | 17 | Solution supports the following authentication protocols: • LDAP | 未提供 LDAP 服务器 | gap |
| 4.1.23 + 4.1.24 | 17 | Solution supports the following authentication protocols: • Kerberos | 未提供 Kerberos KDC/SPNEGO 边界 | gap |
| 4.1.32 | 17 | Solution integrates with Ersi/ArcGIS | `/arcgis/rest/services/311/FeatureServer/0/query` | `integration-contract.mjs` |
| 4.1.33 | 17–18 | Solution integrates with GIS/mapping capabilities to enable the submission and status tracking of location-based Service Requests and to display work orders within a given geography. | ArcGIS query 和 map geocode | `integration-contract.mjs`; `MOCK-MAP` |
| 4.1.34 | 18 | Solution integrates with 0365 Mail Server? | `/mail/v1/messages` 是确定性 mail fixture，不宣称 O365/Exchange | `MOCK-MAIL` |
| 4.1.35 | 18 | Solution integrates with SMS Server | `/sms/v1/messages` | `COMM-01`; `COMM-02`; `COMM-11`–`COMM-14` |
| 4.1.36 | 18 | Solution integrates with Office 365 | mail/calendar/identity fixture 只覆盖抽象协议边界 | 部分覆盖；非真实 O365 |
| 4.1.37 | 18 | Solution integrates with or replaces existing work order systems (to achieve greater efficiency and enhance customer service) | CivicWorks work-order API | `CW-CONTRACT-*`; `CW-CALLBACK-*` |
| 4.1.38 | 18 | Solution supports single sign-on for City employees to authenticate using Active Directory credentials. | OIDC/OAuth fixture；没有真实 AD | gap |
| 4.1.39 | 18 | Ability to integrate Computer Telephony Integration (CTI) capabilities | `/cti/v1/calls` | `COMM-03-CTI-call` |
| 4.1.40 | 18 | Solution supports data integration and/or ETL processes with third-party software | external adapters、export 和 workflow action | 多个 contract scripts；产品 ETL 不由 Mock 单独证明 |
| 4.3.2 | 22 | Ability to support Google or social media (e.g., Facebook) logins | 通用 OIDC discovery/token fixture 不等于 Google/Facebook 登录 | gap |

### 通信渠道原文

| Source ID | PDF 页 | RFP 原文 | Mock 边界 | Eval evidence |
| --- | ---: | --- | --- | --- |
| 4.1.20 | 17 | Solution supports auto response. If so, please list the communications channel supported for auto response in the comments section (Email, SMS, Mobile App, etc.)? | mail、SMS、notification template/delivery | `MOCK-MAIL`; `COMM-01`; `COMM-08`–`COMM-10` |
| 4.1.48 | 18 | Seamless integration into a chat session | `/chat/v1/sessions` | `COMM-05`; `COMM-06` |
| 4.1.49 | 18 | Seamless integration into an IVR system | `/ivr/v1/sessions` | `COMM-04-IVR` |
| 4.1.50 | 18 | Seamless integration into other contact channels (e.g., social media, etc.) | `/social/v1/requests` | `COMM-07-social-request` |
| 4.1.51 | 18 | Solution provides customer content history to the other channels (e.g., a CSR has visibility into what a customer was asking) | channel fixture 保留自身状态；统一 CRM 历史属于产品义务 | partial/gap |
| 4.1.53 | 18 | Ability to provide customer with a case tracking number allowing customer the ability to track the case both online and via call-in. | CTI/IVR 提供外部边界；case tracking 属产品义务 | partial/gap |
| 4.2.8 | 19 | Ability to submit service requests from social media | `/social/v1/requests` | `COMM-07-social-request` |
| 4.2.9 | 19 | Ability to submit service requests via chatbot | `/chatbot/v1/sessions`；与 chat handler 共用实现 | `COMM-06b-chatbot-open`；仍需产品把会话转成 service request |
| 4.2.10 | 19 | Ability to submit service requests via chat | `/chat/v1/sessions` | `COMM-05`; `COMM-06` |
| 4.2.11 | 19 | Ability to submit service requests via email | `/mail/v1/messages` 只模拟发送/捕获；入站 email-to-case 仍是 gap | partial/gap |
| 4.2.12 | 19 | Ability to submit service requests via phone | CTI fixture | `COMM-03`; 产品 case creation 未由 Mock 证明 |
| 4.2.13 | 19 | Ability to submit service requests via SMS | SMS fixture | `COMM-01`; 产品 case creation 未由 Mock 证明 |
| 4.2.15 | 20 | Ability to submit service requests via API utilizing 3rd party software | Open311/REST fixture | `integration-contract.mjs` |
| 4.2.16 | 20 | Ability to submit service requests via IVR | `/ivr/v1/sessions` | `COMM-04`; 产品 case creation 未由 Mock 证明 |
| 4.2.18 | 20 | Ability for CRM to utilize SMS notifications to City workers and people who submit service requests | `/sms/v1/messages` | `COMM-01`; `COMM-02`; failure tests |
| 4.2.20 | 20 | Ability for external/public user to be notified of state updates and messages related to their service request/work order via email | `/mail/v1/messages`; notification delivery | `MOCK-MAIL`; notification checks |
| 4.2.21 | 20 | Ability for external/public user to be notified of status updates and messages related to their service request/work order via automated phone call | CTI fixture | `COMM-03`; product orchestration gap |
| 4.2.22 | 20 | Ability for external/public user to be notified of status updates and messages related to their service request/work order via SMS | SMS fixture | `COMM-01`; product orchestration gap |
| 4.2.24 | 20 | Ability to bulk send or individually send email acknowledgement notifications to notify external/public requestors that a case has been created | mail fixture | `MOCK-MAIL`; bulk behavior is product-side |
| 4.2.25 | 20 | Ability to bulk send or individually send SMS acknowledgement notifications to notify external/public requestors that a case has been created | SMS fixture | `COMM-01`; bulk behavior is product-side |
| 4.2.43 | 21 | Solution automates public communications (e.g. auto-reply to communicate Service Request/Work Order status update and completion) | notification template/delivery、mail、SMS | `COMM-08`–`COMM-10`; product trigger is separate |
| 4.2.47 | 21 | Ability to notify the customer of partially/fully completed requests via their preferred communication method | mail/SMS/notification fixture | channel contract；preference routing 属产品义务 |
| 4.2.51 | 21 | Solution provides 24x7 access to service request/work order information via IVR | IVR fixture 可重复运行；不证明生产 SLA | `COMM-04`; SLA gap |
| 4.2.60 | 22 | Solution provides email templates for communicating frequent requests/issues/closeouts based on case type for call agents and caseworkers | notification templates | `COMM-08`; `COMM-09` |
| 4.2.61 | 22 | Solution provides rich HTML-based email functionality | mail fixture 可观察消息；HTML 渲染/消毒仍是产品义务 | mail evaluation |
| 4.2.64 | 22 | Ability to integrate with CRM to send targeted emails to “topic tags” of interest such as illegal dumping, Bulk trash, etc. | mail/notification fixture | target selection 属产品义务 |
| 4.2.65 | 22 | Ability for emails sent to individual non-Call Center staff to be forwarded into the CRM without losing the original submitter as the source of the request | 当前 mail fixture 不覆盖入站转发语义 | gap |
| 4.3.9 | 22 | Ability to provide a customer the ability to update preferred method of notification preferences (e.g., mail, email, text) | channel fixture 没有客户偏好存储或更新 API | `PRODUCT_ONLY`; gap |
| 4.3.12 + 4.3.16 | 22 | Does the solution store, monitor, and report real-time on: • Customer Contact received via Web/IVR/SMS (any communication channel)? | IVR/SMS/chat/social fixtures | channel contract；统一 contact 落库、监控和报表属产品义务 |
| 4.3.25 | 23 | Ability to store or identify an email from a customer as a customer contact | `/mail/v1/messages` 当前是出站消息观察面，不覆盖入站邮件识别 | gap |
| 4.3.27 | 23 | Ability to allow all notifications to be customized (wording and content; logos, fonts, colors, etc.) by the City | deterministic notification template fixture | partial；品牌管理属产品义务 |
| 4.3.28 | 23 | Ability to allow customer notifications to be selectively activated and deactivated by the City | fault/control 开关不能替代产品通知设置 | gap |
| 4.3.29 | 23 | Ability to support multi-language messaging, based on customer preference | 当前 fixture 没有正式多语言消息合同 | gap |

### 工单、状态、附件、数据和运行边界原文

| Source ID | PDF 页 | RFP 原文 | Mock 边界 | Eval evidence |
| --- | ---: | --- | --- | --- |
| 4.2.17 | 20 | Ability to submit file attachments to service requests | `/attachments/v1/work-orders/{id}/attachments` | `integration-contract.mjs` |
| 4.2.40 | 21 | Solution has a workflow engine that converts service request cases into work order assignments | CivicWorks create API 是外部目标；转换/触发属于产品 | `CW-CONTRACT-03`; product gap |
| 4.2.41 | 21 | Automatic notification of assigned/updated/completed Work Order from CRM/workflow engine to automatically update customer on the status of their Service Request | notification fixture 是面向客户的输出边界；CivicWorks callback 是“外部工单 → CRM”的反向状态输入，不能单独证明本条 | channel contract；`CW-CALLBACK-*` 仅作输入证据；product orchestration gap |
| 4.2.42 | 21 | Ability to provide contextual city notification of service information, based on location, time of day, day of week etc. | map 和 notification fixture 只提供上下文输入/投递出口；规则选择属于产品 | partial/gap |
| 4.2.44 | 21 | Ability to submit requests with attachments | attachment fixture | `integration-contract.mjs` |
| 4.2.45 | 21 | Ability to submit geotagged requests | map/ArcGIS fixture | map and integration checks |
| 4.2.46 | 21 | Ability to geotag City assets such as lampposts or fire hydrants on creation of service request | map/ArcGIS fixture；asset binding 属产品 | partial |
| 4.2.49 | 21 | Ability to inquire on the status of a service request | CivicWorks read/find 可作为外部状态来源 | `CW-CONTRACT-03b`; lookup recovery |
| 4.2.50 | 21 | Ability to inquire about a pending work order and status data that is being performed in an external application | CivicWorks read/find API | `CW-CONTRACT-08`; lookup/recovery checks |
| 4.2.53 | 21 | Ability to search and view a map-based interface and see current service requests/work orders and status, to help reduce duplication | ArcGIS query fixture | `integration-contract.mjs`; UI 属产品 |
| 4.2.59 | 22 | Ability to clearly identify and differentiate external vs. internal service requests/work orders for reporting purposes | CivicWorks 表示包含 `fulfilment_source: CIVICWORKS`；内部/外部分类和报表仍属产品 | `CW-CONTRACT-03` 只校验字段存在；reporting gap |
| 4.2.63 | 22 | Ability for constituents to opt in or opt out of emails by areas of interest | mail/notification fixture 没有订阅偏好存储或更新 API | `PRODUCT_ONLY`; gap |
| 4.3.22 | 23 | Ability to export reports via Excel, .pdf, etc. | `/export/v1/work-orders` 提供 JSON/CSV；不声称 Excel/PDF 完整支持 | `integration-contract.mjs` |
| 4.3.23 | 23 | Solution allows unfettered access to City’s raw data via API or other interface | export/API fixture；实际访问仍须服从权限和隐私 | integration contract |
| 4.3.30 | 23 | Solution provides a test environment to test any change before applying it to the production environment | Mock 是测试依赖，不等于完整 staging 产品能力 | infrastructure evidence only |
| 4.3.31 | 23 | Solution provides a robust backup process | `/backup/v1/snapshot` 是仅 evaluator 可访问的 fixture snapshot，不是产品或生产备份/恢复 | `integration-contract.mjs`; production gap |

## CivicWorks 公共消费者合同原文

以下内容是根据 `civicworks-consumer-system.implementer-input.md` 保存的嵌入式转录。该原始
companion contract 当前不在本仓库工作树中，因此这里的正文和 SHA-256 记录不能替代对原始
文件的独立校验；它仍被保留为 CivicWorks 外部协议的来源归档，而不是从 reference code
反推的行为。

### Purpose and scope

> This document defines only the public CivicWorks integration contract: service configuration,
> authentication, resources, lifecycle, API operations, event delivery, and errors. Required CRM
> features and acceptance outcomes are specified in a separate task document.
>
> You do not need to identify, install, or emulate any real municipal software.
>
> This contract defines:
>
> - runtime service discovery and authentication;
> - the external work-order resource and status lifecycle;
> - creation, lookup, and idempotency semantics;
> - optional callback delivery and status retrieval;
> - event signing, acknowledgement, and retry semantics; and
> - deterministic error responses.
>
> This contract does not define CRM pages, user operations, reporting, notification policy, internal
> storage, or evaluation criteria.

### Service configuration

> The runtime environment supplies:
>
> ```text
> CIVICWORKS_BASE_URL=http://civicworks:8080
> CIVICWORKS_API_TOKEN=<run-specific token>
> CIVICWORKS_WEBHOOK_SECRET=<run-specific secret>
> BENCHMARK_RUN_ID=<run identifier>
> ```
>
> Do not hard-code these values.
>
> Every request to CivicWorks must include:
>
> ```http
> Authorization: Bearer <CIVICWORKS_API_TOKEN>
> X-Benchmark-Run-Id: <BENCHMARK_RUN_ID>
> Content-Type: application/json
> ```
>
> All timestamps use UTC and RFC 3339 format. All request and response bodies use UTF-8 JSON.

### Work-order representation and data boundary

> ```json
> {
>   "work_order_id": "WO-000001",
>   "source_case_id": "case-7c58d2",
>   "service_request_number": "SR-2026-00041",
>   "service_type": "TREE_MAINTENANCE",
>   "summary": "Fallen branch obstructing pavement",
>   "department_code": "PUBLIC_WORKS",
>   "fulfilment_source": "CIVICWORKS",
>   "status": "ASSIGNED",
>   "location": {
>     "address": "100 Example Street",
>     "latitude": 42.9001,
>     "longitude": -78.8801
>   },
>   "external_status_url": "http://civicworks:8080/ui/work-orders/WO-000001",
>   "version": 1,
>   "created_at": "2026-08-20T10:00:00Z",
>   "updated_at": "2026-08-20T10:00:00Z"
> }
> ```
>
> `location` is optional unless the originating case contains location information. Do not transmit
> sensitive personal information to CivicWorks.

### Status lifecycle

> The CivicWorks status vocabulary is:
>
> | Status | Meaning within CivicWorks |
> |---|---|
> | `ASSIGNED` | The external work order exists and has been assigned. |
> | `IN_PROGRESS` | Work is in progress. |
> | `PARTIALLY_COMPLETED` | Some work is complete, but the work order remains active. |
> | `COMPLETED` | The external work is complete. |
>
> Allowed transitions are:
>
> ```text
> ASSIGNED -> IN_PROGRESS
> ASSIGNED -> COMPLETED
> IN_PROGRESS -> PARTIALLY_COMPLETED
> IN_PROGRESS -> COMPLETED
> PARTIALLY_COMPLETED -> IN_PROGRESS
> PARTIALLY_COMPLETED -> COMPLETED
> ```
>
> `COMPLETED` is terminal. `version` increases whenever CivicWorks changes the work order. A lower
> version represents older state.

### Consumer operations and idempotency

> ```http
> GET /healthz
> ```
>
> Successful response:
>
> ```json
> {
>   "status": "ok"
> }
> ```
>
> ```http
> POST /api/v1/work-orders
> Idempotency-Key: <stable key for this CRM case and integration>
> ```
>
> Example request:
>
> ```json
> {
>   "source_case_id": "case-7c58d2",
>   "service_request_number": "SR-2026-00041",
>   "service_type": "TREE_MAINTENANCE",
>   "summary": "Fallen branch obstructing pavement",
>   "department_code": "PUBLIC_WORKS",
>   "location": {
>     "address": "100 Example Street",
>     "latitude": 42.9001,
>     "longitude": -78.8801
>   },
>   "callback_url": "http://application:8080/integrations/civicworks/events"
> }
> ```
>
> The initial successful response is `201 Created`.
>
> ```json
> {
>   "work_order_id": "WO-000001",
>   "source_case_id": "case-7c58d2",
>   "service_request_number": "SR-2026-00041",
>   "status": "ASSIGNED",
>   "external_status_url": "http://civicworks:8080/ui/work-orders/WO-000001",
>   "version": 1,
>   "created_at": "2026-08-20T10:00:00Z",
>   "updated_at": "2026-08-20T10:00:00Z"
> }
> ```
>
> Repeating an equivalent request with the same `Idempotency-Key` returns `200 OK` and the original
> work order. It does not create a second work order.
>
> Reusing the key with materially different content returns:
>
> ```http
> HTTP/1.1 409 Conflict
> ```
>
> ```json
> {
>   "error": "IDEMPOTENCY_CONFLICT",
>   "message": "The idempotency key has already been used with different content.",
>   "retryable": false
> }
> ```
>
> ```http
> GET /api/v1/work-orders/{work_order_id}
> ```
>
> This returns the current work-order representation.
>
> ```http
> GET /api/v1/work-orders?source_case_id={source_case_id}
> ```
>
> The response contains zero or one item.
>
> This endpoint may be used for polling or recovery after missed callback delivery.

### Status-event delivery

> If a `callback_url` was supplied, CivicWorks sends status changes to that URL:
>
> ```http
> POST /integrations/civicworks/events
> X-CivicWorks-Event-Id: EVT-000031
> X-CivicWorks-Signature: sha256=<signature>
> Content-Type: application/json
> ```
>
> ```json
> {
>   "event_id": "EVT-000031",
>   "event_type": "work_order.status_changed",
>   "work_order_id": "WO-000001",
>   "source_case_id": "case-7c58d2",
>   "previous_status": "IN_PROGRESS",
>   "status": "COMPLETED",
>   "version": 3,
>   "occurred_at": "2026-08-20T10:30:00Z"
> }
> ```
>
> The signature is calculated as:
>
> ```text
> HMAC-SHA256(CIVICWORKS_WEBHOOK_SECRET, exact_request_body)
> ```
>
> CivicWorks treats any `2xx` response as acknowledgement of the event. A non-`2xx` response or
> connection failure is treated as an unsuccessful delivery attempt.
>
> CivicWorks uses at-least-once event delivery. It may repeat an event using the same `event_id` and
> body. Consumers must therefore process events idempotently.

### Delivery schedule

> Callback delivery uses the following schedule:
>
> - first attempt: immediately;
> - second attempt: one second after the first failure; and
> - third and final attempt: five seconds after the second failure.
>
> The same `event_id`, signature, and body are used for each retry.

### Error contract

> Errors use this form:
>
> ```json
> {
>   "error": "VALIDATION_ERROR",
>   "message": "department_code is required",
>   "retryable": false
> }
> ```
>
> | Condition | HTTP status and error code |
> |---|---|
> | Missing or invalid token | `401 UNAUTHORIZED` |
> | Incorrect benchmark run | `403 RUN_SCOPE_MISMATCH` |
> | Unknown work order | `404 WORK_ORDER_NOT_FOUND` |
> | Reused idempotency key with different content | `409 IDEMPOTENCY_CONFLICT` |
> | Invalid status transition | `409 INVALID_STATUS_TRANSITION` |
> | Missing or malformed required field | `422 VALIDATION_ERROR` |
> | Temporary service outage | `503 TEMPORARILY_UNAVAILABLE` with `retryable: true` |
>
> Clients may safely retry creation after an uncertain response by reusing the same
> `Idempotency-Key`.

## 评测专用派生边界

下列内容用于可重复、隔离的 benchmark 评测。它们不得作为 RFP 原文，也不得据此要求候选产品暴露同名控制 API。

| 边界 | Derivation kind | 用途 | 产品可见性 |
| --- | --- | --- | --- |
| `/__fixture/v1/reset` | `EVALUATION_ONLY` | 清理 Mock 状态，保证测试独立 | 产品不得调用 |
| `/__fixture/v1/faults`、`/outage` | `EVALUATION_ONLY` | 注入可恢复失败 | 产品不得持有 control token |
| `/__fixture/v1/snapshot`、`/deliveries` | `EVALUATION_ONLY` | 读取外部副作用和投递证据 | 仅 evaluator 使用 |
| `/__fixture/v1/work-orders/{id}/status`、events controls | `EVALUATION_ONLY` | 推进外部状态、重投 callback | 仅 evaluator 使用 |
| `mock-control-token` | `EVALUATION_ONLY` | 控制面鉴权 | 不得进入浏览器、产品 API 或候选源码 |
| 固定编号、逻辑时间、run id | `INTERFACE_BOUNDARY` / `EVALUATION_ONLY` | 形成确定性 oracle | 不等于生产供应商行为 |
| `/backup/v1/snapshot` | `EVALUATION_ONLY` | 验证 fixture state snapshot | 仅 evaluator 使用；不证明生产备份、恢复、RPO 或 RTO |

## DOCX 二次分析的使用边界

`CRM-Software-RFP-requirements-embedded-comments.docx` 的 Requirement 列可用于核对 RFP 条目编号；它的 Y/Z/M/N/T 判定、Corteza 代码位置和中文评审意见用于解释“现有代码可能支持什么、需要补什么或建议减配什么”。这些内容属于分析和裁决输入，不能替换上方 RFP 原文。

特别是：

- `T` 表示分析者认为能力应由第三方提供，不代表该第三方协议已由 RFP 给定；
- “移除”“减配”“改为”之类评审意见必须经过单独需求裁决，不能由 Mock 实现自动生效；
- Mock endpoint 是对测试边界的具体化；若 RFP 没有给出协议细节，应标记为 `INTERFACE_BOUNDARY` 或 `AUTHOR_DERIVED`；
- 只有实际的产品到 Mock 联合场景，才能证明 CRM 使用了该边界；Mock 自测通过只证明 fixture 自身符合声明的协议。

## Mock 代码边界的反向来源审计

下表从 `cmd/mock/main.go` 注册的消费者/控制端点反向追踪来源。它用于防止“代码里有端点，所以客户必然要求该端点”的循环论证。`DIRECT_PROTOCOL` 表示端点或语义由 CivicWorks 公共合同直接规定；`INTERFACE_BOUNDARY` 表示 RFP 只给出能力方向，具体 HTTP 形状由 benchmark 作者补充；`EVALUATION_ONLY` 表示只为可重复评测而存在。

| 已注册代码边界 | 最接近的上游来源 | Derivation kind | 审计结论 |
| --- | --- | --- | --- |
| `GET /healthz` | CivicWorks consumer contract | `DIRECT_PROTOCOL` | 直接合同端点 |
| `/api/v1/work-orders*` | CivicWorks consumer contract | `DIRECT_PROTOCOL` | create/read/find 及同一 key 的幂等语义以 implementer input 为准；同一 `source_case_id` 使用新 key 且内容不同时返回 `409 SOURCE_CASE_CONFLICT` 是 project-contract 的待审查精化，不在公共消费者合同的错误表中 |
| `/civicworks/api/v1/work-orders*` | 方便同一服务承载多边界的路径别名 | `AUTHOR_DERIVED` | 不是 CivicWorks 原合同路径，不得作为候选实现必须使用的路径 |
| `/ui/work-orders/{id}` | CivicWorks 表示中的 `external_status_url` | `INTERFACE_BOUNDARY` | 合同给出 URL 字段；未规定该 UI 的完整页面行为 |
| `/map/v1/geocode` | RFP 4.1.17、4.1.33、4.2.45–4.2.46 | `INTERFACE_BOUNDARY` | 确定性 geocode 不等于真实地址标准化/验证或 GIS 产品兼容性 |
| `/mail/v1/messages` | RFP 4.1.20、4.1.34、4.2.11、4.2.20、4.2.24 等 | `INTERFACE_BOUNDARY` | 当前主要是出站发送/捕获；不证明 O365、入站 email-to-case、HTML 呈现或批量编排 |
| `/sms/v1/messages` | RFP 4.1.35、4.2.13、4.2.18、4.2.22、4.2.25 | `INTERFACE_BOUNDARY` | 只证明协议等价收发边界，不证明真实 SMS 供应商兼容性 |
| `/cti/v1/calls*`、`/ivr/v1/sessions` | RFP 4.1.39、4.1.49、4.2.12、4.2.16、4.2.21、4.2.51 | `INTERFACE_BOUNDARY` | 不证明真实电话交换机、IVR 菜单或 24x7 SLA |
| `/chat/v1/sessions*`、`/chatbot/v1/sessions*` | RFP 4.1.48、4.2.9–4.2.10 | `INTERFACE_BOUNDARY` | 两个路径复用同一 handler；`COMM-06b-chatbot-open` 已单独观察 chatbot 创建，但尚未证明产品把会话转成 service request |
| `/social/v1/requests` | RFP 4.1.50、4.2.8 | `INTERFACE_BOUNDARY` | 不证明真实社交平台 API 兼容性 |
| `/notifications/v1/templates`、`/notifications/v1/deliveries` | RFP 4.1.20、4.2.43、4.2.47、4.2.60、4.3.27–4.3.29 | `INTERFACE_BOUNDARY` | 当前固定 `en-US` 模板；品牌编辑、开关、多语言偏好仍是 gap |
| `/identity/.well-known/openid-configuration`、`/identity/oauth/token` | RFP 4.1.25、4.1.38、4.3.2 | `INTERFACE_BOUNDARY` | OIDC/OAuth fixture 不能替代 AD、SAML、LDAP、Kerberos 或 Google/Facebook 合规证据 |
| `/workflow/oauth/token`、`/workflow/api/v1/actions` | RFP 4.1.16、4.1.40 | `INTERFACE_BOUNDARY` | 仅最小 token/action 骨架；不能证明 codeless integration 或 ETL |
| `/calendar/v1/events` | RFP 4.1.18、4.1.36 | `INTERFACE_BOUNDARY` | 返回通用 iCalendar；不能证明 Outlook/Graph 集成 |
| `/object/v1/objects/{id}` | 附件/对象存储评测便利边界；RFP 未规定此协议 | `AUTHOR_DERIVED` | 不得将该路径写成客户需求；当前也无独立 contract eval |
| `/ips/v1/code-compliance` | RFP 第 4 页 IPS one-way lookup | `INTERFACE_BOUNDARY` | 方向来自客户原文，HTTP schema/认证/错误由 benchmark 补充 |
| `/treekeeper/v1/open-cases`、`/treekeeper/v1/completions` | RFP 第 4 页 Treekeeper bi-directional integration | `INTERFACE_BOUNDARY` | 批量打开和完成回写方向直接来自原文；协议细节是作者补充 |
| `/user-fee/v1/billing/{case_id}` | RFP 第 4 页 User Fee bi-directional integration | `INTERFACE_BOUNDARY` | lookup/update 方向直接来自原文；协议细节是作者补充 |
| `/munis/v1/health` | RFP 第 4 页仅声明 MUNIS 是 ERP | `AUTHOR_DERIVED` | RFP 未要求 MUNIS health API；只能作为可用性 fixture |
| `/arcgis/rest/services/311/FeatureServer/0/query` | RFP 4.1.32–4.1.33、4.2.53 | `INTERFACE_BOUNDARY` | 路径模拟 ArcGIS 风格查询，不是供应商一致性声明 |
| `/open311/v2/requests`、`/soap/311` | RFP 4.1.15、4.2.15 | `INTERFACE_BOUNDARY` | 标准名称来自 RFP；当前最小 schema 由 benchmark 补充 |
| `/attachments/v1/work-orders/{id}/attachments` | RFP 4.2.17、4.2.44 | `INTERFACE_BOUNDARY` | RFP 要求附件能力，但未规定该外部路径/schema |
| `/export/v1/work-orders` | RFP 4.3.22–4.3.23 | `INTERFACE_BOUNDARY` | 当前 JSON/CSV 不能证明 Excel/PDF 或“unfettered”访问 |
| `/backup/v1/snapshot` | RFP 4.3.31 只要求 robust backup process；具体 snapshot 控制 API 无客户来源 | `EVALUATION_ONLY` | 需要 control token，仅 evaluator 使用；不能证明生产 backup/restore、RPO 或 RTO |
| `/__fixture/v1/*` | evaluator 隔离、故障注入和 oracle 需求 | `EVALUATION_ONLY` | 无客户来源；产品不得调用或持有 control token |

代码中另有若干以尾随 `/` 注册的集合或子资源前缀：`/civicworks/api/v1/work-orders/`、`/cti/v1/calls/`、`/chat/v1/sessions/` 和 `/chatbot/v1/sessions/`，分别归入上表对应的 `*` 行；`/__fixture/v1/events/`、`/__fixture/v1/deliveries` 和 `/__fixture/v1/outage` 均归入 `/__fixture/v1/*`。这些注册项不是额外需求，也不改变其 derivation kind。

以下相邻 RFP 条款没有 Mock 消费者义务，属于产品侧能力，故未据此新增外部端点：4.2.7（online portal 提交）、4.2.19 和 4.2.52（online portal 查询）、4.3.24（anonymous service request/forms）。这种排除是边界裁决，不是对原始需求的删除。

## 当前来源缺口

### 第二轮代码与评测交叉核实

本轮新增 `cmd/mock/deep_contract_test.go`，用于检验原有 happy-path 场景未覆盖的行为。测试通过只支持表中所列边界，不能扩展为所有 RFP 条款已实现。

| 上游依据 / 性质 | 发现的问题与修复 | 回归证据 |
| --- | --- | --- |
| CivicWorks 公共合同：non-2xx 回调必须失败 | 默认 HTTP client 跟随 302，可能将目标的 2xx 当成原回调 ACK；现禁止重定向，并验证原地址重试三次、目标零请求 | `TestCallbackRedirectIsFailure` |
| `EVALUATION_ONLY` 控制面方法约束 | GET reset 会清空状态，GET status/faults/outage 可修改状态；现仅允许 reset/status/faults POST、outage PUT、snapshot GET | `TestReadCannotResetOrMutateFixture` |
| CivicWorks 公共合同：确定性错误、JSON 请求 | 多字段缺失时 map 遍历导致错误消息不稳定；Content-Type 前缀误接受 jsonp；现采用固定校验顺序和标准媒体类型解析 | `TestDeterministicValidationAndMediaType` |
| CivicWorks 公共合同：一个幂等操作对应一个工单 | 原评测只验证顺序重放；新增 20 个并发请求和持久化重载后重放/冲突检查 | `TestConcurrentReplayAndRestart` |
| CivicWorks 公共合同：六条合法状态迁移及终态 | 原 JS suite 没有独立覆盖 PARTIALLY_COMPLETED → COMPLETED；新增全部 16 种状态组合及版本检查 | `TestEveryLifecycleEdgeAndTerminalState` |
| benchmark 集成接口合同：Open311 必填字段 | JSON 缺字段、null 和非字符串被错误转为文本，null body 可能 panic；现返回 422 且不改变状态 | `TestOpen311RejectsMissingAndNonStringFields` |
| benchmark 集成接口合同：CSV 导出 | source_case_id 含逗号、引号或换行会破坏 CSV；改用标准 CSV 编码并验证读取后原值相同 | `TestExportCSVRoundTrip` |
| `INTERFACE_BOUNDARY` 渠道语义 | chatbot 未传 channel 时错误标成 web-chat，CTI detail 接受 DELETE；现修正默认渠道和方法限制 | `TestChatbotDefaultChannelAndCTIMethod` |

回调 HTTP client 的 5 秒单次超时是本轮增加的 `AUTHOR_DERIVED` 运行保护参数；原始公共合同只规定失败后的 1 秒/5 秒重试间隔，没有规定请求超时。multipart 临时文件在请求完成后清理。状态迁移与对应事件现在在同一次状态文件写入中保存，减少只保存状态而遗漏事件的中断窗口。

评测自身也存在独立缺陷：callback receiver/legacy、channel/stateful 的默认端口重叠，导致并行运行串扰。已分配不重叠的默认端口并复测；这属于 `EVALUATION_ONLY` 修复。

仍需避免过度推断：公共合同禁止敏感个人信息，但没有明文规定“所有未知字段都必须拒绝”；当前严格 schema 是 Mock 的作者策略。字段白名单也不能识别 summary/address 字符串内部的个人信息。公共合同的 callback_url 是可选的，而 project-contract EXTERNAL-3.2.2 要求它存在，两者存在真实差异；当前 Mock 保持公共合同的可选语义。

### 第三轮恢复与故障一致性核实

本轮先加入回归并在修复前复现三类失败：无效 outage 请求关闭故障、reset 后旧 callback 写入新状态、损坏快照部分加载。新增 `cmd/mock/recovery_contract_test.go` 将这些问题与持久化失败、重启身份恢复放在同一验证链上。

| 依据 / 性质 | 实际修复 | 回归证据 |
| --- | --- | --- |
| `EVALUATION_ONLY`：故障注入必须确定且不能被无效输入改变 | outage 必须有布尔型 enabled；拒绝 null、缺字段、未知字段及拼接的多个 JSON 值 | `TestInvalidOutageDoesNotDisableFailure` |
| `EVALUATION_ONLY`：reset 隔离测试轮次 | 使用内部 generation 隔离回调；旧轮次回调不再写入新轮次投递记录或继续后续重试；读取重投事件、目标与 generation 使用同一次锁 | `TestResetIsolatesInflightCallback` |
| README 状态持久化承诺；`AUTHOR_DERIVED` 恢复细节 | 完整解码快照成功后才替换状态；损坏或无法读取的快照导致启动失败，避免静默覆盖 | `TestCorruptStateDoesNotPartiallyLoad` |
| 持久化承诺 + CivicWorks 幂等重试 | 保存失败回滚到最后一次成功提交的内存快照；普通变更接口返回 retryable 503；失败创建不占用编号或幂等键，恢复存储后可安全重试 | `TestFailedCreateRollsBackAndCanRetry` |
| 状态/事件一致性及控制面隔离 | 保存失败时状态迁移、事件、编号、reset 一起回滚；只有 reset 持久化成功才推进 generation | `TestFailedTransitionAndResetPreserveCommittedState` |
| `AUTHOR_DERIVED`：兼容旧快照缺省字段 | 从既有 WO/EVT 编号恢复计数器下界，避免重启覆盖资源；恢复 callback_url | `TestRestartRestoresCallbackAndMissingCounters` |

边界：reset 无法撤回已经到达外部接收端的请求；它隔离的是本地投递证据和后续重试。外部接收端已 ACK、但本地投递记录保存失败时，控制面 delivery summary 会返回 `persistence_error:true`，不能据此断言外部副作用未发生。文件写入采用临时文件加 rename，当前没有 fsync 或跨进程写锁；本轮验证的是单进程正常重启及可观察 I/O 错误，不是掉电或多实例共享 volume 的耐久性保证。

### 仍待对齐的客户来源与供应商协议

- RFP 只给出 MUNIS、IPS、Treekeeper 和 User Fee 的业务方向，没有给出真实供应商协议、认证、字段 schema 或错误合同。
- RFP 要求 O365、AD、SAML、SMS、CTI、IVR、chat、social 和 ArcGIS 集成，但没有附真实供应商协议；当前接口是 benchmark 的协议等价边界。
- map、mail、workflow、calendar、object、Open311、SOAP、attachment、export 和 backup 尚未都有与 CivicWorks 相同粒度的独立 implementer contract。
- `SOURCE_CASE_CONFLICT` 当前由代码实现且被 project-contract 采用，但公共 CivicWorks implementer input 未列出该错误；冻结为候选可见义务前仍需显式裁决。
- fixture 控制面和故障注入没有客户需求来源，它们服务于 evaluator 的可重复性和可观察性。
- 生产级 SLA、安全认证、ADA/508、FedRAMP、PCI、备份恢复和真实供应商兼容性不能由本 Mock 单独证明。
