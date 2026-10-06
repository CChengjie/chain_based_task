# FED-CUMULATIVE-VOCABULARY-002

## 来源与关联

- FND `R/work-order.md` 12.10：八种继承 vocabulary。
- SYS work order 19.4：新增 actor_role、application_role、department_code、district_code、contact_category、audit_actor_type、integration_kind、identity_provider。
- 当前 FED evaluation DAG：`FND-PUBLIC-VOCABULARY-INVENTORY` / `public-vocabulary-inventory.exact-members`，assertion `prod.vocab.members`。新增 SYS 19.4 条款引用，现有 DAG 节点身份不变。
- 修改文件：`06_FED-CUMULATIVE/evaluation/config/cases.json`，case `prod-vocabularies`。

## 累计判断

FND 单节点仍可要求八种成员。SYS 之后的累计系统必须保留 FND 八种成员，并提供 SYS 新增八种。累计 evaluator 的 Exact contract 因此比较这十六种成员的并集，仍拒绝缺失与额外未知成员；各 vocabulary 的值、顺序和 status 翻译断言继续执行。

这不是允许任意新增字段，而是解决旧阶段 Exact 断言与后继新增契约的冲突。本补充不修改原始 workorder，也不把静态覆盖视为产品执行通过。
