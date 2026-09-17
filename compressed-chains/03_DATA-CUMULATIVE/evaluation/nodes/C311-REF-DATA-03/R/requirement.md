# C311-REF-DATA-03 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/03_DATA-CUMULATIVE/evaluation/nodes/C311-REF-DATA-03/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`10.2.2`、`10.2.3`、`10.2.4`、`10.2.5`、`11.1.1`、`11.1.2`、`11.1.3`、`12.2.1`、`12.2.3`、`14.1.1`、`14.2.3`、`14.2.4`。

> 10.2.2 分配给 CivicWorks 必须为请求创建最多一个外部工单，存储其标识符、URL、版本和状态，并仅在成功创建后将请求移至 ASSIGNED。

> 10.2.3 CivicWorks 状态映射到 CRM 状态，如下所示：
> (a) CivicWorks ASSIGNED 映射到 CRM ASSIGNED；
> (b) CivicWorks IN_PROGRESS 和 PARTIALLY_COMPLETED 映射到 CRM IN_PROGRESS；
> (c) CivicWorks COMPLETED 映射到 CRM RESOLVED；和
> (d) CRM 关闭仍然是一个单独的 CRM 生命周期操作。

> 10.2.4 CivicWorks 事件处理必须：
> (a) 是幂等的；
> (b) 版本单调；和
> (c) 当签名无效时，将请求保留在当前状态。

> 10.2.5 在不确定的创建响应之后，系统必须通过使用相同的幂等密钥重试或按照配套合约允许的方式按源案例查找工作订单来恢复。

> 11.1.1 文件 civicworks-consumer-system.implementer-input.md 是服务发现、身份验证、工作订单资源、幂等创建、查找、签名事件、重试和错误的权威公共合约。

> 11.1.2 CRM 必须从运行时配置中获取 CIVICWORKS_BASE_URL、CIVICWORKS_API_TOKEN、CIVICWORKS_WEBHOOK_SECRET 和 BENCHMARK_RUN_ID。

> 11.1.3 CivicWorks 有效负载可能由合同所需的源标识符、服务类型、摘要、所属部门、非敏感位置和回调信息组成。

> 12.2.1 员工应用程序必须提供请求队列、请求详细信息、成分搜索/详细信息、工作流定义/执行、报告目录/构建器以及品牌、内容、帮助、类别、自定义字段、身份和集成的管理视图。

> 12.2.3 请求详细信息 必须:
> (a) 从当前角色和记录范围中得出可用的行动；和
> (b) 成功操作后更新可见状态、分配、历史记录、审核和外部工单状态。

> 14.1.1 公营观察合约如下：
> (a)评估可以执行表14.1.1-A中的各项操作；和
> (b) 实施必须公开相应的可观察结果。
> 表 14.1.1-A：公共运营和可观察结果
> 手术
> 可观察的结果
> 发布品牌或内容
> 预览与发布前的实时内容不同；发布后实时公开更新；回滚恢复之前的版本。
> 刷新页面
> 会话、路由和保存的状态持续存在；未保存的编辑会收到定义的警告行为。
> 运行经过身份验证的 HTTP 工作流程
> 执行日志记录令牌获取、请求结果、操作结果或确定性失败。
> 导入/导出 ICS
> 基于 UID- 的更新和取消行为在提醒和导出的日历数据中可见。
> 联合登录
> 符合条件的索赔规定或链接一个帐户；失败的索赔验证会使帐户集保持不变；注销结束本地会话。
> 提交请求
> 恰好有一个持久化的SUBMITTED请求和公共请求号通过UI/API出现；确认邮件被捕获。
> 上传附件
> 授权用户可以下载允许的文件；附件验证先于请求创建，验证失败会使请求计数保持不变。
> 地理编码并移动图钉
> 出现夹具坐标；用户更正仍然存在；失败保留了表单值。
> 链接选民或工作人员
> 基数、权限、通知和审核记录反映每个允许组合的一个关系记录。
> 添加组成注释
> 仅附加注释显示演员和本地时间。
> 创建/暂停/完成提醒
> 状态、到期时间、通知和历史记录遵循生命周期。
> 重新分配请求
> 主要受托人发生变化，状态保持不变，授权方收到通知，并审核记录两个参与者。
> 保存并完成草稿
> 草稿在刷新/重新启动后仍然存在，并在有效提交后获得其请求编号。
> 查找状态
> 匹配的凭证揭示公共地位/历史；所有其他凭证对都返回通用未找到结果。
> 批量更新/关闭
> 所有符合条件的记录都会自动更改或不更改；确认和审核显示计数。
> 接收 CivicWorks 事件
> 签名、版本和幂等性规则恰好导致一个对应的 CRM 转换和一组副作用。
> 发送丰富的电子邮件
> 已清理的消息会在邮件装置中出现一次，或者重试后会出现终端故障。
> 导出联系人、报告或 API 数据
> 返回的记录属于授权范围，并以稳定的格式使用定义的列和字段。
> 更改标识符或重置密码
> 唯一性、令牌过期/使用、会话撤销、审计和安全通知都是可观察的。
> 添加自定义字段
> 该字段参与表单、搜索、报告、导出和持久性，同时保留历史值。

> 14.2.3 评估可以检查公共 API 响应、浏览器可见状态、邮件和映射装置记录、CivicWorks 记录和回调、通过支持的应用程序界面的 PostgreSQL 持久应用程序状态以及声明的日志。

> 14.2.4 每个控制或端点必须产生可观察的域状态和适用条款定义的所需副作用。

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

> | 11.1.1 (PDF p. 32) | SOURCE GAP | The named companion file is authoritative for service discovery, authentication, work-order resources, idempotent creation, lookup, signed events, retries, and errors; that file was not among the supplied source documents. | DATA03-GAP-01 |
> | 11.1.3 (PDF p. 32) | SOURCE GAP / PERMISSIVE | The clause says the payload may consist of contract-required identifiers, service type, summary, department, non-sensitive location, and callback information; it does not make this an exhaustive mandatory schema. The authoritative companion contract is absent. | DATA03-GAP-01 |
> | NO DIRECT SOURCE CLAUSE | NO DIRECT SOURCE CLAUSE | Generic sink routing, generic webhook framework, internal message-bus/event-bus semantics, broker choice, delivery topology, and retry policy beyond 10.2.5/companion contract are not specified. | DATA03-AD-01 |

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

