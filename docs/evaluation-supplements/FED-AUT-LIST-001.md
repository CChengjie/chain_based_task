# FED-AUT-LIST-001：真实 execution 的过滤、分页与可见性

补充文件：`05_AUT-CUMULATIVE/R/work-order.md` 6.9–6.10、14.14、14.18–14.23 及其引用的 `reference-slice/compose-api.md` 第 7 节。应用在 `06_FED-CUMULATIVE/ref-answer/customer-system` 的继承 AUT 功能。

对应 06 evaluation DAG：`COV90-COV90-AUT-LIVE-CREATE-RECORD`、`COV90-COV90-AUT-LIVE-SKIPPED`，以及 `cov90-aut-*-restart`、AUT listing/filter/paging case 的既有契约节点。完整 case 到 DAG 的定位仍以 `evaluation/config/contract-evaluators.json` 为准。

## 修复原因

第一轮新版诊断中，CREATE_RECORD 实际已成功，但 execution list 忽略 `workflow_id`，返回前一工作流的 SKIPPED history。评测因此捕获了错误 execution_id，后继断言失败。不能通过挑最后一项、排除旧记录或伪造 history 来修补。

## 判断与补充细则

- 正式 `filter=workflow_id:eq:<id>` 必须按实际归属过滤；既有 case 使用 `?workflow_id=<id>`，产品把它作为同一过滤路径的等价便利写法。两者都不允许扩大 caller 可见范围。
- list 返回真实 total_count、applied_filters、applied_sort、next_page_token；分页 snapshot 绑定 session/query/当前可见范围。错误 continuation 不返回其他用户结果。
- creator/admin 与关联 record 的当前 scope 同时检查；直接读取与列表保持一致，scope 变化后旧 snapshot 不能继续暴露记录。
- Relational：先运行产生 SKIPPED 的 workflow，再运行实际 CREATE_RECORD 的 workflow；查询第二个 ID 只能返回其自己的 SUCCEEDED history 和真实 action。重启不重复效果。

验证：新增 `aut_lists_test.go` 重现两个不同 workflow 的 history，检查过滤、权限、pagination 与 scope 变化；完整 Go suite 和 AUT race 测试通过。实际 evaluator 复测单独保存，此文不代替全量成绩。
