# FED-REAL-CODE-IDENTITY-036

补充目标为 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 3.4(a,b,c)、3.5 八项 claim、3.8、3.10，以及失败回调不能建立会话和改变账户集合的验证细则。

对应 DAG：`LATE-LATE-FED-CLAIMS-PROJECTION`、`LATE-LATE-FED-INVALID-INVALID-STATE`、`LATE-LATE-FED-INVALID-INVALID-NONCE`。对应 case/断言为 `late-fed-claims-projection`、`late-fed-invalid-invalid-state`、`late-fed-invalid-invalid-nonce` 及各自 `.outcome`。

测试使用本轮 evaluator 自建、隔离的真实 Keycloak，读取实际 provider 用户作为预期，浏览器完成 Authorization Code + PKCE 登录。每次登录创建独立 CookieJar；最多十二跳，只允许本轮产品和 provider 的 origin，重定向和登录表单都检查目的地。真实 callback 返回的 cookie 才能交给该角色，不能沿用管理员静态 session 代替联邦会话。

成功检查八项 claim 的精确类型和值；再次真实登录保持 actor ID。state 负例只修改真实 callback 的 state；nonce 负例只修改发往 provider 的 nonce，保留产品原有 pending nonce，返回断言仍由 provider 真正签名。失败必须 callback 401、该浏览器 profile 401、没有有效产品会话 cookie，并通过真实 records-office bearer 读取 `/api/v1/export/accounts` 的完整分页账户 ID 集合，比较前后相同。不能凭第一页、猜测总数或已有管理员权限推断账户未改变。Bearer token 仅用于账户观测，不能作为 ID token 登录。

以下六项仍未绑定到此真实 Code 驱动，不能声称已完成：`missing-claim`、`invalid-signature`、`invalid-audience`、`expired`、`disallowed-actor`、`invalid-issuer`。前四类中缺 claim/错误 audience/过期及 disallowed actor 需要 owned provider 的 user/client mapper 事务并恢复、逐项确认只改变目标条件；signature/issuer 需要可审计的真实 ID-token 返回变体及受控 issuer/JWKS，不可拿 records-office access-token 负例替代。

真实运行结果记录在独立验证产物中。这里只定义新绑定和判据，不依据夹具准备成功增加 PASS；最终通过率仍来自节点 `run.sh` 的实际运行。

独立部署验证：真实 Keycloak + 当前 06 ref-answer 的全链路检查通过；三项原生 Probe.scenario 均通过。账户读取另以 page_size=1 确认实际跨页；测试显式注入不可用管理员 X-Session 哨兵，成功联邦登录后必须使用本次真正颁发的 Cookie 才可读取 profile。两个失败变体同时验证该独立浏览器不能读取 profile、没有会话 cookie，账户全分页集合前后完全相同。所有自建容器和卷按 finally 清理。结果文件为 `/tmp/fed-real-code-identity-036/real-result.json`；这属于三项定向真实验证，不是全量评分。

Keycloak admin UserProfile 可能隐藏 unmanaged user attributes；subject/email/name/verified 取实际 provider 管理读取并核对导入账号，actor_type/部门/地区/角色的预期取本轮已导入 realm 原始值。实际产品投影必须精确匹配这些预期；没有以准备阶段成功冒充业务验证。
