# FED-AGGREGATION-BLOCKED-001：阻塞断言与真正缺失断言的区分

这是 evaluator 汇总修补，不新增或放宽产品要求。关联 `specification-first/episodes/C311-REF-DATA/R/work-order.md` 12.2、12.5、12.6、12.12、12.13，以及 06 累计 DAG 的五个 `COV90-COV90-DATA-OAUTH-{EXPIRED,WRONG_AUDIENCE,WRONG_ISSUER,INVALID_SIGNATURE,UNKNOWN_CLIENT}` 节点。

完整 run `20261003153421-36397-700117924` 中，断言 `cov90.data.oauth.negative.status.319` 至 `cov90.data.oauth.negative.error.328` 共十项实际已写入 `assertions.jsonl`：均为 `SKIPPED`、`applicable:false`、`failure_category:precondition_blocked`，理由是缺失相应外部 token fixture。原聚合器却只接受以大写 `BLOCKED_BY_` 开头的理由，丢弃了这十项使用小写 `blocked_by_fixture` 的合法阻塞记录，误生成 `MISSING` 并把整个评测判为 `CONFIG_ERROR`。

聚合器现在优先读取结构化 `failure_category:precondition_blocked`，并兼容大小写不一致的历史 `BLOCKED_BY_` 前缀。这些记录继续为 `SKIPPED`，对应 active contract 为 `BLOCKED`，不算 PASS。真正没有记录的断言仍生成 `MISSING`，完整评测仍按既有门禁判为配置错误；不把任意非适用 SKIPPED 自动当成阻塞。

回归工具 `compressed-chains/06_FED-CUMULATIVE/evaluation/tools/test_blocked_aggregation.py` 直接提取并执行生产 runner 的聚合表达式，覆盖 PASS、大小写阻塞、仅结构化分类、产品前置阻塞、真正缺失、无关非适用跳过、未执行、产品失败九种情景。所有非 PASS 情景均不能产生 100 分。

旧 run 的原证据和 `CONFIG_ERROR` 状态保持原样。独立诊断重聚合位于 `docs/evaluation-results/ref-chain/06-fed-aggregation-review-20261003/`：只重新组织旧断言结果，不按新的 case 条件重测，不属于新 release 证据，不发布新的产品通过率。
