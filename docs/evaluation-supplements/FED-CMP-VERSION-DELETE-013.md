# FED-CMP-VERSION-DELETE-013：继承版本语法及删除成功状态

来源：specification-first/episodes/C311-REF-DATA/R/work-order.md 6.1–6.3、6.29；specification-first/episodes/C311-REF-CMP/R/work-order.md 7.2、7.8–7.9、8.6–8.10；CMP annex compose-api未固定DELETE成功状态或要求成功删除响应体。

对应05_AUT/06_FED DAG：cov90-cmp-record-version-unquoted、cov90-cmp-file-delete-parent、cov90-cmp-provisioned-delete、cov90-cmp-record-delete-history。

DATA6.1适用于concurrently mutable resource，未限定仅DATA创建的接口；6.22中“exactly the lists”只限制列表条款，不限制version条款。CMPrecord带version并继承该契约；CMP8.6再次要求quoted decimal、8.7要求missing428，未将malformed语法另改为422。所以cmpIfMatch统一将未引用数字、weak ETag、小数、负数和多值视为missing expected version，返回428 EXPECTED_VERSION_REQUIRED。正确quoted且当前版本允许；正确quoted但旧版本仍409 VERSION_CONFLICT并保留current_version。

DELETE采用Alternative200/204：两者均表示删除已经完成，源未限定必须返回JSON。保留file-parent后续404/列表不含deleted断言，为module-delete和record-history分别新增对应资源GET404，不以成功status单独证明删除。

验证：新增版本语法边界测试；真实PATCH/DELETE malformed请求后检查record值、version、revision、domain event与audit均无改变。删除evaluation保留原audit检查、父附件不可读取检查。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- DATA work order：`specification-first/episodes/C311-REF-DATA/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-DATA/annexes/integration-boundary.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-record-version-unquoted` | `COV90-COV90-CMP-RECORD-VERSION-UNQUOTED` |
| `cov90-cmp-file-delete-parent` | `COV90-COV90-CMP-FILE-DELETE-PARENT` |
| `cov90-cmp-provisioned-delete` | `COV90-COV90-CMP-PROVISIONED-DELETE` |
| `cov90-cmp-record-delete-history` | `COV90-COV90-CMP-RECORD-DELETE-HISTORY` |
