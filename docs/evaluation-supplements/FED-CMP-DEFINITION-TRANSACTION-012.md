# FED-CMP-DEFINITION-TRANSACTION-012：namespace定义导入导出

来源：specification-first/episodes/C311-REF-CMP/R/work-order.md 18.3–18.10；specification-first/episodes/C311-REF-CMP/annexes/compose-api.md Section7。

对应05_AUT/06_FED DAG cases：cov90-cmp-definition-export、definition-import-fixture、definition-replay、definition-invalid-atomic、definition-actual-roundtrip。

将原export空modules、全局pages/charts混合响应和import固定成功stub替换为真实实现。导出恰好format、modules、pages、charts，只含指定namespace定义，无record values或server ID/time/version。

引用全部改用handle：RECORD field、page所属module、父page、block所属module、CHART block及report module。导入先为文档中的module、page、chart分配新的opaque IDs（目标namespace沿用请求指定标识），使用独立临时定义集合检查提交前的文档结构与关联；检查包括未知成员、重复handle、不支持type、基本field类型、SELECT options、permissionrules、失联module/chart/page及navigationcycle。任何失败均返回422与元素pointer，真实集合保持原样。

导入空namespace成功后一次提交完整定义；同namespace重复等价文档返回unchanged且不创建新ID、不改变version或审计；非空namespace收到非等价定义返回422且原定义不变。等价性忽略重新分配的serverIDs/time，保留字段顺序和定义语义；resource列表按handle排序。

补充边界：CHART block的config在定义文档中使用chart_handle，产品表示使用chart_id（annex7.9要求references use handles）。导入返回错误的pointer对应完整文档中的元素，不直接曝服务端路径。opaque IDs的生成错误拒绝导入而不部分写入。

验证：Go测试真实modules+RECORD refs+page+chart roundtrip、新opaque IDs、等价replay零变化、坏type的整批rollback、non-equivalent conflict。full evaluation仍须独立运行。

边界说明：这份文档描述的结构/关联检查不是对所有 field constraint 组合的完整证明；导入定义中 min/max/default 等约束定义自身的所有合法性组合尚未专项验证。stage 检查失败或持久提交失败（503）均恢复旧集合，已有真实不可写存储测试覆盖后一种情况。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-definition-export` | `COV90-COV90-CMP-DEFINITION-EXPORT` |
| `cov90-cmp-definition-import-fixture` | `COV90-COV90-CMP-DEFINITION-IMPORT-FIXTURE` |
| `cov90-cmp-definition-replay` | `COV90-COV90-CMP-DEFINITION-REPLAY` |
| `cov90-cmp-definition-invalid-atomic` | `COV90-COV90-CMP-DEFINITION-INVALID-ATOMIC` |
| `cov90-cmp-definition-actual-roundtrip` | `COV90-COV90-CMP-DEFINITION-ACTUAL-ROUNDTRIP` |
