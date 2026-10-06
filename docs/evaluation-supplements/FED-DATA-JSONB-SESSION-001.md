# FED-DATA-JSONB-SESSION-001：JSONB 持久化及会话身份延续

## 补充对象与 DAG 关联

- Work order：`compressed-chains/06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md`（SYS 原要求副本），6.8、6.11–6.13、8.6–8.8、9.1、9.5、9.9–9.14；DATA 累计 work order 的持久 Domain Event Log 及原子持久化要求。
- DAG case 节点：`cov90-sys-seed-*`、`cov90-sys-publication-*`、`cov90-sys-bridge-public-session`、`cov90-sys-bridge-session-projection-cookie`、`cov90-sys-bridge-profile-editable-fields`；这些后续请求必须使用真实登录 cookie，禁止绕过权限或注入身份。
- 实现节点：05 AUT 与 06 FED 的 ref-answer；根任务负责同步链继承 B。

## 已确认根因

旧实现将 Domain Event fingerprint 的键保存为 `resource_type + NUL + resource_id`。Go 文件 JSON 可以保存转义 NUL，但 PostgreSQL 的 JSONB 不接受 `\u0000`，导致事务失败、恢复上次提交状态。于是登录响应为 200，cookie 对应的会话却已回滚；注册响应 202 后账户也可能回滚。这解释了大量后续身份、管理员与发布测试失败，并不是外部 fixture 缺少 cookie。

键改为 JSON 编码的二元组；同一资源保持唯一，允许 ID 自带分隔符。旧文件快照的 NUL 键会迁移，保持 fingerprint、事件 ID 和更新顺序，不额外产生重复变更事件。

## 追加边界（不是原文固定错误码）

- FED-DATA-JSONB-SESSION-001-A：注册、登录、cookie session 查询与 profile 必须在真实 PostgreSQL JSONB 存储下连续成功；数据库恢复后账户、会话与 fingerprint 仍在。判断：Relational + Invariant。
- FED-DATA-JSONB-SESSION-001-B：持久提交失败不得发出成功 session cookie；登录/登出返回 503、`TEMPORARILY_UNAVAILABLE`、可重试。判断：Exact + Invariant。503 是本参考实现选定的补充错误契约，不能据此将其他合法实现统一判错。
- FED-DATA-JSONB-SESSION-001-C：SYS 8.8 未固定 public visitor `actor_id` 的表示。本参考实现采用 JSON null（无账户身份），roles 为 public_visitor、作用域为空。null 是参考实现约定，不应扩展成原 work order 的唯一合法表示。
- FED-DATA-JSONB-SESSION-001-D：SYS 6.13 规定 profile 不可更改 login identifier，但未固定错误细则。本实现拒绝该字段、返回 422 / VALIDATION_ERROR / `/login_identifier` / READ_ONLY，并保持所有字段原值。READ_ONLY 是继承 evaluator 已选的补充契约，不是原 work order 原文。

## 验证与证据边界

新增 `data_events_postgres_test.go`：真实 PostgreSQL 16 明确验证旧 JSONB NUL 键被拒绝，再验证注册 → 登录 → 真实 cookie GET/session（身份与 CSRF）→ GET/profile → 数据库恢复；另外验证旧键迁移没有重复事件。

新增 `sys_session_commit_test.go`：真实文件存储失败时拒绝 cookie、公开会话无 actor 身份、只读 profile 字段拒绝且无部分更新。产品保持原有 HttpOnly/SameSite/Secure 规则，不通过关闭安全规则换取测试成功。

2026-10-04 修复过程中的局部验证不代表完整 evaluator 的最终通过率。完整成绩以根任务新的整轮 evidence 为准，原 418 FAIL / 1790 SKIPPED 证据保留。
