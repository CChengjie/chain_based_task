# 压缩链条 Ref-answer 外部 Mock 对接审计

审计对象：`compressed-chains/` 中编号链条的 `ref-answer/customer-system`；对照 `external-customer-mock/CHAIN-INTEGRATION-MATRIX.zh-CN.md`、CivicWorks/RFP 需求及 Mock 的公开契约。

## 判定方法

只有在产品进程读取运行时外部 Mock URL/凭据、发出真实 HTTP 请求，并由可观察的 Mock 记录或回调结果证明时，才判定“已对接”。`go test` 无测试文件、返回固定 JSON 的本地 handler、以及 compose 中仅注入环境变量，均不构成外部集成证据。

## 结果总表

| 链条 | 代码可编译 | 外部 Mock 真实调用 | 结论 |
|---|---:|---:|---|
| 01 FND | 无累计代码，仅 README | 不适用（GF 明确无业务调用） | 规范入口；不可独立运行 |
| 02 SYS | 是 | 0 | 仅基础框架，外部边界不适用 |
| 03 DATA | 是 | 0 | 不通过：CivicWorks 是本地 stub |
| 04 CMP | 是 | 0 | 仅对象/权限骨架，未调用 object Mock |
| 05 AUT | 是 | 0 | 未调用 workflow OAuth/mail Mock |
| 06 FED | 是 | 0 | 未调用 identity Mock |
| 07 RPT | 是 | 0 | 未调用 object/mail；报告数据为空固定值 |
| 08 WEB | 是 | 0 | 未调用 identity/PostgreSQL Mock；仅本地 UI/API |
| 09 C311 | 是 | 0 | 不通过：City311 流程未接入 CivicWorks/map/mail 等 |
| 10 OPS | 是 | 0 | 不通过：回调/故障/恢复为本地状态骨架 |
| 11 FIN | 是 | 0 | 不通过：最终回归未触达任何外部边界 |

## 关键证据

- 对 02 SYS 至 11 FIN 的 `cmd/app` 扫描均未发现 `http.Client`、`http.NewRequest`、`http.Get` 或 `Do`；没有外部网络客户端。
- `09_C311-CUMULATIVE/ref-answer/customer-system/cmd/app/11_data.go` 的 `/api/v1/civicworks/assign` 直接返回 `201` 和 `WO-<request_id>`，不读取 `CIVICWORKS_BASE_URL`、token 或 webhook secret，不创建完整工单、不处理幂等/回调/状态映射。
- 各链条 `reference-slice/docker-compose.yml` 注入 `CIVICWORKS_*` 变量，但业务 Go 代码不消费，属于部署声明而非行为证据。
- 各 `reference-slice` 默认外部地址仍是 `https://*.example.invalid`；若不由运行时显式覆盖为 `customer-mock` 服务名，未来即使补客户端也会连接失败。当前不能把这些默认值视为已接入配置。
- `C311`、`FIN` 的 `evaluation/run-playwright.mjs` 只分别启动本地 B/ref-answer 并请求 `127.0.0.1`；未启动或调用 `external-customer-mock`，也未读取 Mock capture/snapshot/delivery。
- 各 ref-answer `go test ./...` 均通过，但输出为 `[no test files]`，仅证明可编译。

## 需求条款逐链核对

| 链条 | 需求中声明的外部边界 | 当前 ref-answer 的可观察行为 | 判定 |
|---|---|---|---|
| FND | 仅启动基础设施，不要求业务调用外部系统 | 01 入口只有说明文件；真实 FND 节点在 `benchmark/nodes/` | 不适用，但累计入口缺代码 |
| SYS | 身份、PostgreSQL 为后续客户边界 | 只提供本地 staged 用户/设置 handler，没有 identity 或数据库客户端 | 未验证 |
| DATA | sink/webhook、CivicWorks companion contract | `/api/v1/civicworks/assign` 是本地固定响应；没有 `CIVICWORKS_BASE_URL` 请求 | 不通过 |
| CMP | object storage、Compose 附件 | 本地保存/返回元数据，未请求 `/object/v1/objects/*` | 不通过 |
| AUT | workflow OAuth、mail | 本地返回 workflow accepted，未获取 OAuth token 或观察 mail fixture | 不通过 |
| FED | identity/discovery | 本地 discovery/联邦状态 handler，未访问 OIDC/SAML fixture | 不通过 |
| RPT | PostgreSQL、object、mail | 报告接口返回本地空/固定数据，未观察导出或邮件投递 | 不通过 |
| WEB | identity、PostgreSQL、公共/员工入口 | UI/API 使用 `browser-fixture` 固定 token，未连接外部身份或持久化服务 | 不通过 |
| C311 | CivicWorks、map、mail、identity、calendar、object | 本地 City311 API 可 smoke；没有任何外部请求、callback、delivery 或 snapshot 断言 | 不通过 |
| OPS | 外部故障注入、恢复、重启和完整矩阵 | `/api/v1/ops/*` 只维护本地状态；没有调用 Mock 控制面或消费者面 | 不通过 |
| FIN | 全部外部边界的 clean install/迁移/回归 | 本地 adapter smoke；没有跨容器 external-mock 证据 | 不通过 |

上述判定严格区分三类证据：产品请求、Mock 消费者结果、Mock 控制面记录。只有三者在同一运行中关联（例如 CivicWorks 工单与 `deliveries`/callback 事件）才能算真实集成；单独的固定 JSON、环境变量声明或本地端口响应不算。

## 已执行的可复核检查

对每个 `ref-answer/customer-system` 执行 `go test ./...`，结果均为编译成功且无测试文件；对 `C311-CUMULATIVE` 执行其 Playwright 脚本，结果为 `5/5 PASS`，但所有请求只到本地 `127.0.0.1`，没有外部 Mock 观测，因此记录为“本地 smoke PASS、外部集成未通过”。对 `external-customer-mock` 的独立契约脚本虽然全部通过，但它们只证明 Mock 自身行为，不能反向证明任何 ref-answer 已经调用 Mock。

## 修复前置条件

要把 DATA/C311/OPS/FIN 等链条判为通过，需在产品服务中实现运行时配置读取、真实 HTTP 客户端、认证与 `X-Benchmark-Run-Id` 传播、CivicWorks 工单幂等/状态回调、失败重试，并在 Playwright/请求脚本中同时断言产品状态和 Mock 的公开观测面。SYS/CMP/AUT/FED/WEB/RPT 需按矩阵分别接入对应 PostgreSQL、object、identity、workflow、mail 边界；同时为每个链条提供把 `*.example.invalid` 覆盖为 `customer-mock` 的 Compose 网络配置。未涉及的链条不能用环境变量存在替代实现。
