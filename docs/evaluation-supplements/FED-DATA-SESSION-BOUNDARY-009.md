# FED-DATA-SESSION-BOUNDARY-009：DATA实例初始化及会话fixture隔离

补充文件：specification-first/episodes/C311-REF-DATA/R/work-order.md 的4.15、6.7、6.22、9.17及相关annex。
对应05_AUT/06_FED DAG中的`cov90-data-list-4-shape`、`cov90-data-import-invalid-unknown-category`、`cov90-data-import-account-times`、`cov90-data-list-scope-nonadmin`、`cov90-data-csrf-cross-session`、`cov90-data-csrf-ended-session`。

产品：事件日志列表声明固定sort:event_id。未知contact category与已停用category分别使用INVALID_VALUE/INACTIVE_VALUE。账户第一次fingerprint提交保留其既有created_at/updated_at；真正后续修改才提升updated_at。

fixture：非管理员、跨session CSRF、结束session分别使用独立cookie jar，避免误使用/终止主管理员session。跨session负例故意使用原管理员CSRF配新session，仍应401。结束session获取、logout、后续负例使用自己token；主管理员会话继续有效。不放宽任何权限或CSRF断言。

累计文档supersession：CMP18.1/18.11已提供compose，AUT14.1已提供automation，所以DATA早期docs排除条件仅保留system/federation/discovery。jq使用每个path都不属于禁用根路径，修复旧not-all逻辑。

界限：不会将因fixture污染导致的401直接改为通过；修复后必须运行产品evaluation取得实际证据。

已核查的源文件与执行节点映射（2026-10-04）：

- DATA work order：`specification-first/episodes/C311-REF-DATA/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-DATA/annexes/integration-boundary.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-data-list-4-shape` | `COV90-COV90-DATA-LIST-4-SHAPE` |
| `cov90-data-import-invalid-unknown-category` | `COV90-COV90-DATA-IMPORT-INVALID-UNKNOWN-CATEGORY` |
| `cov90-data-import-account-times` | `COV90-COV90-DATA-IMPORT-ACCOUNT-TIMES` |
| `cov90-data-list-scope-nonadmin` | `COV90-COV90-DATA-LIST-SCOPE-NONADMIN` |
| `cov90-data-csrf-cross-session` | `COV90-COV90-DATA-CSRF-CROSS-SESSION` |
| `cov90-data-csrf-ended-session` | `COV90-COV90-DATA-CSRF-ENDED-SESSION` |
| `cov90-data-docs-current-surface` | `COV90-COV90-DATA-DOCS-CURRENT-SURFACE` |
