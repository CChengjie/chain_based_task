# C311-REF-C311-08 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/09_C311-CUMULATIVE/evaluation/nodes/C311-REF-C311-08/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`10.2.2`、`10.2.5`、`10.2.3`、`10.2.4`、`11.1.1`、`11.1.3`。

> 10.2.2 分配给 CivicWorks 必须为请求创建最多一个外部工单，存储其标识符、URL、版本和状态，并仅在成功创建后将请求移至 ASSIGNED。

> 10.2.5 在不确定的创建响应之后，系统必须通过使用相同的幂等密钥重试或按照配套合约允许的方式按源案例查找工作订单来恢复。

> 10.2.3 CivicWorks 状态映射到 CRM 状态，如下所示：
> (a) CivicWorks ASSIGNED 映射到 CRM ASSIGNED；
> (b) CivicWorks IN_PROGRESS 和 PARTIALLY_COMPLETED 映射到 CRM IN_PROGRESS；
> (c) CivicWorks COMPLETED 映射到 CRM RESOLVED；和
> (d) CRM 关闭仍然是一个单独的 CRM 生命周期操作。

> 10.2.4 CivicWorks 事件处理必须：
> (a) 是幂等的；
> (b) 版本单调；和
> (c) 当签名无效时，将请求保留在当前状态。

> 11.1.1 文件 civicworks-consumer-system.implementer-input.md 是服务发现、身份验证、工作订单资源、幂等创建、查找、签名事件、重试和错误的权威公共合约。

> 11.1.3 CivicWorks 有效负载可能由合同所需的源标识符、服务类型、摘要、所属部门、非敏感位置和回调信息组成。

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

> | 11.1.1-11.1.3 | SOURCE GAP | Authoritative companion contract for service discovery/auth/work order/create/idempotency/lookup/signed events/retries/errors is not among audited docs. Runtime variable names are specified; protocol details are not. |
> | Credential rotation UI beyond runtime vars | NO DIRECT SOURCE CLAUSE | Spec defines runtime inputs, but no CivicWorks credential rotation UI behavior. |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

