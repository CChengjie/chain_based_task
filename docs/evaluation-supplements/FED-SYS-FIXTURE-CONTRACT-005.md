# FED-SYS-FIXTURE-CONTRACT-005：合法时间精度与真实 SYS fixture 绑定

- 来源：02_SYS-CUMULATIVE/R/work-order.md。
- 累计评测节点：06_FED-CUMULATIVE/evaluation，SYS service/identity bridge case 对应 DAG contract。
- 对应 case：SYS-ADMIN-ROLLBACK-NO-HISTORY、SYS-ADMIN-BRANDING-LIFECYCLE、SYS-ADMIN-CONTENT-OPERATIONS、SYS-ADMIN-IF-MATCH、SYS-PUBLIC-CONTENT-LANGUAGE、SYS-AUDIT-SHAPE-PAGINATION、SYS-HELP-LIFECYCLE、SYS-AUDIT-PUBLICATION-EVIDENCE、SYS-BRANDING-FONT-MATRIX、SYS-CONTACT-EXPORT、SYS-EMAIL-SIGNIN。

## 判断方式和边界

时间字段按 Invariant contract 验证明确 offset、真实日历日期、小时/分/秒及 offset 范围。RFC3339 小数秒允许任意非空数字精度，不能依赖 Python 3.9 fromisoformat 只接受某些精度的实现限制。原始响应保持不变；datetime 仅用于日历及 offset 检查，时间关系比较用 Fraction 精确保留小数秒，1ns 和 2ns 不会相等。UTC 导出仍要求 Z，未取消原有约束。没有增加 leap-second 产品要求，当前通用日历检查延续秒 0–59。

SYS-CONTACT-EXPORT 为 Relational contract：创建独立 owner client、以 runner 绑定的 seed fixture 真实登录，再修改 profile 和验证 CSV/opt-out。嵌套上下文不必复制 env，login closure 绑定的是 runner fixture env；不让产品读取测试管理凭据，不绕过登录、权限或 CSRF。

SYS-EMAIL-SIGNIN 为 Normalized contract：用户名与大写 email 登录应指向完全相同账户投影，仅排除每次会话独立 csrf_token；如返回 token 则仍要求非空字符串。actor_id、roles、departments、其余能力及显示字段全部保持原断言，跨账户必须失败。

## 验证证据

准备阶段执行四个 regression tests：任意秒精度/精确纳秒顺序、非法日期/offset/缺失offset、嵌套client凭据真实绑定、独立CSRF token可比较且错误actor_id不可通过。全部通过。完整产品 case 通过率由下一轮真实运行给出，不把此单元结果记为产品 PASS。
