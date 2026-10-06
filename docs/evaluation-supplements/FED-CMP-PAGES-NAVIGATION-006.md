# FED-CMP-PAGES-NAVIGATION-006

依据 CMP work-order 11.1–11.16、annexes/compose-api.md 1.8–1.9与5.1–5.5。DAG COV90-COV90-CMP-PAGE-FIXTURE、COV90-COV90-CMP-PAGE-DELETE、COV90-COV90-CMP-PAGE-STALE-WRITE，cases同名小写。

修补原page handler只有泛用collection读写、没有page_id/direct资源/version/navigation语义的实现：opaque page ID和完整page model；administrator CRUD；PATCH/DELETE If-Match与原子validation；mutable-field白名单、namespace内module/chart/parent引用和parent cycle检查。GET具体page允许具有module read authority的staff，隐藏无权页面；导航输出当前namespace、排序树、递归children、删除后移除。标签按language query、city311_language cookie、EN优先级选择，缺语言回退EN/title。

补充测试cover创建完整model、非admin read、ES导航title、stale PATCH409且数据不变、撤权后direct403/navigation消失、删除后导航不残留。已有边界检查还拒绝unknown key、immutable handle、非法visibility/module/parent/labels、FILE/CONTENT外非法blockkind、缺module的record block和缺chart的CHART block。

该补丁未声称chart report aggregation、namespace import/export和所有page适配视图已完成；这些是独立契约。

已核查的源文件与执行节点映射（2026-10-04）：

- CMP work order：`specification-first/episodes/C311-REF-CMP/R/work-order.md`；接口 annex：`specification-first/episodes/C311-REF-CMP/annexes/compose-api.md`。
- 下表 contract_id 已在 05_AUT 与 06_FED 的 `R/contract-dag.yaml`、`evaluation/config/contract-evaluators.json` 核对；case 已在两节点的 `evaluation/config/cases.json` 核对。Go 单元边界测试是补充证据，不能单独算成新的 DAG case 覆盖。

| case ID | 执行 DAG contract_id |
| --- | --- |
| `cov90-cmp-page-fixture` | `COV90-COV90-CMP-PAGE-FIXTURE` |
| `cov90-cmp-page-delete` | `COV90-COV90-CMP-PAGE-DELETE` |
| `cov90-cmp-page-stale-write` | `COV90-COV90-CMP-PAGE-STALE-WRITE` |
| `cov90-cmp-permission-page-scope` | `COV90-COV90-CMP-PERMISSION-PAGE-SCOPE` |
| `cov90-cmp-page-chart-block` | `COV90-COV90-CMP-PAGE-CHART-BLOCK` |
