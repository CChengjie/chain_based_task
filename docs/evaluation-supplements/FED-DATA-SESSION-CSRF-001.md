# FED-DATA-SESSION-CSRF-001：累计会话安全与真实 CSRF 夹具

唯一索引：`FED-DATA-SESSION-CSRF-001`。

补充工作单：`specification-first/episodes/C311-REF-DATA/R/work-order.md` 的 9.1、9.2、9.12、9.15–9.21，以及 2.17；本地注册/登录/重置/链接接口来自 `specification-first/episodes/C311-REF-SYS/R/work-order.md` 的 6.6、9.1、10.10、10.17、11.28、11.29。此文记录实现和测试细则，不更改原工作单。

对应累计 DAG：06 的 `R/contract-dag.yaml` 中继承上述 DATA 条款的 contract nodes；case 到合同定位以 `evaluation/config/contract-evaluators.json` 和 case `source.provisions` 为准。原 negative cases `cov90-data-csrf-post/put/patch/delete/cross-session/ended-session/before-handler`、`cov90-data-local-origin-foreign/missing` 均保持原请求。

实现规则：

- 统一安全层位于全部 API 业务 handler 之前。携带 Cookie 或 X-Session 的 POST/PUT/PATCH/DELETE 必须携带本会话的 X-CSRF-Token，否则返回 401 UNAUTHENTICATED。
- token 必须来自真实 `GET /api/v1/session` 投影，以 SESSION_SECRET 和会话 token 的 HMAC 绑定。跨会话、失效/结束会话不能继续使用；比较采用恒定时间比较。
- Bearer-only 请求交其业务 handler 验证 token，不要求 session CSRF。带真实 Cookie 再添加无效 Bearer 不能绕过 CSRF。
- 不携带会话的本地登录、注册、密码重置、链接确认/拒绝 POST 要求 APP_BASE_URL 的 origin；缺失/外域为 403 FORBIDDEN。OIDC/SAML 回调不要求通用 CSRF/本地 Origin，仍须由回调 handler 自身验证 state/关联；本补丁不宣称新增回调关联实现。
- metrics 和 request completion 日志仍观测安全层拒绝的请求。

Evaluator 正常夹具：`request.csrf_fixture: session` 在原请求前用同一会话向产品请求 `GET /api/v1/session`，取得真实 token 再发出原 unsafe 请求。cookie 首次登录等使用 `session_if_present`，无会话时保持无 token 请求。`request.origin_fixture: app` 仅为普通本地身份 POST 准备当前应用 origin。已有明确 X-CSRF-Token/Origin 不覆盖。原本预期 401 的普通未认证测试不自动取得 token。

逐项映射见 `FED-DATA-SESSION-CSRF-001.mapping.json`：共 592 项显式字段补充记录，含 case ID、step/request 索引、路径与增加的字段；14 项安全负例步骤排除。部分同一请求分别增加两个字段，因此该数是补充记录数。安全负例保留原始请求和断言，不在运行时按测试名字放行。

历史 SYS Python bridge 使用 `sys_csrf_fixture.py` 包装本项目测试客户端。仅同源普通 unsafe cookie 请求通过真实 session 投影准备 token；明确 Authorization、X-CSRF-Token、Origin 保留原值。每次额外 GET 作为 `fixture_control` 记录，不新增合同断言，不增加 workorder 覆盖分或通过率。

新增边界验证：四个 unsafe 方法在所有 API 根之前拒绝；跨会话/过期/结束会话拒绝；有效 token 可以执行；无会话/Bearer-only/回调免 CSRF；Cookie + Bearer 不绕过；本地 Origin 正反例；真实 integration-client revoke 在缺少 CSRF 时不改变 active 状态、不写审计，取得真实产品 CSRF 后才允许修改。

验证：临时产品 `go test ./...` 通过；`evaluation/tools/test_csrf_fixture_controls.py` 两项协议与负例完整性检查通过；runner 语法检查通过。这些结果是自检，不是全量 evaluation 产品分数；最终分数须使用新的受影响重跑和全量报告。


## 05 节点累计继承回移

同一安全规则已回移 `compressed-chains/05_AUT-CUMULATIVE/ref-answer/customer-system`：新增 DATA security middleware 与测试，main 接入统一前置安全层，metrics 保留拒绝观测。使用 05 自有的 SESSION_SECRET HMAC 与 session 投影，不添加 FED 功能、不修改 B。05 正式源码 `go test ./...` 通过（5.162 秒）；05 evaluator 普通请求的 CSRF 夹具适配仍需与节点自身评测同步验证，不能据此宣称其全量分数已通过。
