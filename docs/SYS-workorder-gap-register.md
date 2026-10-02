# SYS workorder 覆盖缺口登记

此表与 `specification-first/episodes/C311-REF-SYS/evaluation/coverage-plan.json` 同步。每个 locator 的 `status` 和 `rationale` 是逐项记录的依据。

## 已补充的边界 case

- 账号登录：未知标识枚举、session cookie 属性、identifier 长度/字符边界、居民与 staff 权限边界。
- 语言：query、cookie、account preference、EN 默认的优先级，以及失败后状态保持。
- SAML：真实签名成功、签名篡改、缺少角色/范围属性。
- 邮件：空主题/收件人/正文、真实 Mailpit 投递、reset 通知、重试恢复、幂等重放。
- 审计：发布和导出的 correlation、before/after、正文/附件脱敏、有限不可变性探测。
- 运维：输入缺失/格式错误、HTTPS Secure cookie、重启重建密码持久化、City runtime 网络、数据库恢复。

## 仍需专用控制或观测能力的项目

- 可推进测试时钟：session inactivity、绝对 session、reset token、account-link token、attachment token 的精确过期边界。
- 权限变更 fixture：角色、部门、district、active state 的撤销，以及撤销后新登录和已有 session。
- 网络出口观测：证明应用只连接 PostgreSQL、mail 和 identity。
- SMTP 故障注入：421/451/550/553 和精确重试时间线。
- 密码存储观测：在不泄漏实现细节的情况下证明 stored form 不能直接作为密码使用。
- 完整 audit scope 数据：跨部门/跨 district 记录、manager 与 administrator 的完整范围。
- SYS 词表和 district 名称的独立读取入口；当前已有目录/投影检查，但没有规范规定的完整黑盒读取面。
- SAML issuer、audience、expiry 及全部缺属性矩阵。

这些项目不能仅靠增加几个输入样例就变成完整覆盖；需要新的测试控制面或外部观测器。它们继续以 `blocked_by_fixture` 或 `partial` 保留在逐项账本中。
