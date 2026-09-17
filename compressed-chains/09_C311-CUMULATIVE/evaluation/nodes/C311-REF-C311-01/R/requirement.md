# C311-REF-C311-01 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/09_C311-CUMULATIVE/evaluation/nodes/C311-REF-C311-01/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`15.1.1`、`Table 15.1.1-A`、`9.2.1`、`9.2.4`、`9.1.1`、`9.3.1`、`9.3.7`、`6.6.3`、`7.10.2`、`11.6.1`、`11.6.6`、`11.7.1`、`11.7.4`。

> 15.1.1 受控词汇必须使用表15.1.1-A中的值。
> 表 15.1.1-A ：受控词汇表
> 词汇
> 价值观
> 服务请求状态
> DRAFT、SUBMITTED、TRIAGED、ASSIGNED、IN_PROGRESS、RESOLVED、CLOSED、REOPENED
> 来源频道
> PORTAL_ANONYMOUS、PORTAL_AUTHENTICATED、STAFF_IN_PERSON、API
> 产地等级
> EXTERNAL, INTERNAL
> 构成关系
> PRIMARY_REQUESTER、AFFECTED_RESIDENT、PROPERTY_OWNER、REPORTER、ORGANISATION_CONTACT
> 提醒状态
> SCHEDULED、SNOOZED、COMPLETED、CANCELLED
> 提醒通道
> EMAIL, IN_APP
> 语言
> 英语、西班牙语、VI
> 自定义字段类型
> TEXT、INTEGER、DECIMAL、DATE、DATETIME、BOOLEAN、SINGLE_CHOICE、MULTI_CHOICE

> 9.2.1 一条服务请求记录必须包含表9.2.1-A中的字段和验证规则。
> 表 9.2.1-A：服务请求字段
> 场地
> 必填规则
> 请求ID
> 不可变的内部标识符。
> 请求号
> 提交时分配为 SR-YYYY-NNNNN；独特的;当 DRAFT 时缺席。
> 概括
> 必需的; 5-160 个 Unicode 字符。
> 描述
> 必需的; 10-5000 个 Unicode 字符；纯文本。
> 服务类型
> 所需的有效代码来自附录 15.2。
> 所属部门
> 必需的;默认来自服务类型。
> 议会区
> 附录 15.2 中的可选代码。
> 源频道
> PORTAL_ANONYMOUS、PORTAL_AUTHENTICATED、STAFF_IN_PERSON 或 API。
> 起源_类
> EXTERNAL 或 INTERNAL。
> 地位
> 状态来自 10.1.2。
> 主要请求者
> 提交时需要。
> 地点
> 结构化地址和可选的 WGS84 坐标。
> 重复组 ID
> 同一问题组的可选稳定标识符。
> 创建时间/更新时间
> 服务器生成的 ISO 8601 瞬间。

> 9.2.4 原始类覆盖必须：
> (a) 在提供非空理由的情况下，可供部门经理或行政人员使用；和
> (b) 审核先前值、新值、原因、参与者和时间。

> 9.1.1 组成记录必须包含表9.1.1-A中的字段和验证规则。
> 表 9.1.1-A ：组成字段
> 场地
> 规则
> 成分 ID
> 不可变的内部标识符。
> 显示名称
> 必需，1-120 个 Unicode 字符。
> 登录标识符
> 本地账户需要； 3-64 个字符；小写比较；字母、数字、点、下划线和连字符；全球独一无二。
> 电子邮件
> 门户帐户至少需要一个；有效地址；经过验证的登录电子邮件之间不区分大小写的唯一性。
> 电话号码
> 零到三个 E.164 值，每个值标记为 MOBILE、HOME 或 WORK。
> 地址
> 零到五个结构化地址；其中一个可能是主要的。
> 主要类别
> 恰好一个活动类别代码。
> 首选语言
> EN、ES 或 VI；默认 EN。
> 电子邮件选择退出
> 布尔值；默认为 false；如果为 true，则从联系人电子邮件导出中排除该地址。

> 9.3.1 链接成分关系类型为 PRIMARY_REQUESTER、AFFECTED_RESIDENT、PROPERTY_OWNER、REPORTER 和 ORGANISATION_CONTACT。

> 9.3.7 每个后续操作必须生成一个仅附加记录，其中包含操作类型、参与者、UTC 时间戳、本地显示时间、请求、可见性和可报告负载。

> 6.6.3 以下 API、事件和导出时间戳规则适用：
> (a) 时间戳必须使用带有显式 UTC 偏移量的 ISO 8601；和
> (b) UTC 时间戳应使用 Z 后缀。

> 7.10.2 每个服务请求必须携带源通道和 EXTERNAL 或 INTERNAL 的起源类。默认和覆盖规则在第 9 章中定义。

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

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

