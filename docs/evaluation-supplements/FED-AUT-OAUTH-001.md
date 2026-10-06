# FED-AUT-OAUTH-001：真实工作流 token 请求的 scope

对应需求文件：`05_AUT-CUMULATIVE/R/work-order.md` 第 **12.3** 条；正式来源同见 `specification-first/episodes/C311-REF-AUT/R/work-order.md`。该条要求 token 请求使用 `client_credentials`，scope 必须为 `workflow.execute`。这份记录解释已有要求的实施与验证，不新增业务约束。

对应 06 累计 DAG：obligation `05_AUT-CUMULATIVE#12.3`，映射 `AUT-OAUTH-HTTP-CALL`、`COV90-COV90-AUT-HTTP-ACCEPTED`、其 `202`/`204` 变体，以及 insufficient-scope、invalid-client、invalid-token、outage、transient HTTP action 契约。

## 实际失败和修复

诊断 `20261003163429-29170-183052737-candidate` 的 `cov90-aut-http-accepted` 中，真实 token 请求缺少 scope，独立 token endpoint 拒绝授权。candidate history 因而记录 `TOKEN_ACQUISITION_FAILED`，实际 POST、token-state 等后继断言失败。

产品现在在实际 OAuth form 中发送 `grant_type=client_credentials`、`scope=workflow.execute`，并使用部署提供的 client ID/secret。没有预造 token、改写 history，或放宽独立 endpoint 校验。

## 判断方式和期望

- **Exact contract**：真实 token 请求的 grant_type 与 scope 分别为 `client_credentials`、`workflow.execute`。
- **Invariant contract**：只有真正取得 access token 后才发送受保护 action；请求带该 token；失败原因脱敏。
- **Relational contract**：真实 schedule 触发、token 获取、action POST 和 candidate 自己的持久化 execution history 相对应。

`aut_runtime_test.go` 的独立 token endpoint 在 scope 缺失或错误时返回 `INVALID_SCOPE`，正确请求才能获得 token 并完成实际 HTTP action。修复后该测试与 token refresh/retry 回归均通过。全量 evaluation 结果以之后的独立运行证据为准。
