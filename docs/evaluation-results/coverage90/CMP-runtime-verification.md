# CMP：最终 v3 诊断运行

本报告对应 v3 冻结定义，实际运行 reference/B 的 20 个 case（含显式依赖）。这是诊断子集，完整 runtime 通过率未认证，不能用于 release。

| 候选 | exit | PASS | FAIL | SKIPPED | ERROR | 未选显式 NOT_EVALUATED | 清理 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ref | 30 | 51 | 23 | 1 | 0 | 1298 | None |
| B | 30 | 42 | 32 | 1 | 0 | 1298 | None |

未选测试与缺夹具测试均不算通过。v3 原始筛选收据没有遍历未选 sequence 的内部断言，最终聚合因此报 CONFIG_ERROR 并 exit 30；原始聚合失败没有被诊断状态掩盖。这些断言仍是未执行，authoring 已补齐记录逻辑，不会改变选中测试的断言。完整定义的未选断言总数与原始显式记录差额详见 JSON。

## ref

- 原始报告：[report.md](../../../compressed-chains/04_CMP-CUMULATIVE/evaluation/evidence/20261002095718-34162-2500322301-candidate/report.md)
- 清理独立复核（容器/网络/volume）：`{"container": 0, "network": 0, "volume": 0}`；fallback summary 未保留原始清理字段。
- 原始聚合状态：`CONFIG_ERROR`；聚合错误：`an applicable Contract assertion was not produced`。
- 选中 case 状态：`{"FAIL": 10, "PASS": 9, "BLOCKED_OR_SKIPPED": 1}`
- v3 定义核对：`{"run.sh": true, "cases.json": true, "manifest.json": true, "contract-evaluators.json": true}`
- assertions digest 与 summary 一致：`None`
- 未选定义断言：2382；显式记录：1298；未显式记录：1084。

## B

- 原始报告：[report.md](../../../compressed-chains/04_CMP-CUMULATIVE/evaluation/evidence/20261002095716-34161-2469414886-candidate/report.md)
- 清理独立复核（容器/网络/volume）：`{"container": 0, "network": 0, "volume": 0}`；fallback summary 未保留原始清理字段。
- 原始聚合状态：`CONFIG_ERROR`；聚合错误：`an applicable Contract assertion was not produced`。
- 选中 case 状态：`{"FAIL": 12, "PASS": 7, "BLOCKED_OR_SKIPPED": 1}`
- v3 定义核对：`{"run.sh": true, "cases.json": true, "manifest.json": true, "contract-evaluators.json": true}`
- assertions digest 与 summary 一致：`None`
- 未选定义断言：2382；显式记录：1298；未显式记录：1084。

逐项选中断言结果、失败/错误/夹具阻塞、启动指纹及摘要摘要校验见 [JSON](CMP-runtime-verification.json)。旧中断全量与 v2 诊断报告另存为 superseded/v2；不能混合不同定义的计数。
