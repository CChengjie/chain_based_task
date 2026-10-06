# FED-SYS-ACCOUNT-AUDIT-007：真实账户实体关联及敏感字段变更证据

来源：06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md（继承 SYS）15.2(b)(e)、15.3、15.4、15.6，case SYS-AUDIT-EVENT-FAMILIES。

## 真实关联

创建、密码修改、登录标识修改的 entity_id 必须关联真实已生成的稳定账户 ID，不能使用内部的 email lookup key。内部 event.Actor 保留原有 email 以支持访问范围判定；actor 导出仍采用既有稳定 user.ID 映射。没有反填任何旧 audit record，不改变已有证据。

## 细则补充：安全字段变更

15.3 要求 changed field 的 before/after，而 15.4 排除 password/hash。对成功的密码修改，before/after 的 password 值均记录固定字符串 [REDACTED]；该字符串只表示敏感值被省略，不能推断密码长度/明文/哈希，更不保存输入 secret。此细则为冲突约束下的明确 redaction 表示，不将秘密写入记录后再靠 export 隐藏。登录标识记录真实旧值与新值。

Safe export 的唯一新增例外是 password 键的值恰好为字符串 [REDACTED]；其他 password 值、嵌套对象/数组、hash、secret、token 全部继续剔除。Relational contract 检查发生的实际操作对应 request correlation，Invariant contract 检查公开账户ID和秘密缺席。

## 验证

真实 handler tests 成功修改密码和登录标识，检查稳定 entity ID、真实用户名前后、明确 redaction 以及原密码/新密码/hash 从未存入 audit。额外 sanitizer boundary 包含普通密码、嵌套对象/数组、hash、嵌套secret与唯一marker。单项测试通过。完整Go测试与下一轮外部真实case结果分别记录，不以单元测试代替产品pass率。
