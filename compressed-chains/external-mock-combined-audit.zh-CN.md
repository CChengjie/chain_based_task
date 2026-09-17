# compressed-chains Ref-answer 外部 Mock 对接总审计

> 历史审计说明：本文记录修复前状态。2026-09-17 已完成第一轮真实外部对接修复；最新结果、可执行证据和剩余缺口见 [`external-mock-remediation-report.zh-CN.md`](external-mock-remediation-report.zh-CN.md)。请勿再把本文中的“0 个外部调用”当作当前工作树结论。

审计对象：`compressed-chains/` 目录下 11 个累计链的 `ref-answer/customer-system`。

对照依据：

- `external-customer-mock/CHAIN-INTEGRATION-MATRIX.zh-CN.md`
- `external-customer-mock/evaluation/*-contract.mjs`
- `compressed-chains/*-CUMULATIVE/evaluation/` 中的 source clauses、check flow、expected results
- `corteza_document/C311-REF-当前节点方案中文说明.md` 及原始 City311/RFP 条款

## 审计判定标准

只有同时满足以下条件才判定“已对接”：

1. 产品进程从运行时读取 Mock base URL、token、run ID 等配置；
2. 产品实际向 Mock 的公开 consumer endpoint 发出 HTTP 请求；
3. Mock 的响应或 callback 改变产品可观察状态；
4. Playwright/API 流程同时记录产品响应与 Mock 的公开观测面（snapshot、deliveries、事件或状态查询）；
5. 重试、幂等、故障和重启场景可重复。

`go test`、固定 JSON handler、Compose 中仅注入环境变量、单独运行 Mock 自身的 contract test，都不能证明 ref-answer 已经对接。

## 总体结论

| 编号 | 链 | ref-answer 编译 | 外部 Mock 实际出站调用 | 结论 |
|---:|---|---|---:|---|
| 01 | FND | 无累计代码，仅说明入口 | 不适用；Greenfield 明确无业务调用 | 入口可定位，但不能独立运行 |
| 02 | SYS | 通过 | 0 | 基础框架 staged；身份/邮件/对象等外部对接未验证 |
| 03 | DATA | 通过 | 0 | CivicWorks/export 为本地 stub；自身脚本 1/3 PASS |
| 04 | CMP | 通过 | 0 | Compose/API 本地 smoke 通过；未调用 object/map/mail |
| 05 | AUT | 通过 | 0 | 工作流本地状态通过；未调用 workflow OAuth/mail |
| 06 | FED | 通过 | 0 | health/discovery smoke；未调用 identity provider |
| 07 | RPT | 通过 | 0 | 报表 4/4 staged PASS，但结果为空，未调用 object/mail |
| 08 | WEB | 通过 | 0 | runtime/UI smoke；真实身份、数据库和 City311 provider 未验证 |
| 09 | C311 | 通过 | 0 | CivicWorks assign 是固定本地返回；未接 map/mail/callback |
| 10 | OPS | 通过 | 0 | 7/7 staged PASS；故障/恢复 callback 是内部路由 |
| 11 | FIN | 通过 | 0 | smoke 可运行，但 `CODE_NOT_MATERIALIZED`，无外部闭环 |

## 逐链核查

### 01 FND-CUMULATIVE

`01_FND-CUMULATIVE/` 当前只有说明文件，真实 FND-01..05 位于 `benchmark/nodes/`。FND-GF 不要求业务调用外部 Mock，这一点符合设计；但该入口没有独立 B/ref-answer、Docker runtime 或执行脚本，不能作为可独立验收的累计系统。

### 02 SYS-CUMULATIVE

SYS ref-answer 的本地用户、角色、session、设置和审计 handler 可编译，但没有 OIDC/SAML/OAuth token exchange、PostgreSQL client、mail/object consumer 请求。`CIVICWORKS_*` 等环境变量的存在不改变此结论。SYS 当前只能作为内部基础能力 smoke，不能证明 external-mock 对接。

### 03 DATA-CUMULATIVE

`cmd/app/11_data.go` 的 CivicWorks assign 直接生成 `WO-<request_id>`，没有真实 `POST /api/v1/work-orders`、Bearer/run-id、Idempotency-Key、完整工单字段或 callback。运行 `evaluation/run-playwright.mjs` 的实际结果为：`DATA-B-01 PASS`，`DATA-R-01 FAIL (预期401，实际404)`，`DATA-R-02 FAIL (预期201，实际404)`。这还暴露了脚本与运行路由不一致，需先修复构建/入口。

### 04 CMP-CUMULATIVE

CMP 的 4/4 staged checks 通过，但只覆盖本地 service-request/custom-field handler。附件没有请求 `/object/v1/objects/*`，地址没有请求 map，通知没有请求 mail；因此无法证明 RFP 中附件、地理编码和失败恢复语义。

### 05 AUT-CUMULATIVE

AUT 的 6/6 staged checks 只操作进程内 workflow map。没有读取 `WORKFLOW_API_BASE_URL` 获取 token，也没有调用 workflow action 或 mail delivery。执行历史是否在重启后保留、永久 4xx 是否停止重试，均无外部 fixture 证据。

### 06 FED-CUMULATIVE

FED 的 Playwright 只检查 healthz。其 source clauses 本身未定义 City311 联邦业务，因此 generic federation 不应虚构得分；若将身份联邦纳入要求，当前固定 discovery/config 仍未访问 OIDC/SAML provider。

### 07 RPT-CUMULATIVE

RPT staged report checks 为 4/4 PASS，但实际报告数据为 `items=[]`，CSV 只有表头。没有从外部工单或对象 Mock 读取数据，也没有邮件投递观察，因此不能证明跨系统报表一致性、导出权限或邮件副作用。

### 08 WEB-CUMULATIVE

WEB runtime 可达，但真实 City311 公共/员工/管理 UI、OIDC/SAML provider 和外部数据库尚未物化。页面使用固定 `browser-fixture` token；`UI_NOT_AVAILABLE` 不能解释为外部集成通过。

### 09 C311-CUMULATIVE

C311 本地 UI/API smoke 可运行，但 `/api/v1/civicworks/assign` 只返回固定 `201` 和工单 ID，不访问 CivicWorks Mock，不产生真实状态、幂等或 callback。其 Playwright 只请求本地 `127.0.0.1`，且固定 `sleep(500ms)` 存在启动竞态；未读取 Mock deliveries/snapshot。该链的 CivicWorks、map、mail、identity、calendar、object 对接全部未证实。

### 10 OPS-CUMULATIVE

OPS ref-answer 的 7/7 staged checks 只验证内部 recovery callback。它没有触发外部 Mock 的 outage、callback retry、redelivery 或 delivery inspection；因此不能证明失败恢复、重试上限或凭据隔离。

### 11 FIN-CUMULATIVE

FIN 的 smoke 可返回本地 request/automation/report 结果，但包自身标记 `CODE_NOT_MATERIALIZED`。它没有执行 clean install 后的多容器外部闭环，也没有将 CivicWorks、legacy、mail、map、identity 等 Mock 状态与产品状态关联。

## 共同缺口

- 所有 ref-answer `cmd/app` 均未发现真实 HTTP client（`http.Client`/`NewRequest`/`Do`）；
- Compose 默认外部地址仍为 `*.example.invalid`，未绑定 `customer-mock` 服务网络；
- 产品没有传播 `CIVICWORKS_API_TOKEN`、`X-Benchmark-Run-Id`、Idempotency-Key 和 webhook secret；
- 没有将 Mock callback 的 exact body、HMAC、event version 和 delivery attempts 接入产品状态；
- 本地固定响应不能替代外部服务返回值；
- `external-customer-mock` 自身 15+3+6+14+10 的 PASS 只证明 Mock 契约，不证明任何 ref-answer 已调用它；
- PostgreSQL legacy seed 与各 ref-answer 的 staged 状态没有真实迁移/回写连接。

## 修复优先级

**P0**：修复 DATA 的运行入口和验证脚本不一致；为所有需要外部边界的 ref-answer 增加可覆盖的 Mock URL 和 Compose 网络配置。

**P1**：实现真实出站 client：DATA/C311→CivicWorks，CMP→map/object/mail，AUT→workflow/mail，SYS/FED→identity，RPT/FIN→导出/邮件/legacy。所有请求都必须使用运行时凭据和 run ID。

**P1**：为 C311/OPS/FIN 增加双进程 Playwright/API 验证，断言产品状态加 Mock `deliveries`、事件、故障和 snapshot；C311 runner 改为 healthz 轮询，不使用固定 sleep。

**P2**：把“内部 staged smoke”与“external-mock integration”分开计分；没有真实出站请求和 Mock 观测时，统一标记 `NOT_INTEGRATED`，不得报告 PASS。
