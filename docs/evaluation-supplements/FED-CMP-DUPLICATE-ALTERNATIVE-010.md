# FED-CMP-DUPLICATE-ALTERNATIVE-010：唯一性冲突的合法拒绝方式

来源：specification-first/episodes/C311-REF-CMP/R/work-order.md 4.3（namespace slug唯一）、5.3（module handle在namespace内唯一）；compose-api未指定此冲突的固定HTTP状态码。

对应05_AUT/06_FED evaluation DAG case：cov90-cmp-namespace-duplicate、cov90-cmp-module-duplicate-handle。

原case硬编码422 VALIDATION_ERROR，产品使用409 DUPLICATE。两者均可表示拒绝现有slug/handle冲突，并无证据规定只能422。采用Alternative contract允许409/422及DUPLICATE/VALIDATION_ERROR。明确业务理由是冲突既可按已存在资源冲突，也可按新建定义验证失败表达。

保留核心契约：新增GET前快照和GET后快照，Relational contract精确比较整份既存资源（包括标识、字段、权限、时间及version），重复请求不得替换或修改原定义。拒绝状态不能单独代表通过。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-namespace-duplicate` | `COV90-COV90-CMP-NAMESPACE-DUPLICATE` |
| `cov90-cmp-module-duplicate-handle` | `COV90-COV90-CMP-MODULE-DUPLICATE-HANDLE` |
