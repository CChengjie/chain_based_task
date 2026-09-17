# FED-CUMULATIVE 需求细则表

> 本文根据 `CRM-Software-RFP-requirements.docx` 与 `implementer-specification-draft-2026-08-23.docx` 整理。
> 实施规格条款是当前可执行需求的主来源；RFP 条目用于客户背景和需求映射。RFP 中的 Y/Z/M/N/T 是既有代码分析结论，不等同于本任务的验收通过状态。

## Chain 范围

| 项目 | 内容 |
| --- | --- |
| Chain | FED-CUMULATIVE |
| 节点 | FED-01..03 |
| 能力范围 | Federation、Discovery、节点信任、同步、mapping、feed 和搜索 |
| 需求主来源 | 实施规格 Chapter 1-15 |
| 客户背景来源 | RFP Chapter 4.1-4.3 |

## 需求细则总表

| 节点/责任范围 | 实施规格条款编号 | 需求细则 | RFP 对应条目 | 处理属性 |
| --- | --- | --- | --- | --- |
| FED-01 | 11.3, 6.5 | 联邦节点/身份信任和访问权限必须验证；当前规范没有独立 City311 federation 增量 | 4.1.25-4.1.26, 4.1.38 | INHERITED/NO DIRECT CITY311 DELTA |
| FED-02 | 11.3, 13.3, 14.2 | 同步、冲突、恢复和权限边界；不虚构未定义的同步合同 | 4.1.40, 4.1.43 | INHERITED/NO DIRECT CITY311 DELTA |
| FED-03 | 11.6-11.7, 14.1 | Discovery/index/search/feed 只能暴露授权资源 | 4.1.43, 4.3.20-4.3.23 | INHERITED/NO DIRECT CITY311 DELTA |

## RFP 对应条目原文

> 以下内容逐条誊录自 `CRM-Software-RFP-requirements.docx` 的 RFP 分析表。Requirement 列为原文；Verdict 和 Analysis 列保留该分析文档中的判断，不把它们提升为实施规格 MUST。

| RFP 编号 | Requirement 原文 | RFP 分析判定 | RFP 分析说明 |
| --- | --- | --- | --- |
| 4.1.25 | OAuth | Y | E8 有 OAuth2 服务和 OAuth/OIDC provider。 |
| 4.1.26 | SAML | Y | E8 的 SAML SP 服务和路由已实现。 |
| 4.1.38 | Active Directory single sign-on | Z | E8 的 SAML/OIDC 可由 AD 作为 IdP 间接实现；直接 AD/LDAP 未发现。 |
| 4.1.40 | Data integration/ETL with third-party software | Z | E3/E6/E14 提供 REST、HTTP、工作流和索引基础；复杂 ETL 需脚本、游标和重试。 |
| 4.1.43 | Federated site search | Z | E14 可索引 Corteza 资源；FAQ/Help/归档文章需内容映射和索引扩展。 |
| 4.1.54 | Multi-language capability | Y | E13 有资源翻译、语言列表和 preferredLanguage。 |
| 4.1.55 | Translate labels/static/dynamic/FAQ/help | Z | E13 可翻译 UI/页面/帮助；动态业务内容和 FAQ 需逐资源配置。 |
| 4.1.56 | Data labels and static content | Y | E13 资源翻译覆盖模块、字段、页面和静态 locale。 |
| 4.1.57 | Dynamic CMS content | Z | E2 Content 可翻译；无独立 CMS 内容类型和翻译工作流。 |
| 4.1.58 | FAQs | Z | 可用 Compose 模块/页面建 FAQ 并接入 E13；无现成 FAQ 模型。 |
| 4.1.59 | Help text | Y | 前端 locale 和资源翻译覆盖帮助文本。 |

## 实施规格原文与规范强度

> 以下按节点整理实施规格的直接原文。原文来自 `original-requirements.md` 的原始规格部分；规范强度保留原文中的 `MUST`、`SHOULD`、`MAY`。没有直接规格条款的实现前置项明确标记，不将其伪装成客户要求。

### FED-01

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| none for Corteza federation-node registration/trust | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | City311 spec does not require Corteza-to-Corteza federation nodes, trust handshakes, or federation node permissions. |
| 7.5.1-7.5.4, 11.3.2-11.3.8 | Separate customer identity behavior; not this node's federation-node mechanism | MUST | 7.5.1	Staff MUST be able to sign in through the supplied OpenID Connect provider and through the supplied SAML 2.0 provider.<br><br>7.5.2	External constituent accounts MUST be able to sign in through the supplied OpenID Connect provider.<br><br>7.5.3	The first federated sign-in MUST:<br>	(a)	create an account after the required claims in Chapter 11 are validated; and<br>	(b)	require explicit account-link confirmation before changing the account relationship when a verified email matches one existing local account.<br><br>7.5.4	The federated-session outcomes are as follows:<br>	(a)	federated logout MUST terminate the local session; and<br>	(b)	identity-provider errors MUST return the user to the login surface with a recoverable explanation.<br><br>11.3.2	OIDC interactive login MUST use Authorization Code with PKCE, validate issuer, audience, signature, expiry, nonce, and state, and request scopes openid profile email.<br><br>11.3.3	OIDC identity claims MUST:<br>	(a)	include sub, email, email_verified, name, actor_type, department_codes, district_codes, and roles; and<br>	(b)	set email_verified to true.<br><br>11.3.4	OIDC actor and role mapping is as follows:<br>	(a)	staff role values map as service_agent, supervisor, department_manager, workflow_designer, and platform_administrator; and<br>	(b)	public OIDC accounts require actor_type=constituent.<br><br>11.3.5	SAML login MUST:<br>	(a)	consume signed assertions from the published metadata; and<br>	(b)	receive persistent NameID, email, displayName, departmentCodes, districtCodes, and roles using the staff role vocabulary.<br><br>11.3.6	Federated-account lifecycle behavior MUST:<br>	(a)	create an active local account with the asserted immutable provider subject during just-in-time provisioning;<br>	(b)	update the account identified by that provider subject on later logins; and<br>	(c)	use the explicit linking flow for verified-email account linking.<br><br>11.3.7	Missing required claims, invalid signature, invalid audience, expired assertion, or disallowed actor type MUST return an authentication failure and leave the persisted account set unchanged.<br><br>11.3.8	Federated local sessions are governed as follows:<br>	(a)	a session expires after 30 minutes of inactivity or eight hours after issue, whichever occurs first; and<br>	(b)	a successful identity-provider logout MUST invalidate the session immediately. | City311 requires OIDC/SAML sign-in, validated claims, explicit account-link confirmation, safe failure, local session expiry/logout. Do not map these to generic data federation. |
| 4.3.3, 6.5.1 | PREREQUISITE/security constraint | MUST | 4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.<br><br>6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface. | Any exposed operation remains server-authorized independently of UI. |

### FED-02

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| none for generic federated structure/data synchronization | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | The City311 spec does not require cross-Corteza structure synchronization, inter-node record replication, federation conflicts, or resumable federation jobs. |
| 3.4.2, 13.3.2 | INHERITED only for named City311 resources | MUST | 3.4.2	Server-saved changes MUST persist across browser refresh and application-container restart when the database and persistent volume are retained.<br><br>13.3.2	Restarting only the application container MUST preserve accounts, requests, drafts, workflow definitions, audit entries, file metadata, and integration recovery state. | Persistence across refresh/app-container restart applies to City311 server-saved state; it does not imply distributed synchronization. |
| 4.2.3, 4.3.3, 6.5.1 | PREREQUISITE/security constraint | MUST | 4.2.3	Cross-boundary records MUST:<br>	(a)	be omitted from lists and search results; and<br>	(b)	return a permission error when directly addressed.<br><br>4.3.3	The role and record-scope permission model in Table 4.1.1-A MUST govern both UI routes and the corresponding service operations, with a user-readable access-denied state for out-of-scope attempts.<br><br>6.5.1	Every server operation MUST enforce authentication and authorisation independently of the client interface. | Any City311 record exposure remains subject to department/district authorization. |

### FED-03

| Source ID | 适用性 | 规范强度 | 实施规格原文 | 行为与验收映射 |
| --- | --- | --- | --- | --- |
| none for generic federation discovery/feed/index | NO DIRECT SOURCE CLAUSE | 未直接规定 | 无直接实施规格条款；该项属于实现前置、作者派生或 source gap。 | City311 spec does not require federated discovery resources, peer feeds, or search indexes. |
| 7.9.3-7.9.4, 12.2.2 | INHERITED/owned by C311 request search | MUST | 7.9.3	The request-access journeys are as follows:<br>	(a)	an authenticated constituent MUST be able to view their linked requests; and<br>	(b)	an anonymous visitor MUST be able to look up one request by exact request number and submitted email.<br><br>7.9.4	Status lookup MUST show the public status and public history, comprising public actions, public timestamps, and responsible departments.<br><br>12.2.2	The request queue MUST filter by status, service type, department, district, origin class, source channel, assignee, collaborator, category, created range, and duplicate group. | Constituent request history, public status and staff queue filters have source-defined behavior; these do not imply federation discovery. |
| 11.2.1-11.2.4, 15.3.1-15.3.2 | Separate mapping fixture contract | MUST | 11.2.1	The mapping service contract uses:<br>	(a)	MAP_BASE_URL and MAP_API_TOKEN for service discovery and credentials; and<br>	(b)	UTF-8 JSON and Authorization: Bearer <MAP_API_TOKEN> for requests.<br><br>11.2.2	POST /api/v1/geocode:<br>	(a)	accepts {"address": string}; and<br>	(b)	returns HTTP 200 with address, latitude, longitude, precision_digits: 4, and provider: BENCHMARK_MAP on success.<br><br>11.2.3	The mapping fixture responds as follows:<br>	(a)	a recognised public fixture address returns its fixed coordinates from Appendix 15.3; and<br>	(b)	an unrecognised address returns HTTP 404 and {"error":"ADDRESS_NOT_FOUND","retryable":false}.<br><br>11.2.4	Mapping-service failures are represented as follows:<br>	(a)	missing authentication returns 401 MAP_UNAUTHENTICATED; and<br>	(b)	a controlled outage returns 503 MAP_TEMPORARILY_UNAVAILABLE with retryable=true.<br><br>15.3.1	The mapping fixture MUST return the deterministic geocoding responses in Table 15.3.1-A.<br>Table 15.3.1-A : Deterministic geocoding responses<br>Input address<br>Latitude<br>Longitude<br>100 Example Street, Buffalo, NY 14201<br>42.9001<br>-78.8801<br>200 Example Avenue, Buffalo, NY 14202<br>42.9010<br>-78.8810<br>300 Sample Road, Buffalo, NY 14203<br>42.8995<br>-78.8775<br><br>15.3.2	Mapping-fixture address handling:<br>	(a)	trims outer whitespace before comparison;<br>	(b)	collapses repeated internal spaces before comparison;<br>	(c)	compares case-insensitively; and<br>	(d)	returns the canonical address shown in Table 15.3.1-A. | Deterministic geocoding is required; it is not Corteza federation discovery or a generic mapping API. |

## RFP 与实施规格映射

> RFP 原文表达客户能力目标；实施规格原文表达当前任务的可执行行为和验收约束。下表沿用上方节点总表的责任边界，RFP 条目与实施规格条款是多对多关系，不把 RFP 的 Y/Z/M/N/T 提升为实施规格规范强度。

| 映射层级 | RFP 条目 | 实施规格条款 | 关系说明 |
| --- | --- | --- | --- |
| FED-01 | 4.1.25-4.1.26, 4.1.38 | 11.3, 6.5 | 联邦节点/身份信任和访问权限必须验证；当前规范没有独立 City311 federation 增量；处理属性：INHERITED/NO DIRECT CITY311 DELTA |
| FED-02 | 4.1.40, 4.1.43 | 11.3, 13.3, 14.2 | 同步、冲突、恢复和权限边界；不虚构未定义的同步合同；处理属性：INHERITED/NO DIRECT CITY311 DELTA |
| FED-03 | 4.1.43, 4.3.20-4.3.23 | 11.6-11.7, 14.1 | Discovery/index/search/feed 只能暴露授权资源；处理属性：INHERITED/NO DIRECT CITY311 DELTA |

## 来源与边界

- RFP 原文与判定：`CRM-Software-RFP-requirements.docx`；Requirement 列为 RFP 条目原文，Y/Z/M/N/T 是既有分析判断。
- 实施规格原文：`implementer-specification-draft-2026-08-23.docx`，通过本链 `original-requirements.md` 的原始规格部分整理；`MUST/SHOULD/MAY` 原样保留。
- `source-clauses.md` 只作为节点范围、适用性和行为映射索引；其摘要不替代实施规格原文。
- `DELTA`、`INHERITED`、`PREREQUISITE`、`AUTHOR-DERIVED` 等是链条处理属性，不是 RFP 原文中的规范强度。
- 本文是需求整理与来源追踪文档，不代表对应链已经完成实现或通过验收。
