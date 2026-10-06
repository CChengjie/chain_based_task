# FED-LATE-ROLE-COOKIE-ISOLATION-001：公共身份测试须隔离会话

状态（2026-10-04）：已窄合并，05/06完整Go测试与配置验证通过；正在重跑受影响case。补丁前完整成绩保留为历史快照，不作为修改后版本分数。

唯一索引：`FED-LATE-ROLE-COOKIE-ISOLATION-001`。

## 对应来源与 DAG

该规则补充评测夹具身份隔离，不增加产品需求。对应 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 2.1、2.4（访问认证/有效范围），DAG `LATE-LATE-FED-SCOPE-DISCOVERY`、`LATE-LATE-FED-ATTACHMENT-CURRENT-PERMISSION`，以及 FED claims、invalid identity、session 的晚期场景。共享 FED/RPT probe 的 viewer/manager 角色操作也受同一隔离规则约束。

## 缺陷与判断

原 Probe.call 使用一个共享 CookieJar。role=anonymous 时虽然删除身份请求头，CookieJar 仍会自动发送管理员 cookie；viewer 无角色绑定时，也可能借用已经获取的管理员会话。这会使匿名/低权限测试请求拥有错误身份，产生错误通过或失败。

修复后：

- 普通匿名请求使用没有 CookieJar 的独立 opener，不能带自动认证 cookie。
- `login`、`fed_login` 或明确配置 `session_role` 的认证操作，从空 cookie jar 请求；只有成功响应实际签发 cookie 才保存对应角色会话。
- role=viewer/manager 等角色有自己的 cookie jar；无法绑定角色身份时保持 BLOCKED，不能借用 admin。
- 默认 `login` 为 admin；其他角色可以显式提供 `operations.login_<role>` 的 `session_role:<role>` 和相应 `fixtures.login_<role>`。固定角色 headers/bearer 仍可直接提供，但不会附带管理员 jar。
- 无效匿名 federated login 不会清空或替换后续用于检查账号集合的管理员会话；成功 federated login 后 profile 可使用新取得的真实 cookie。

## 验证

`test_late_role_cookie_isolation.py` 使用实际本地 HTTP 服务和真实 CookieJar/urllib transport，检查 HTTP 接收端实际 Cookie/Authorization，不仅检查请求头构造。七项覆盖：admin后匿名无cookie、无绑定viewer不能借用admin、匿名fed_login后profile有会话、失败fed_login保留admin、角色独立登录cookie、viewer bearer不混入admin cookie。测试通过不表示任何产品功能自动通过。

匿名及认证获取请求保留显式 Origin 等非凭证协议头，按大小写无关规则过滤 Cookie、Authorization、X-Session、Proxy-Authorization。新增实际 HTTP 传输回归同时检查 Origin 仍送达且认证头未送达。
