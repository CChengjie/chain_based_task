# FED-SYS-SIGNED-FEDERATION-020

补充源文件：`06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md`（继承 SYS）；同样应用于 05 AUT 的 SYS 累计实现。对应 SYS §11.1–11.32；DAG 可执行 case：`SYS-OIDC-CITY-FLOW`、`SYS-OIDC-UNVERIFIED`、`SYS-OIDC-ACCOUNT-LINK`、`SYS-OIDC-CONSTITUENT`、`SYS-SAML-CITY-FLOW`、`SYS-SAML-MISSING-CLAIM`、`SYS-SAML-TAMPERED-SIGNATURE` 及 `SYS-IDENTITY-OUTAGE`。

补充边界：OIDC 使用真实 Authorization Code + S256 PKCE，绑定浏览器 cookie、state、nonce、issuer/client 配置快照，10 分钟待完成流、单次兑换。验证 RS256/JWKS、issuer、audience、expiry、所有必需类型及已验证邮箱后，才能查询或创建账户。回调流重启后失效；pending 流有 1024 上限。没有真实 provider 故障时不返回伪造的503。

SAML 使用真实元数据证书和 XML 签名；响应 envelope 已签名时仍独立验证 Assertion 签名，拒绝仅带假 Signature 元素的 assertion。要求明确 audience、NameID、confirmation/recipient、InResponseTo、有效期限、全部必需属性，RelayState/cookie 单次绑定；provider 被禁用或配置改变后拒绝旧回调。为减少 XML wrapping 歧义，只支持一个签名明文 assertion。HTTPS 的跨站 POST flow cookie 使用 SameSite=None+Secure；HTTP 开发夹具的 Python CookieJar 无 SameSite 浏览器策略，因此本次 HTTP smoke 不证明真实浏览器 HTTP 跨站 POST 的兼容性。

同邮箱必须显式绑定，不自动合并。确认保留本地账户既有权限；后续 provider 登录仍保留该本地授权，避免远端 claim 覆盖手工本地权限。匹配或已绑定账户的 actor_type 与签名身份不一致时直接拒绝，不签发link token，防止 constituent 继承 staff 权限。新建 federated staff 映射签名 claims；constituent 始终只有 constituent 角色且没有 staff 部门/地区范围。06 原始 JSON `/auth/federation/login` 不再接受未经签名的自报身份；05 不新增 FED 路由。

累计 City realm 的真实密码为 DATA 版本，原 inherited helper 固定 SYS 版本会导致健康 provider 登录失败。evaluator 从自身生成的 realm 提取用户真实密码，仅保存在权限0600的私有 context，并在输出前注册脱敏；不把 provider 用户密码或管理员凭据传给产品。run.sh 仅多传这一私有字段，case 断言不变。

验证：完整 Go suite 通过；OIDC/SAML/原始 JSON拒绝/会话测试和 `-race` 通过。真实独立 Keycloak26.0 容器与真实 City realm 验证：OIDC两次签名登录稳定账户、独立session和退出；未验证邮箱拒绝；真实 SAML签名回调要求同email显式link并确认；replay拒绝；篡改NameID拒绝。Go直接断言账户数仍1。补充本地真实 RSA/XML protocol tests：错误签名/issuer/audience/expiry/nonce/state/browser/actor/role/缺claims以及 unsigned/bad-inner SAML signature均拒绝，不给假签名PASS。真实 Keycloak smoke未注入所有错误issuer/audience/expiry，它们的验证证据来自真实签名本地协议服务器。这里不宣称全量evaluation已经通过，最终分数必须以合并后run.sh重新执行为准。
