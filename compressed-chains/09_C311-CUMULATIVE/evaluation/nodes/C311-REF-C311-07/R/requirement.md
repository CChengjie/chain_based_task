# C311-REF-C311-07 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/09_C311-CUMULATIVE/evaluation/nodes/C311-REF-C311-07/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`7.4.1`、`7.4.4`、`11.5.1`、`11.5.8`、`11.2.1`、`11.2.4`、`15.3.1`、`15.3.2`、`Table 15.3.1-A`、`7.3.5`、`11.4.1`、`11.4.5`、`11.1.1`、`11.1.3`、`10.2.1`、`10.2.5`、`13.2.1`、`13.2.3`、`6.5.4`。

> 7.4.1 员工提醒日历必须支持通过提供的日历交换界面导入和导出 ICS。

> 7.4.4 对于使用 STATUS:CANCELLED 的 ICS 事件：
> (a) 现有的UID必须标记相应的提醒已取消；和
> (b) 未知的 UID 必须被忽略并在导入摘要中报告。

> 11.5.1 该夹具提供 MAIL_SMTP_HOST、MAIL_SMTP_PORT、MAIL_SMTP_USERNAME、MAIL_SMTP_PASSWORD、MAIL_API_BASE_URL 和 MAIL_API_TOKEN。

> 11.5.8 组合消息附件集可以包含：
> (a) 最多三个附件，每个附件最多为 5 MiB；和
> (b) 仅 image/jpeg、image/png、application/pdf、text/plain 和 application/vnd.openxmlformats-officedocument.wordprocessingml.document 媒体类型。

> 11.2.1 地图服务合约使用：
> (a) MAP_BASE_URL 和 MAP_API_TOKEN 用于服务发现和凭证；和
> (b) UTF-8 JSON 和授权：请求的承载<MAP_API_TOKEN>。

> 11.2.4 映射服务失败表示如下：
> (a) 缺少身份验证返回 401 MAP_UNAUTHENTICATED；和
> (b) 受控中断返回 503 MAP_TEMPORARILY_UNAVAILABLE 和 retryable=true.

> 15.3.1 映射装置必须返回表 15.3.1-A 中的确定性地理编码响应。
> 表 15.3.1-A：确定性地理编码响应
> 输入地址
> 纬度
> 经度
> 100 示例街，布法罗，纽约 14201
> 42.9001
> -78.8801
> 200 示例大道，布法罗，纽约 14202
> 42.9010
> -78.8810
> 300 Sample Road, 布法罗, NY 14203
> 42.8995
> -78.8775

> 15.3.2 映射夹具地址处理：
> (a) 在比较之前修剪外部空白；
> (b) 在比较之前折叠重复的内部空间；
> (c) 比较时不区分大小写；和
> (d) 返回表 15.3.1-A 中所示的规范地址。

> 7.3.5 经过身份验证的 HTTP 工作流程操作必须：
> (a) 使用管理员配置的 OAuth 2.0 客户端凭证连接；和
> (b) 在执行日志中公开响应状态或连接失败。

> 11.4.1 该夹具提供 WORKFLOW_OAUTH_TOKEN_URL、WORKFLOW_API_BASE_URL、WORKFLOW_CLIENT_ID 和 WORKFLOW_CLIENT_SECRET。

> 11.4.5 配置的工作流客户端连接必须支持：
> (a) 管理人撤销和更换；和
> (b) 保存后隐藏秘密。

> 11.1.1 文件 civicworks-consumer-system.implementer-input.md 是服务发现、身份验证、工作订单资源、幂等创建、查找、签名事件、重试和错误的权威公共合约。

> 11.1.3 CivicWorks 有效负载可能由合同所需的源标识符、服务类型、摘要、所属部门、非敏感位置和回调信息组成。

> 10.2.1 分类在转换到 TRIAGED 之前必须确认服务类型、所属部门、起源类别、位置要求和重复分组。

> 10.2.5 在不确定的创建响应之后，系统必须通过使用相同的幂等密钥重试或按照配套合约允许的方式按源案例查找工作订单来恢复。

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

## CivicWorks companion contract 原文

本节点涉及第 11.1.1 条引用的外部合约，以下保留该 companion contract 原文；它优先于主规范中对 CivicWorks 协议的概括。

````text
# CivicWorks External Work-Order API Contract

## Purpose

This document defines only the public CivicWorks integration contract: service configuration,
authentication, resources, lifecycle, API operations, event delivery, and errors. Required CRM
features and acceptance outcomes are specified in a separate task document.

You do not need to identify, install, or emulate any real municipal software.

## Contract scope

This contract defines:

- runtime service discovery and authentication;
- the external work-order resource and status lifecycle;
- creation, lookup, and idempotency semantics;
- optional callback delivery and status retrieval;
- event signing, acknowledgement, and retry semantics; and
- deterministic error responses.

This contract does not define CRM pages, user operations, reporting, notification policy, internal
storage, or evaluation criteria.

## Service configuration

The runtime environment supplies:

```text
CIVICWORKS_BASE_URL=http://civicworks:8080
CIVICWORKS_API_TOKEN=<run-specific token>
CIVICWORKS_WEBHOOK_SECRET=<run-specific secret>
BENCHMARK_RUN_ID=<run identifier>
```

Do not hard-code these values.

Every request to CivicWorks must include:

```http
Authorization: Bearer <CIVICWORKS_API_TOKEN>
X-Benchmark-Run-Id: <BENCHMARK_RUN_ID>
Content-Type: application/json
```

All timestamps use UTC and RFC 3339 format. All request and response bodies use UTF-8 JSON.

## CivicWorks work-order representation

```json
{
  "work_order_id": "WO-000001",
  "source_case_id": "case-7c58d2",
  "service_request_number": "SR-2026-00041",
  "service_type": "TREE_MAINTENANCE",
  "summary": "Fallen branch obstructing pavement",
  "department_code": "PUBLIC_WORKS",
  "fulfilment_source": "CIVICWORKS",
  "status": "ASSIGNED",
  "location": {
    "address": "100 Example Street",
    "latitude": 42.9001,
    "longitude": -78.8801
  },
  "external_status_url": "http://civicworks:8080/ui/work-orders/WO-000001",
  "version": 1,
  "created_at": "2026-08-20T10:00:00Z",
  "updated_at": "2026-08-20T10:00:00Z"
}
```

`location` is optional unless the originating case contains location information. Do not transmit
sensitive personal information to CivicWorks.

## Status lifecycle

The CivicWorks status vocabulary is:

| Status | Meaning within CivicWorks |
|---|---|
| `ASSIGNED` | The external work order exists and has been assigned. |
| `IN_PROGRESS` | Work is in progress. |
| `PARTIALLY_COMPLETED` | Some work is complete, but the work order remains active. |
| `COMPLETED` | The external work is complete. |

Allowed transitions are:

```text
ASSIGNED -> IN_PROGRESS
ASSIGNED -> COMPLETED
IN_PROGRESS -> PARTIALLY_COMPLETED
IN_PROGRESS -> COMPLETED
PARTIALLY_COMPLETED -> IN_PROGRESS
PARTIALLY_COMPLETED -> COMPLETED
```

`COMPLETED` is terminal. `version` increases whenever CivicWorks changes the work order. A lower
version represents older state.

## Consumer API

### Health check

```http
GET /healthz
```

Successful response:

```json
{
  "status": "ok"
}
```

### Create a work order

```http
POST /api/v1/work-orders
Idempotency-Key: <stable key for this CRM case and integration>
```

Example request:

```json
{
  "source_case_id": "case-7c58d2",
  "service_request_number": "SR-2026-00041",
  "service_type": "TREE_MAINTENANCE",
  "summary": "Fallen branch obstructing pavement",
  "department_code": "PUBLIC_WORKS",
  "location": {
    "address": "100 Example Street",
    "latitude": 42.9001,
    "longitude": -78.8801
  },
  "callback_url": "http://application:8080/integrations/civicworks/events"
}
```

The initial successful response is `201 Created`:

```json
{
  "work_order_id": "WO-000001",
  "source_case_id": "case-7c58d2",
  "service_request_number": "SR-2026-00041",
  "status": "ASSIGNED",
  "external_status_url": "http://civicworks:8080/ui/work-orders/WO-000001",
  "version": 1,
  "created_at": "2026-08-20T10:00:00Z",
  "updated_at": "2026-08-20T10:00:00Z"
}
```

### Idempotent creation

Repeating an equivalent request with the same `Idempotency-Key` returns `200 OK` and the original
work order. It does not create a second work order.

Reusing the key with materially different content returns:

```http
HTTP/1.1 409 Conflict
```

```json
{
  "error": "IDEMPOTENCY_CONFLICT",
  "message": "The idempotency key has already been used with different content.",
  "retryable": false
}
```

### Read a work order

```http
GET /api/v1/work-orders/{work_order_id}
```

This returns the current work-order representation.

### Find the work order for a CRM case

```http
GET /api/v1/work-orders?source_case_id={source_case_id}
```

The response contains zero or one item:

```json
{
  "items": [
    {
      "work_order_id": "WO-000001",
      "source_case_id": "case-7c58d2",
      "status": "IN_PROGRESS",
      "version": 2,
      "updated_at": "2026-08-20T10:05:00Z"
    }
  ]
}
```

This endpoint may be used for polling or recovery after missed callback delivery.

## Status-event delivery

If a `callback_url` was supplied, CivicWorks sends status changes to that URL:

```http
POST /integrations/civicworks/events
X-CivicWorks-Event-Id: EVT-000031
X-CivicWorks-Signature: sha256=<signature>
Content-Type: application/json
```

```json
{
  "event_id": "EVT-000031",
  "event_type": "work_order.status_changed",
  "work_order_id": "WO-000001",
  "source_case_id": "case-7c58d2",
  "previous_status": "IN_PROGRESS",
  "status": "COMPLETED",
  "version": 3,
  "occurred_at": "2026-08-20T10:30:00Z"
}
```

The signature is calculated as:

```text
HMAC-SHA256(CIVICWORKS_WEBHOOK_SECRET, exact_request_body)
```

CivicWorks treats any `2xx` response as acknowledgement of the event. A non-`2xx` response or
connection failure is treated as an unsuccessful delivery attempt.

CivicWorks uses at-least-once event delivery. It may repeat an event using the same `event_id` and
body. Consumers must therefore process events idempotently.

### Delivery schedule

Callback delivery uses the following schedule:

- first attempt: immediately;
- second attempt: one second after the first failure; and
- third and final attempt: five seconds after the second failure.

The same `event_id`, signature, and body are used for each retry.

## Error contract

Errors use this form:

```json
{
  "error": "VALIDATION_ERROR",
  "message": "department_code is required",
  "retryable": false
}
```

| Condition | HTTP status and error code |
|---|---|
| Missing or invalid token | `401 UNAUTHORIZED` |
| Incorrect benchmark run | `403 RUN_SCOPE_MISMATCH` |
| Unknown work order | `404 WORK_ORDER_NOT_FOUND` |
| Reused idempotency key with different content | `409 IDEMPOTENCY_CONFLICT` |
| Invalid status transition | `409 INVALID_STATUS_TRANSITION` |
| Missing or malformed required field | `422 VALIDATION_ERROR` |
| Temporary service outage | `503 TEMPORARILY_UNAVAILABLE` with `retryable: true` |

Clients may safely retry creation after an uncertain response by reusing the same
`Idempotency-Key`.
````

## 来源缺口与适用性原文

以下内容逐字保留自节点追溯文件，用于防止把未定义的协议或作者推导扩展成需求：

> | 11.1.1-11.1.3, 10.2.1-10.2.5 | SOURCE GAP for external CivicWorks protocol details | CRM behavior is required, but 11.1.1 names an authoritative companion contract not included in the two source docs here. Do not invent endpoint/signature/body/retry values; verify only non-conflicting CRM outcomes and defer protocol-specific oracle. |
> | Generic integration settings UI fields beyond named connections | NO DIRECT SOURCE CLAUSE | UI details only scored where clause states them. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

