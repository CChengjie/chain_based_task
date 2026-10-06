# FED-AUT-LIST-PREDICATE-006：分页错误判断的 jq 优先级

唯一索引：`FED-AUT-LIST-PREDICATE-006`。

对应 workorder：05_AUT-CUMULATIVE `R/work-order.md` 的 workflow/execution 列表分页与验证错误要求（14.21(a)）；由 06 继承。对应 evaluation case：`aut-admin-listing-validation`；断言：`aut.listing.page-size-error`；DAG 节点 `AUT-ADMIN-LISTING`、observable `aut-admin-listing.parameter-errors`，未改变入图范围。

实际响应为 HTTP 422、`error=VALIDATION_ERROR`、`errors` 包含 `OUT_OF_RANGE`，但旧 matcher `.error == "VALIDATION_ERROR" and .errors|any(...)` 的 pipe 优先级使布尔表达式的结果传入 `any`，导致正确业务响应失败。

修复仅给 `.errors|any(...)` 添加括号。仍要求顶层 `VALIDATION_ERROR` 且错误数组存在 `OUT_OF_RANGE` 或 `INVALID_FORMAT`，没有放宽可接受的错误码或状态。05/06 同一断言均修复。

回归：真实 jq 执行验证两个合法错误码均接受；错误顶层 error、其他错误码、空数组和 null 均拒绝。旧表达式对正确观察响应失败得到复现。可运行 `tools/coverage90/test_aut_list_error_predicate.py`。

同时检索 AUT、CMP、DATA 中同类裸管道优先级问题；本次只确认这一项，不更改其他合法表达式。旧全量证据保留，修复后的最终分数由正式 run.sh 重跑产生。
