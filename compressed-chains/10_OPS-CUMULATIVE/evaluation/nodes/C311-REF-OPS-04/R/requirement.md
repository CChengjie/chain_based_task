# C311-REF-OPS-04 原始需求

本文件只整理本节点对应的原始需求，不包含实现方案、代码、评测脚本或作者推导。
规范条款以下列来源中的原文为准；条款编号、MUST/SHOULD/MAY 及表格值均保留。

- 主规范：`corteza_document/implementer-specification-2dev-fe-be-zh.docx`（中文原文）
- 原始 RFP：`corteza_document/2021 311 CRM Software RFP.pdf`（用于背景和兼容性核对；当前节点以主规范的收窄条款为准）
- 节点追溯：`compressed-chains/10_OPS-CUMULATIVE/evaluation/nodes/C311-REF-OPS-04/source-clauses.md`（仅用于定位条款和标注来源缺口）

## 主规范原文摘录

本节点追溯到的条款编号：`5.3.2`、`5.3.3`、`10.2.4`、`10.2.5`、`10.6.1`、`10.6.3`、`11.5.5`、`11.5.8`、`11.2.1`、`11.2.4`、`15.3.1`、`15.3.2`、`11.3.5`、`11.3.9`、`11.4.1`、`11.4.5`、`14.1.1`、`14.2.3`、`14.2.4`。

> 5.3.2 可恢复的外部故障应保留用户工作并公开重试或恢复路径。

> 5.3.3 外部集成应接收其公共合同明确要求的数据集。
> 6 技术要求
> 本章仅包含棕地基线、确定性运行时或公共互操作性边界所需的技术和兼容性约束。

> 10.2.4 CivicWorks 事件处理必须：
> (a) 是幂等的；
> (b) 版本单调；和
> (c) 当签名无效时，将请求保留在当前状态。

> 10.2.5 在不确定的创建响应之后，系统必须通过使用相同的幂等密钥重试或按照配套合约允许的方式按源案例查找工作订单来恢复。

> 10.6.1 应用程序邮件传送必须立即尝试，然后在可重试失败后一秒和五秒尝试，最多尝试三次。

> 10.6.3 在不确定的响应后重新运行用户操作必须重用传递幂等密钥并导致恰好一条捕获的消息。

> 11.5.5 POST /api/v1/inbound 可用于夹具端任务支持。本规范中的 CRM 邮件行为包括 11.5.1-11.5.4 和 11.5.6-11.5.8 中的出站投递和捕获表面。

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

> 11.3.5 SAML 登录 必须:
> (a) 使用来自已发布元数据的签名断言；和
> (b) 使用员工角色词汇表接收持久性 NameID、电子邮件、显示名称、部门代码、地区代码和角色。

> 11.3.9 身份夹具的 API-client 行为如下：
> (a) 固定装置使用客户端凭证和范围 service_requests.write 和 crm.export 为受众 city-311-crm 颁发访问令牌；和
> (b)运行时向授权夹具客户端提供CRM_API_CLIENT_ID和CRM_API_CLIENT_SECRET。

> 11.4.1 该夹具提供 WORKFLOW_OAUTH_TOKEN_URL、WORKFLOW_API_BASE_URL、WORKFLOW_CLIENT_ID 和 WORKFLOW_CLIENT_SECRET。

> 11.4.5 配置的工作流客户端连接必须支持：
> (a) 管理人撤销和更换；和
> (b) 保存后隐藏秘密。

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

## 来源状态

- 本文件中的引用块是来源文档原文摘录，不是重新表述。
- 具体适用性、继承关系和未解决缺口以同目录 `source-clauses.md` 为准；其中标记为 `AUTHOR-DERIVED`、`PREREQUISITE`、`INHERITED` 或 `SOURCE GAP` 的内容不应被当作新增客户需求。

