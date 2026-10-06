# FED-REAL-MAPPER-IDENTITY-038

补充文件为 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 3.5[roles]、3.5[actor_type]、3.6、3.11(a,b)。DAG 节点为 `LATE-LATE-FED-INVALID-MISSING-CLAIM`、`LATE-LATE-FED-INVALID-DISALLOWED-ACTOR`；case/断言为 `late-fed-invalid-missing-claim`、`late-fed-invalid-disallowed-actor` 及各自 `.outcome`。

本补充依赖 036 的真实浏览器 Code/PKCE 驱动与完整分页账户观测。仅在本次 evaluator 自建的 owned Keycloak 中修改 client mapper，所有变更在 finally 中恢复，并通过实际 provider 管理读取核对 mapper 配置已完全恢复。

- 缺少 claim：仅关闭 `roles` mapper 的 `id.token.claim`，其余 mapper 保持原样。
- 不允许的 actor：仅将 `actor_type` mapper 换为 Keycloak hardcoded claim mapper，颁发 `contractor`。

修改前后，各通过独立 Authorization Code + PKCE 浏览器流程真实登录 provider、兑换 provider 颁发的 ID token，再从真实 JWKS 验证 RS256 签名、issuer、audience、有效期与 nonce。缺 claim 变体必须真的没有 `roles`；不允许 actor 变体必须真的出现 `actor_type=contractor`。issuer、audience、subject、email、email_verified、name、其他 actor/scope/role claim 必须与基线一致，防止由第二个无效条件掩盖目标判断。独立 provider attestation 不调用产品 callback，不建立产品账户或 session；之后产品负例使用另一组全新的真实浏览器会话。

产品必须 callback 401、同一独立浏览器 profile 401、不颁发产品 session cookie，且真实 records-office integration-export 全部分页 account ID 集合前后完全相同。完整账户观测不依赖先前管理员 cookie，也不猜测账户总数。

独立真实 Keycloak + 06 ref-answer 验证已完成：两个变体及其原生 Probe.scenario 全部通过；同时重新验证 036 三项通过。结果保存于 `/tmp/fed-real-mapper-identity-038/real-result.json`。这是五项定向真实验证，不是本轮 full `run.sh` 最终分数。全部独立容器与卷在 finally 中清理。

运行依赖为已有 Python PyJWT 和 cryptography，供签名验证使用。仍未实现四项：invalid-signature、invalid-audience、expired、invalid-issuer。尤其添加错误 audience 但仍保留正常 client audience 不构成有效负例；records-office access-token 负例不能代替 ID-token callback 负例。后续只有在实际签名 token 中确认目标无效条件且排除额外无效条件后，才能加入绑定。
