# CUM-EVAL-001：累计交付声明的版本替代规则

唯一索引：`CUM-EVAL-001`。类型：原规范适用范围解释及测试迁移程序，不新增业务要求。适用于 customer-bound DATA、CMP、AUT 三个累计包。

## 来源与 DAG 对应

| 原文件与定位点 | 对应 DAG | 当前交付约束 |
| --- | --- | --- |
| `specification-first/episodes/C311-REF-DATA/R/work-order.md` 17.2、17.8 | `DATA-EXP-DELIVERY-DECLARATION` | DATA fenced YAML 声明的七个键、DATA 的 served roots。 |
| `compressed-chains/04_CMP-CUMULATIVE/R/work-order.md` 19.2、19.5、19.6、19.8、19.9 | `CMP-DELIVERY-NOTES-STRUCTURE`、`CMP-DELIVERY-NOTES-DECLARATIONS` | CMP 当前八个键，包括 `provisioned_modules`，served roots 包含 compose。 |
| `compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 16.2、16.6、16.8、16.9 | `AUT-DELIVERY-NOTES` | AUT 当前八个键，包括 `action_kinds`，served roots 包含 automation。 |

当前版本重新规定声明的**完整键集合**时，旧版本的精确键集合不能同时作为当前交付的验收要求。相同地，当前版本重新枚举 active inputs 和 served roots 时，应以当前交付枚举检查；不能把旧 seed-account 或 provisioning 列表强塞进新的完整声明集合。继续适用的健康、迁移、配置、附件等要求仍需保留，不能把整个旧交付说明要求一并删除。

## 执行处理

1. 保留旧来源定位点和迁移记录，明确其当前替代条款；全量来源分母不因此悄悄减少。
2. 父节点精确声明 case 复制到子节点前，重审 expected keys/active inputs/served roots/provisioning 范围。不得直接执行 DATA 的七键 matcher 来验收 CMP/AUT。
3. 检查实际 fenced YAML 中的一个声明块及键和值；仅全文搜索关键字，可能被 YAML 块外的追加文字满足，不算完整检查。
4. 新业务规范未确认的格式要求不予添加。例如源码范围的引号和连字符排版不得替代原文允许的 provisions/evidence 项。
5. 修改 matcher 后旧报告保留为历史。当前报告须重新绑定修改后的定义并提供相应运行证据，不补写旧报告指纹。

本轮继承库存工具不会复制父节点的执行结果。`DATA-EXP-DELIVERY-DECLARATION` 在 CMP/AUT 未移植可执行 adapter 时保持缺口；该缺口不代表应强制要求当前声明满足旧七键规则。节点覆盖账本仍需记录版本替代和当前有效断言，不能靠父节点结构边自动继承证明。
