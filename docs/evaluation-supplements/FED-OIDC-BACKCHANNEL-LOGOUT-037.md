# FED-OIDC-BACKCHANNEL-LOGOUT-037

唯一索引：`FED-OIDC-BACKCHANNEL-LOGOUT-037`。补充源文件 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` §3.12(c)，关联实际 DAG `LATE-LATE-FED-SESSION-IDP-LOGOUT`、case `late-fed-session-idp-logout`、断言 `late-fed-session-idp-logout.outcome`。这是 OIDC Back-Channel Logout 的实现与边界补充，不将原 partial 自动升级为全部协议/所有部署语义完整覆盖；SAML IdP logout 尚不在本补充范围。

§3.12(c) 要求 successful identity-provider logout 立即使 federated local session 失效，不能用产品 local logout 替代。新增公开 `POST /api/v1/auth/oidc/backchannel-logout`，仅此精确 method/path 免产品 session CSRF：请求自身必须独立验证真实 provider 的 RS256 JWT 与 configured issuer 同源 discovery/JWKS，不能以浏览器已有 cookie、client assertion 或 fixture receipt 授权。其他 mutation 原 CSRF/Origin 保持。

已验证 ID token 建立会话时保存 issuer、immutable sub、可选 sid、真实 provider session issue 时刻到持久化 sessionLifetime；显式 account-link 成功亦保存同一已验证身份关联。local/SAML 会话没有 OIDC issuer，因此不能被 OIDC logout token 选择。sid 存在时精准匹配该 provider sid；sub 存在时亦必须匹配；sub-only token 撤销该 issuer/subject 的相关旧会话，不影响无关 sid/subject/provider 或任何 local session。撤销 sessions/sessionTimes/fedIssued/fedActivity 与 jti replay marker 共同保存；真实 JWT 不保存、不回显。

协议边界：form body 有界、只有一个 logout_token、无 query 注入，RS256/kid、iss、aud、必需 iat/jti、backchannel-logout event 空对象、禁止 nonce、sid/sub 至少一个且若存在必须非空 string。遵循标准允许省略 exp；提供 exp 时严格验证有效期。iat 使用真实时钟，拒绝未来或超过 5 分钟的 signed event；5 分钟为本补充明确的本地接收窗口，并非原 workorder 明文数值。防旧 event 影响新登录：会话真实 issue 时刻不得晚于 event iat（允许 JWT integer 秒精度的同秒区间）。jti 持久去重，replay 返回 authentication failure。超过接收窗口的 marker 可清理，旧 token 本身仍因 iat 拒绝。

验证：真实独立 HTTP provider 验证 Code/S256PKCE、签名 ID token、discovery/JWKS；产品真实 cookie 会话；另一 sid 同 actor会话及 local session 保持；有效 sid 精确撤销与 sub-only/no-exp 合法撤销；实际 state reload 后 replay 拒绝；错误签名/issuer/audience/expired/future/old/missing iat/jti/events、nonce、错误event、缺sid/sub、错误sid type均拒绝且 persisted snapshot不变。其他route无CSRF的DELETE仍401。全Go suite与协议tests通过。真实 supplied owned Keycloak 已完成两独立 Code 登录、逐个 provider session DELETE 的签名 backchannel 通知：第一次对应会话401/另一会话200，第二次双会话401，独立 local 始终200，provider sessions0。将实际client配置为 session.required=false 后，真实 user global logout 发 sub-only event，另两FED会话均401且local200。实际可复用 logout_driver 同样得到provider DELETE204、产品profile401、local200。运行退出0并执行owned清理；独立证据 `/tmp/fed-backchannel-037/real-result.json`，最终正式run.sh成绩仍需同版本重跑。

Provider通知限制：实际 supplied Keycloak 在 session.required=true 的 global user logout 测试中，对同一client的多个provider sessions仅发送一条sid通知，导致仅通知目标本地会话撤销。产品不会忽略sid扩大影响范围。可复用fixture采用逐个真实provider session DELETE，保证每个成功provider logout都有明确签名sid通知；sub-only模式另外实测上述全subject语义。此限制不隐瞒，也不宣称默认provider global通知覆盖所有登录。


后续证据持久化与有界送达观察：见 [FED-ACTUAL-OBSERVATIONS-040](./FED-ACTUAL-OBSERVATIONS-040.md)。037撤销同时清理035的对应私有clock marker；provider issue时刻仍用真实时钟。
