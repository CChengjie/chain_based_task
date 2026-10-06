# FED-CMP-RECORD-LIST-005

依据 CMP work-order 10.1–10.19、annexes/integration-boundary.md 7.1–7.11，补足record list原来无视filter/sort/page_size的行为。对应 case cov90-cmp-list-types-sort，DAG COV90-COV90-CMP-LIST-TYPES-SORT。

沿用产品已有DATA typed parser与session/scope-bound snapshot。仅active module fields可过滤，非FILE可排序；数值、Boolean、DATE/DATETIME typed比较，多重filter全部成立；FILE只允许present，空附件数组算无值；默认record ID升序且显式sort以record ID打破平局；页面快照绑定当前角色、部门/区域、module version/permissions。对外仍返回原record shape，内部别名不出接口。

新增边界测试验证filter值类型、复合filter、DATE full-date、排序、page_size与opaque next token两页无重复、FILE不允许eq/sort且空数组不算present、NaN拒绝、非法日期拒绝、当前角色变动或快照中记录不再可见后旧token400。

对continuation重新检查全部snapshot record IDs仍在当前权限可见集合；任一记录失去权限即拒绝旧token，防止访问收窄后泄露旧snapshot。多值非FILE字段的eq语义在原workorder没有明确逐成员规定；当前共享parser保留现有按值比较，不新增未授权语义。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 列表 annex：`specification-first/episodes/C311-REF-CMP/annexes/integration-boundary.md` 7.1–7.11。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-list-types-sort` | `COV90-COV90-CMP-LIST-TYPES-SORT` |
