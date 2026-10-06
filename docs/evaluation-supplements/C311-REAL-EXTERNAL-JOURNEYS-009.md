# C311-REAL-EXTERNAL-JOURNEYS-009

唯一补充编号：009。补充 `compressed-chains/09_C311-CUMULATIVE/R/work-order.md` 4.5，以及其供应契约 `specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md` 4.15–4.25、4.29–4.55、4.75–4.87、4.89–4.106。对应 DAG 节点 `LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION`，四个断言 `late-09_c311-cumulative-external-observation.mapping`、`.civicworks`、`.mail`、`.outcomes`。本文件登记真实夹具和补充接口，不证明运行已经 PASS。

## 实际业务链与判断

| 断言 | 实际操作与观察 | 判断方式与期望 |
| --- | --- | --- |
| mapping | 产品 `/api/v1/geocode` 调用真正供应 mapping consumer；用户随后显式 POST 创建服务请求，location 三个字段取自刚收到的映射结果；按创建返回的 request_id 读取持久记录 | Relational + Exact：供应侧新增且仅新增一个匹配的成功调用；地址 200 Example Avenue, Buffalo, NY 14202，纬度 42.901、经度 -78.881；持久 location 与实际 proposal 一致。geocode 本身不自动创建或写入服务请求 |
| civicworks | 真实请求 TRIAGED 后，通过产品 assignment 路由实际创建外部 work order；比较独立供应存储与产品记录 | Relational：恰好一个新增匹配 work order，source_case_id 为实际 CRM request_id，双方状态 ASSIGNED；保持版本 CAS 和隐私边界 |
| mail | 真实认证 CSRF POST 邮件返回202，独立 Mailpit 经真正 SMTP 接收并解析 MIME；private observer 只读取实际 Mailpit API/MIME；按返回 delivery_id 查询产品 | Relational + Exact：独立唯一 recipient/subject/text/sender 匹配一个新增实际捕获；八秒内产品 durable delivery_state=ACCEPTED；接受入队与 SMTP 接收分别观察。观察器不会发送邮件、写候选存储或返回构造的成功 receipt |
| outcomes | 普通 consumer 调用供应 HTTP API，或实际 TCP STARTTLS+AUTH+SMTP DATA；故障由 private 控制先设置并始终恢复 | Exact：008 目录的全部15项 JSON错误、4项真实 SMTP错误、5项正例均执行；namespaced集合精确一致，共24项。控制端响应不作为 consumer outcome |

Mapping 外部调用使用前后多重集合差分，历史合法调用不造成假重复；仍拒绝一次操作的多个新增匹配 effect。Mailpit observer 输出 accepted_at 来自真实捕获 Created 元数据，delivery_key 来自真实 MIME 的 `X-City311-Delivery-Key`；缺少实际捕获、标识或后端不可读时拒绝，禁止拿旧 `/mail/v1/messages` JSON 队列替代 SMTP。

## 供应接口补充与非伪造边界

原 CivicWorks 只有 private evaluator advance 可以推进状态，但 annex4.55 将 INVALID_STATUS_TRANSITION 规定为 consumer错误。为使其通过普通消费者可触达，补充 `POST /civicworks/api/v1/work-orders/{id}/status`（同义 `/api/v1/work-orders/{id}/status`），body 为 `{"status":"..."}`；要求同样的 consumer token、run-id 和 JSON，复用原实际持久 lifecycle、version、callback；禁止赋予消费者 fixture administration。ASSIGNED→ASSIGNED 返回409 INVALID_STATUS_TRANSITION；任何合法边仍执行4.41，COMPLETED仍终态。此接口为明确补充，原 work-order create/read 和 private advance 保留。

新增独立 `/c311/workflow/oauth/token` 和 `/c311/workflow/api/v1/actions` 供应规范工作流协议，保留历史旧 fixture 路由。token 使用实际 client_credentials 表单、随机私有 client id/secret、随机 opaque capability、scope和真正60秒自然有效期；actions 要求 workflow.execute、Idempotency-Key，实际202返回 execution_id 与 accepted_at。缺scope使用实际已颁发且仍有效的无scope capability。INVALID_TOKEN 使用先实际取得、自然等待61秒的 capability；不改服务器时钟/expiry、不拿随机坏串冒充过期token。等待结束再取得 missing-scope和成功 capability，避免它们跟随过期。INVALID_CLIENT使用普通 token端点的错误secret；TEMPORARILY_UNAVAILABLE在owned private fault setup后通过普通端点观察。

SMTP 错误由真实 STARTTLS/认证/DATA协议生成421、451、550、553；250正例也实际发送。每条消息有独立 `X-City311-Delivery-Key`，250重放去重由实际server实现。此组验证协议回复本身；产品正常 SMTP durable链单独验证，不能据此声称重试/终态的全部业务规则均已覆盖。

## 所有 outcome 与来源

精确权威目录为 `evaluation/runtime/c311_named_outcomes.json`，与 `evaluation/review/C311-named-outcome-source-catalog-008.json` 的负例一致，补充五项正例。mapping三错：ADDRESS_NOT_FOUND404、MAP_UNAUTHENTICATED401、MAP_TEMPORARILY_UNAVAILABLE503。CivicWorks八错：UNAUTHORIZED401、RUN_SCOPE_MISMATCH403、WORK_ORDER_NOT_FOUND404、IDEMPOTENCY_CONFLICT409、SOURCE_CASE_CONFLICT409、INVALID_STATUS_TRANSITION409、VALIDATION_ERROR422、TEMPORARILY_UNAVAILABLE503。workflow四错：INSUFFICIENT_SCOPE403、INVALID_CLIENT401、INVALID_TOKEN401、TEMPORARILY_UNAVAILABLE503。四项SMTP回复：421、451、550、553。五项正例：mapping:SUCCESS200/provider BENCHMARK_MAP；civicworks:CREATED201/ASSIGNED；civicworks:REPLAY200/同原order；workflow:ACCEPTED202/非空execution_id和accepted_at；smtp:ACCEPTED250。

## 私有材料、时限与证据

prepare helper 在owned运行工作目录生成短期自签 CA/SAN证书（127.0.0.1和c311-customer-mock）、SMTP凭据、workflow client凭据与随机consumer/control密钥。仅 evaluator持有控制权限；app只得到其实际mapping/CivicWorks消费者配置。private context/descriptor/certificate/key为0600，证书目录0700；HTTP/SMTP外部测试端口仅动态绑定loopback。public provenance只包含来源指纹、响应hash和实际scope attestation摘要，不输出原始credential/token/邮件body。

准备硬时限125秒、内部预算120秒；自然过期等待61秒包含在其中，单请求10秒。正常产品邮件接收八秒有界，评测SMTP单连接五秒。异常保留明确BLOCKED或FAIL，不把缺fixture算PASS。原完整运行与其冻结配置/源码/证据均保留；新诊断不可拼接进原全量结果。最终通过率须以新实际运行报告为准。

最终观察增强：mapping确认请求和dynamic mail查询必须返回与实际创建response同一ID；SMTP captured message的实际delivery_key必须与durable mail记录非空delivery_key一致（annex4.98），不采用descriptor自填key替代。Callback重放的审计两次读取必须HTTP200、非空items且全部entity_id为已创建request ID，不允许相同400或空响应产生假PASS。
