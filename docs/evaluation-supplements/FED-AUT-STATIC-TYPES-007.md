# FED-AUT-STATIC-TYPES-007：写入前验证已知条件类型

唯一索引：`FED-AUT-STATIC-TYPES-007`。

补充 workorder：05_AUT-CUMULATIVE `R/work-order.md` 5.15、6.5、6.8、6.9、6.10、6.13、6.14；06 累计继承。对应 evaluation case `aut-expanded-condition-type-mismatch`，预期 HTTP 422、`VALIDATION_ERROR`，错误指向不合法比较的条件元素，且不能存储该 workflow。

20261004060417 全量实际观察：常量 number `1` 与 string `"text"` 使用 LT，候选错误返回 201。其他 AUT core case 已通过，此项是产品静态类型验证缺口，不能由夹具修复替代。

修复在 workflow create/PATCH 的完整结果写入前校验已知常量和常量函数表达式。复用运行时真正的 operator 类型规则：EQ/NEQ 同类型，排序两个 number 或 instant，CONTAINS 两个 string，IN 每个右值与左值同类型。静态错误返回 422、`VALIDATION_ERROR`、`INVALID_VALUE`，指向 `/conditions/N/right` 或对应表达式；create 不增加记录，PATCH 不改原版本或定义。

边界覆盖：number/string 排序、boolean 排序、string 排序、不同类型 EQ、number CONTAINS、IN 混合常量、常量 lower(number)；合法 number 排序、bool EQ、string CONTAINS、同类型 IN、instant 排序仍接受。null 的运行时 NULL_VALUE 行为和 IS_SET/IS_NOT_SET 保持原契约。

event/record 动态值不使用缺失的示例数据推断类型；新 parser 标记是否依赖动态上下文，避免错误拒绝合法配置。动态表达式及字段 schema 的全面静态推断仍需要后续更完整类型检查，本轮不宣称已解决全部 6.5 动态组合。

验证：临时产品副本中全部 AUT race 回归通过，含新 HTTP create/PATCH 原子性与类型边界。未修改 evaluation 判断，原始全量证据保持。补丁当前准备于 `/tmp/fed-aut-static-condition-007`，待全量结束后合入 05/06 再重跑实际 case。
