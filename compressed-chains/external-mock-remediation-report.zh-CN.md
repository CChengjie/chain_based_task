# compressed-chains 外部 Mock 对接修复报告

修复日期：2026-09-17  
修复基线：`cea929f` 后的工作树  
范围：`compressed-chains/` 02–11 累计链 ref-answer 与 `external-customer-mock/` 的消费者接口、callback、验证脚本和 Compose 连接。

## 结论

前次审计发现的“所有 ref-answer 均无真实外部 HTTP 调用”已经不再成立。本轮已建立以下真实闭环：

- SYS/FED：OIDC discovery 和 token endpoint；
- DATA/C311：CivicWorks 工单创建、运行时凭据、run-id、幂等与外部错误传播；
- CMP：对象存储 PUT 和附件边界；
- AUT：workflow OAuth/action 与 mail 副作用；
- C311/OPS/FIN：exact-body HMAC callback、事件去重、版本单调性；
- RPT/FIN：从外部工单生成 JSON 报告及 RFC4180 CSV；
- FIN：同一运行中的 identity → request → work order → callback → workflow → mail → report → Mock snapshot 闭环。

这不等于全部论文需求已经完成。WEB 完整业务旅程和跨浏览器/人工可访问性验收仍需单独完成，不能由本报告中的 API 集成结果替代。

## 分链修复状态

| 链 | 本轮修复 | 可执行证据 | 当前判定 |
|---|---|---|---|
| 01 FND | 未增加业务外部调用，保持 Greenfield 边界 | 不适用 | 符合“无业务调用”设计；累计入口问题未在本轮处理 |
| 02 SYS | 真实 OIDC discovery/token client；issuer 防混淆；不虚构 SAML | Go tests | 身份 Mock 已接入；PostgreSQL 连续性仍待真实容器验收 |
| 03 DATA | 真实 CivicWorks create、Bearer/run-id、稳定幂等键、409/503 传播 | `evaluation/run-playwright.mjs`：3/3 PASS | CivicWorks 边界已接入；完整 map/mail/object 数据场景未覆盖 |
| 04 CMP | 合规附件真实写入 object Mock，含数量/大小/MIME/Base64 和错误映射 | `evaluation/run-external-integration.mjs`：PASS | object 边界已接入 |
| 05 AUT | workflow token/action、mail capture | `evaluation/run-external-integration.mjs`：PASS | workflow/mail 边界已接入 |
| 06 FED | OIDC discovery/token；明确 `saml_enabled=false` | Go tests | Mock 支持的 identity 边界已接入；不对不存在的 SAML fixture 宣称通过 |
| 07 RPT | 外部工单驱动 JSON/CSV，不再只返回空表 | `evaluation/run-external-integration.mjs`：2/2 PASS | CivicWorks 报表数据闭环已接入；object/mail 导出分发仍待补 |
| 08 WEB | 真实 OIDC discovery；公共请求 UI 提交与状态查询；C311 integration proxy | Chromium Playwright 5/5 PASS；Go tests | 公共提交流程已接入；完整员工/管理端矩阵仍待补 |
| 09 C311 | 产品发起工单；HMAC callback 更新请求状态；map、calendar、attachment 代理；Mock snapshot 对账 | `evaluation/run-external-integration.mjs`：4/4 PASS；集成单测通过 | CivicWorks、map、calendar、附件边界已接入 |
| 10 OPS | HMAC、重复事件幂等、过期版本拒绝、Mock redelivery | `evaluation/run-external-integration.mjs`：4/4 PASS | callback/重放闭环已接入；完整故障矩阵仍待扩展 |
| 11 FIN | 累积 identity/AUT/C311/RPT/WEB 能力并执行跨边界闭环 | `evaluation/run-external-integration.mjs`：6/6 PASS | 核心外部闭环已物化；不能替代 FIN 全量需求与浏览器矩阵 |

## 关键行为与实际结果

### CivicWorks 工单与幂等

- 产品读取 `CIVICWORKS_BASE_URL`、`CIVICWORKS_API_TOKEN`、`CUSTOMER_MOCK_RUN_ID`/`BENCHMARK_RUN_ID`；
- 产品发送 `Authorization: Bearer ...`、`X-Benchmark-Run-Id`、`Idempotency-Key`；
- 首次创建实际返回 HTTP 201 与 `WO-000001`；
- 相同幂等键和相同内容重放返回 HTTP 200 且不创建第二张工单；
- Mock 故障注入时产品传播 HTTP 503 和 `TEMPORARILY_UNAVAILABLE`，不再伪造成功。

### Callback

- 使用原始请求体计算并校验 `sha256=<hex>` HMAC；
- 校验事件头和请求体 event id 一致；
- 相同 event id 重放返回成功但不重复改变状态；
- 较旧或相同 work-order version 的新 event 返回 HTTP 409；
- C311 实测 Mock delivery `acknowledged=true`，产品请求状态由 `NEW/ASSIGNED` 变为 `IN_PROGRESS`。

### 最终累计闭环

`FIN-CUMULATIVE/evaluation/run-external-integration.mjs` 的实际结果：

| ID | 预期 | 实际 |
|---|---|---|
| FIN-EXT-01 | 从 Mock 读取 OIDC discovery | PASS |
| FIN-EXT-02 | 工单创建、HMAC callback、产品状态变更 | PASS |
| FIN-EXT-03 | OAuth workflow action | PASS，target HTTP 200 |
| FIN-EXT-04 | 到期提醒只产生一条 mail capture | PASS，messages=1 |
| FIN-EXT-05 | 报告包含外部工单 | PASS，total=1 |
| FIN-EXT-06 | snapshot 同时观察工单、delivery、mail | PASS，orders=1、deliveries=1、messages=1 |

结果文件：`FIN-CUMULATIVE/evaluation/artifacts/fin-external-integration-results.json`。

## 部署修复

02–11 每个 ref-answer 的 `reference-slice/docker-compose.yml` 均已：

- 添加同网络 `customer-mock` 服务和健康检查；
- app 等待 PostgreSQL 与 customer-mock 健康；
- 将 CivicWorks、map、object、workflow、identity、mail 默认地址改为 `customer-mock:8080`；
- 使用 fixture token、run-id 和 webhook secret，而不是 `*.example.invalid`。

10 份 Compose 文件均通过 `docker compose config --quiet`。

## 已执行回归

- SYS、DATA、CMP、AUT、FED、RPT、WEB、C311、OPS、FIN：`go test ./...` 全部通过；
- DATA staged + external：3/3 PASS；
- CMP object external：PASS；
- AUT workflow/mail external：PASS；
- C311 staged：5/5 PASS，external：4/4 PASS；
- OPS staged：B 7/7、ref-answer 7/7 PASS，external：4/4 PASS；
- RPT staged：4/4 PASS，external：2/2 PASS；
- FIN staged：2/2 PASS，external：6/6 PASS。

## 尚未关闭的需求缺口

以下项目必须保留为 `NOT_YET_VERIFIED`，不能因为本轮通过而计为满足：

1. FIN 的 clean install、already-migrated baseline、浏览器家族矩阵和人工 WCAG 复核；
2. 所有需求条款的最终一次性 coverage ledger，避免把继承回归重复计分。

PostgreSQL legacy 的 clean seed、迁移重放、回写和重启保持已由
`external-customer-mock/evaluation/legacy-postgres.mjs` 验证，结果为 `3/3 PASS`。

WEB 的 Chromium Playwright 现已验证页面切换中文、登录、提交真实
`/api/v1/service-requests` 请求并显示 `SR-000001`，随后查询状态。C311 的 map、calendar、
attachment 代理及运行时凭据/错误传播也已加入单测并通过。

因此，本轮将状态从“完全未对接”修复为“核心外部边界已有真实、可重复验证的闭环”；尚不能把 11 条链整体标记为最终需求全部满足。
