# CivicWorks Mock 契约核查

核查基准：`civicworks-consumer-system.implementer-input.md`。该文件是 CivicWorks 外部工单 API 契约，不是完整 CRM 规范。Mock 必须实现契约中可观察的 API、状态、错误、幂等、回调和确定性控制面；不得把控制面当成产品 API。

## P0 断言

| ID | 契约条款 | 核查内容 |
|---|---|---|
| CW-CONTRACT-01 | Health | `/healthz` 返回 `200 {status:ok}` |
| CW-CONTRACT-02 | Control auth/reset | 控制 token 与消费者 token 分离；reset 返回 `WO-000001`/`EVT-000031`，并清空事件、投递和故障状态 |
| CW-CONTRACT-03 | Work-order schema | 创建响应包含完整字段，初始状态为 `ASSIGNED` |
| CW-CONTRACT-04/05 | Idempotency | 相同 key+内容返回原对象；相同 key+不同内容返回 `409 IDEMPOTENCY_CONFLICT` |
| CW-CONTRACT-06/07 | Authentication | 缺 token 为 `401 UNAUTHORIZED`；错误 run 为 `403 RUN_SCOPE_MISMATCH` |
| CW-CONTRACT-08 | Lookup | 未知工单为 `404 WORK_ORDER_NOT_FOUND` |
| CW-CONTRACT-09/10 | Lifecycle | 合法状态迁移递增 version；非法迁移为 `409 INVALID_STATUS_TRANSITION` |
| CW-CONTRACT-11/12 | Outage | 控制 PUT 返回 200 并回显开关；故障只影响消费者接口，返回 `503 TEMPORARILY_UNAVAILABLE` 且 `retryable=true` |

## Callback 联合核查

脚本 `evaluation/callback-contract.mjs` 启动一个独立 HTTP 接收端：前两次返回 500，第三次返回 204。它验证状态推进响应中的 `event`/`delivery`、立即/1 秒/5 秒重试、同一事件 ID、完全相同的 UTF-8 body、HMAC-SHA256 签名、`/deliveries` 记录，以及 `redeliver` 的同事件重投。

```bash
node evaluation/callback-contract.mjs
```

结果写入 `evaluation/artifacts/civicworks-callback-results.json`，当前为 `4/4 PASS`。除 HTTP 非 `2xx` 重试外，还验证连接失败同样执行三次尝试。

## 已知边界

- Mock 是协议等价的确定性外部 fixture，不是 CivicWorks CRM 的真实副本。
- PostgreSQL seed 仅提供独立 legacy 输入数据；Mock 当前不读取该数据库，不能据此宣称完成迁移行为。
- map/mail/workflow/calendar/object 是额外 fixture 骨架，尚未有与 CivicWorks 同等级的正式契约审计。
- 工单列表现在按工单 ID 排序；详情端点拒绝非 GET；状态文件采用临时文件加原子 rename，避免进程中断产生半写文件；旧状态文件缺失的新字段会自动初始化。

脚本：

```bash
cd benchmark/external-customer-mock
node evaluation/contract.mjs
```

结果写入 `evaluation/artifacts/civicworks-contract-results.json`；callback 的签名、ACK、重复事件和 1 秒/5 秒重试由独立联合脚本验证，不能用服务自身的成功响应替代回调证据。

## 本次实际执行

| 验证集 | 预期 | 实际 | 结论 |
|---|---|---|---|
| `go test -race ./...` | 14 组深度/恢复回归及并发竞争检测通过 | PASS | PASS |
| `node evaluation/contract.mjs` | 28 项全部 PASS | 28/28 PASS | PASS |
| `node evaluation/callback-contract.mjs` | 4 项全部 PASS | 4/4 PASS | PASS |
| `node evaluation/legacy-stateful.mjs` | Treekeeper 回写/User Fee 持久化 | 5/5 PASS | PASS |
| `node evaluation/channel-contract.mjs` | SMS/CTI/IVR/聊天/chatbot/社交/通知 | 16/16 PASS | PASS |
| `node evaluation/integration-contract.mjs` | ArcGIS/Open311/SOAP/附件/导出/备份 | 13/13 PASS | PASS |

基础契约脚本的实际 HTTP 结果为：health/reset/create/read/idempotency/authentication/lifecycle/content-type/outage 均符合规范；创建后的首次工单为 `WO-000001`、首次事件为 `EVT-000031`。callback 脚本的接收端实际观察到 3 次请求：前两次 HTTP 500、第三次 HTTP 204；三次的事件 ID、原始 body 和 HMAC 签名一致；重投接口再次以同一事件 body 成功收到 204。

## 与 2021 Buffalo 311 RFP 的边界核查

第三轮新增 `recovery_contract_test.go` 的 6 组检查。修复前已实际观察到 outage 无效输入、reset 后回调污染、损坏快照部分加载三个回归失败；修复后新增持久化失败回滚/恢复重试、失败状态迁移及 reset、计数器与 callback 重启恢复检查。普通变更保存失败返回 retryable 503；已发送回调的记录保存失败单独报告 `persistence_error`。这些是 fixture 的隔离和恢复证据，不代表生产灾备保证。

第二轮审计新增 `cmd/mock/deep_contract_test.go`：覆盖控制面错误方法不改变状态、确定性必填校验/媒体类型、20 个并发幂等请求与重启重放、全部 16 个状态组合、302 回调不跳转而重试、chatbot 默认渠道/CTI 方法、Open311 缺字段/null/类型错误及 CSV 特殊字符往返。回调单次超时为作者选择的 5 秒，不是客户原始需求。`go vet ./...` 同时通过。

并行复测发现旧默认端口互相占用：callback receiver 与 legacy 均用 28183，channel 与 stateful 均用 28184。callback 默认改为 28282（接收端 28283，连接失败目标 28284），stateful 默认改为 28185，并支持 `LEGACY_STATEFUL_PORT`。这些设置属于 `EVALUATION_ONLY`；自定义端口仍需预留整个区间。调整后重新运行各脚本，避免把端口串扰记录成产品行为。

RFP 第 1 页现状明确列出 MUNIS ERP、Infor Public Sector（IPS，单向 lookup）、Treekeeper（批量导出并在完成后回写 CRM）和 User Fee（双向账单）。这些不是 CivicWorks 契约的替代名称。为使依赖这些边界的链条可以进行独立验收，本次增加了确定性 adapter：

| RFP 外部边界 | Mock 可观察接口 | 验证状态 |
|---|---|---|
| IPS code-compliance lookup | `GET /ips/v1/code-compliance?case_id=...` | PASS |
| Treekeeper open-case 批量读取 | `GET /treekeeper/v1/open-cases` | PASS |
| Treekeeper 完成回写 | `POST /treekeeper/v1/completions` | PASS |
| User Fee 查询/更新 | `GET/PUT /user-fee/v1/billing/{case_id}` | PASS |
| MUNIS 可用性边界 | `GET /munis/v1/health` | PASS |

运行 `node evaluation/legacy-contract.mjs`，当前结果为 6/6 PASS，写入 `evaluation/artifacts/legacy-contract-results.json`。这些接口只证明 benchmark 中的协议边界和方向性，不声称模拟真实 IPS、Treekeeper、User Fee 或 MUNIS 的完整产品。

RFP 4.1.15、4.1.32-40 以及 4.2.7-22、4.2.40-47、4.3.27-39 中适合由外部系统提供的边界，现已增加 Open311、SOAP、ArcGIS、SMS、CTI、IVR、聊天、社交、通知模板/投递、附件、导出和控制面备份，并分别有行为脚本。仍未实现的属于 CRM 产品本身或需要独立供应商协议的能力，例如 AD/LDAP/Kerberos、真实 O365/SMS/CTI/IVR、调查、知识库、生产级备份恢复和合规认证；不能把 fixture 的 200/201 响应当作这些能力已经满足。RFP 的 HTTPS、PCI、508/ADA、FedRAMP、100% uptime 等部署和合规要求也不能由本 Mock 单独证明。

## 通信渠道行为 fixture（RFP 4.1.20、4.1.35、4.1.39、4.1.48-50；4.2.8-13、4.2.16、4.2.18、4.2.20-25）

已补齐可观察的协议等价 API：SMS `/sms/v1/messages`、CTI `/cti/v1/calls`、IVR `/ivr/v1/sessions`、聊天 `/chat/v1/sessions`、社交 `/social/v1/requests`、通知模板 `/notifications/v1/templates` 和投递 `/notifications/v1/deliveries`。这些接口均要求消费者 token 和 run id；缺字段返回 `422 VALIDATION_ERROR`，配置相应故障（`sms`、`cti`、`ivr`、`chat`、`social`、`notifications`）返回 `503 TEMPORARILY_UNAVAILABLE` 且 `retryable=true`。通知使用确定性 `status-update` 模板并在响应中返回渲染后的 body，未知模板返回 `404 TEMPLATE_NOT_FOUND`。

运行 `node evaluation/channel-contract.mjs` 可重复执行 16 项行为检查，结果写入 `evaluation/artifacts/channel-contract-results.json`。该 fixture 只证明 benchmark 的输入/输出和错误边界，不代表真实短信网关、电话交换机、社交平台或通知供应商的生产能力。

## GIS、标准协议、附件与数据边界

`evaluation/integration-contract.mjs` 覆盖 13 项检查：ArcGIS FeatureServer 查询、Open311 form 创建和查询、SOAP 成功与 fault、工单附件 JSON 创建/列表、JSON/CSV 导出、备份控制面的成功/错误凭据/run-scope、消费者鉴权边界和 ArcGIS 故障注入。最近一次实际结果为 `13/13 PASS`，并写入 `evaluation/artifacts/integration-contract-results.json`；中文条款见 `evaluation/integration-contract.zh-CN.md`。附件和备份均为 fixture 元数据/快照，不提供病毒扫描、对象存储合规或生产灾备保证。
