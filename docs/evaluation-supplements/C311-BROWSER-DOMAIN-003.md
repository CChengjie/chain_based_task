# C311-BROWSER-DOMAIN-003：City311 canonical request 与浏览器入口

索引编号：`C311-BROWSER-DOMAIN-003`。节点：`09_C311-CUMULATIVE`。这是实现边界及补充测试记录，不修改客户规范，不把未覆盖的 annex 条款算作已通过。

关联 workorder：`compressed-chains/09_C311-CUMULATIVE/R/work-order.md`；规范依据 `specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md`，SHA256 `92a915ca521111f5d72997fbd61ac54b4757e9bdb13612c1bd9572a9c48c0175`。涉及 annex 1.35、1.43、1.56–1.58、2.6、2.8–2.11、3.2 及外部接口章节。DAG/evaluator 关联 `late-09_c311-cumulative-service-request`、`late-09_c311-cumulative-accepted-surfaces`、`late-09_c311-cumulative-callback`、`late-09_c311-cumulative-external-observation`。

## 实现与判断方式

服务请求保存为实际 Compose namespace `city311-domain` / module `service_requests` 的 records，使用既有持久层、审计和 DATA domain event transaction；不建立另一套仅给 probe 使用的请求数据。首次真实创建时才注册该 namespace，避免改变继承节点冷启动目录契约。旧 DATA requester-only、旧 CMP description-only 请求维持原接口分流；同时包含 requester 与 description 的新增 City API 必须通过实际 bearer/current scope 校验。Idempotency 以真实 integration client + channel + key 隔离。

| 补充边界 / case | 判断方式 | 期望 |
| --- | --- | --- |
| 成功创建后 direct Compose record 存在 | Relational | City request_id 对应同一个实际 record_id，status=SUBMITTED |
| 等价重复提交 | Exact + Relational | 第一次201，重复200，整个 response 一致，只一个实体 |
| 同 key 不同内容 | Exact + Invariant | 409 IDEMPOTENCY_CONFLICT，不改变现有实体 |
| public status number+email | Exact + Invariant | 正确配对200；错误邮箱/未知number均404且相同 `request_detail:null`，成功仅公开number/status/history |
| 草稿归属 | Exact | 自己GET200，其他actor404；草稿无正式number |
| 草稿失效/未完成校验 | Exact + Relational | submit422且原草稿完整保持；stale If-Match409 |
| 合法/非法生命周期 | Exact + Relational | SUBMITTED->TRIAGED成功并增version/history/audit；SUBMITTED->RESOLVED409 INVALID_STATUS_TRANSITION且不变 |
| constituent打开staff详情 | Exact | 403 |
| 重启 | Relational | 相同 Compose record ID、值、版本存在 |
| 实际磁盘持久化失败 | Exact + Relational | 503，number counter、idempotency receipt、mail queue、module、record、audit均回滚；会话访问/服务器时钟更新时间不属于业务变更 |
| 浏览器提交与查询 | Relational | `/submit` 写实际 portal API；`/status` 同时发送number与email；不在前端遍历全部request猜匹配 |

独立产品回归在 `ref-answer/customer-system/cmd/app/17_c311_domain_test.go`。其他 CivicWorks/signature/callback、geocode、实际 SMTP 外部观测由 `18_c311_integrations.go` 和其回归承担。端到端分数以完整 `evaluation/run.sh` 的最新 evidence 为准，不能由这些单元回归替代。

## 非客户规范给定的 route 选择

Portal draft/status route 在 annex 的 staff route 表之外，采用 `compressed-chains/project-contract/city311-http-api-contract.md` 的公开草案路由：`/api/v1/portal/service-requests`、`/api/v1/portal/service-request-drafts`、per-id draft `/submit`、`/api/v1/public/service-request-status`。此项是接口边界补充，不声称是原客户 annex 逐字规定。Draft mutation 使用相同 If-Match version机制。草稿保存不触发邮件；正式提交把 confirmation durable queue 加入同一 transaction，只有 commit 成功后才尝试 SMTP。

## 仍未独立认证的范围

本记录覆盖有 executable probe 的具体行为和增加的产品回归。它不能认证整个 annex 的原子条款：staff intake 目前要求已有 active constituent，未完成并行创建 constituent；staff高级批量/duplicate/reopen approval/scope override/完整relationship/reminder/attachment journey 未由本文件实现；staff detail 可用 actions已按实现的状态/scope/role生成，尚无完整assignment/relationship上下文策略认证；Compose City字段元模型部分是TEXT，JSON复杂字段为编码值，不是完整annex建模认证；全浏览器矩阵、多语言全部产品文本、最终规范种子目录不由此记录宣称完成。保留原 inventory 的 `not_independently_certified` 状态。

## 本轮回归证据

`evaluation/evidence/repair-regressions/c311-domain-003/go-all.log`：完整 Go tests 通过，38.151 秒（普通执行未设置 browser 环境，因此 browser 另跑）。`browser-and-domain.log`：设置实际 Playwright Chromium 后，`TestWEBRealBrowserJourneys` 与三个 City domain HTTP regressions 通过，3.642 秒。浏览器新增验证包括带完整地址/坐标的 POTHOLE 提交、草稿保存与页面刷新恢复、正式提交、错误 email lookup 拒绝、正确 number+email lookup、My requests 从 canonical API 读取。它不替代完整 evaluator 分数，也不增加 DAG 原子覆盖认证范围。

## capability 补充审计

实际 available_actions 按当前记录状态、scope 与应用角色生成；workflow_designer-only 可在其读scope查看但无请求操作权限，request mutations必须 service_agent/supervisor/department_manager/platform_administrator。DRAFT不公开staff mutation，使用owner portal草稿接口；SUBMITTED公开基础transition，TRIAGED仅公开external assignment而不承诺尚无workorder的ASSIGNED transition；RESOLVED/CLOSED的reopen transition限supervisor、department_manager、platformadmin。department_manager按部门范围审批reopen，服务端与capability使用同一role predicates。回归 `TestC311CapabilitiesMatchRoleAndLifecycleHTTP` 实际请求证明读/写权限与state actions，超出实现的审批route/reason-policy依然未独立认证。

**明确的继承源冲突**：`11_data.go`保留旧CMP description-only（无requester）anonymous POST `/api/v1/service-requests`，为了真实继承旧节点契约；新增City形状（同时requester+description）POST要求实际bearer/current grant。City annex3.5对该POST的统一bearer约束与保留旧CMP匿名形状存在冲突。通过旧case不代表City annex3.5全部闭包；此处只能按形状分别验证，保留该规范整合项未独立认证，未改evaluator把旧case当作City规范完备证据。

## 外部真实 journey 回归补充

`c311_external_journey_test.go` 的两项回归已通过（1.447 秒），证据 `evaluation/evidence/repair-regressions/c311-domain-003/external-journey.log`。Mapping proposal 经实际 HTTP provider 返回之后不创建或更改任何请求；只有用户显式提交确认之后，其实际 provider address/coordinates 才进入 canonical record，并在重启后保持，符合 annex1.24/1.25 proposed-point/explicit-confirmation 区分。本轮没有为 evaluator 新造自动持久化 geocode 接口。

Confirmation mail 回归使用真实 TCP SMTP、证书验证 STARTTLS、AUTH 和 DATA 传输，实际 message header delivery key 与 canonical request ID 绑定；异步队列最终 `ACCEPTED`，attempts=1，重复创建幂等回放不会再建 delivery，重启保存 acceptance。现有 staff mail 的 public behavior 是 POST `/api/v1/staff/mail` 返回202，然后 GET `/api/v1/staff/mail/{delivery_id}` 查询 durable delivery，不承诺 POST响应前SMTP已完成。外部 evaluator 若验证这一异步行为，应在有界时间里同时等候实际捕获 message 和 durable `ACCEPTED`，不能把202等同 SMTP acceptance，也不能通过fixture入站伪造CRM邮件。
