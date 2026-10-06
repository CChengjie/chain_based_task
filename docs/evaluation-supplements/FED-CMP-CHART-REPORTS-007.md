# FED-CMP-CHART-REPORTS-007

依据CMP work-order 12.1–12.13和annexes/compose-api.md 5.6–5.11，对应DAG COV90-COV90-CMP-CHART-COUNT/SUM/AVG/MIN/MAX、COV90-COV90-CMP-CHART-INVALID-FIELD、COV90-COV90-CMP-CHART-SCOPED-CREATOR，case同名小写。

新增opaque chart ID、完整model、namespace内CRUD、If-Match版本与atomic validation。dimension必须为active field或created_at；metric必须为active numeric field或count；aggregation白名单COUNT/SUM/AVG/MIN/MAX。report请求重新校验定义，字段失活后422。按当前record read权限逐条过滤，scope不共享计算结果，先过滤后分组，输出dimension/value/record_count与稳定文本排序。具有无条件read的staff可读空报告；条件规则caller须至少有一个可读record。

测试覆盖5种aggregation、creator agent只统计自己的record、administrator范围独立、metric失活后报告422、创建未知dimension422。共享page localisation helper按query/cookie/EN语言规则投影chart name。

补充细则：缺失numeric metric在SUM中贡献0，在AVG/MIN/MAX中不参与数值计算；全缺失组的AVG/MIN/MAX为null，COUNT与record_count按有权限的记录数计算。该null规则原workorder未逐字列明，记录于此用于后续一致性审查；现有case不依赖全缺失组具体结果。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-chart-count` | `COV90-COV90-CMP-CHART-COUNT` |
| `cov90-cmp-chart-sum` | `COV90-COV90-CMP-CHART-SUM` |
| `cov90-cmp-chart-avg` | `COV90-COV90-CMP-CHART-AVG` |
| `cov90-cmp-chart-min` | `COV90-COV90-CMP-CHART-MIN` |
| `cov90-cmp-chart-max` | `COV90-COV90-CMP-CHART-MAX` |
| `cov90-cmp-chart-invalid-field` | `COV90-COV90-CMP-CHART-INVALID-FIELD` |
| `cov90-cmp-chart-scoped-creator` | `COV90-COV90-CMP-CHART-SCOPED-CREATOR` |
