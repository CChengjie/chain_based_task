# OPS 重建与验证状态

本文件名沿用历史记录，并不表示当前目录缺少产品源码。

- 历史来源：`/Users/xiang/WORK/phd_work/se-e2e-benchmark/corteza_fde`，commit `4c107784d181a3c31c78e2ad8e361c197f37ea85`，旧链末节点 `C311-REF-OPS-05`。这描述旧物化来源，不是当前运行结果。
- 当前结构：`B/customer-system` 继承冻结的 09 City311 reference；`ref-answer/customer-system` 为累计重建产品，新增真实 `backup`、`restore` 入口和 `verification/ops_archive.py`，保留前节点能力。
- 当前继承清单：`../lineage/ref-b-lineage.json`。v23 已核对20棵源码树与9组继承关系；09 reference与10 B一致，只有10 reference更新，前19棵树pin保留，v22已归档。
- 当前评测入口：`evaluation/run.sh`。旧 staged-adapter 专项证据保存在 `evaluation/history/legacy-before-workorder-pipeline/`，不替代当前产品的完整评测。
- 最终同版完整ref成绩：**3616/3640＝99.34%**；新增OPS24/24＝100%。B旧scope3590/3616＝99.28%，新增24NOT_EVALUATED。ref保留6FAIL/18SKIP，状态CANDIDATE_FAIL/退出10；B旧scope为诊断，保留8FAIL/18SKIP。两cleanup=0。95%目标已经达到，仍不能宣称所有断言或全部workorder/annex语义通过。
- 最终证据与未通过ID清单：[OPS报告](../../docs/evaluation-supplements/OPS-REPAIR-FULL-RESULT-20261005.md)、`evaluation/review/OPS-final-ref-independent-audit-20261005.json`、`evaluation/review/OPS-final-ref-nonpass-ids-20261005.json`。

运行和恢复前置条件见本节点 README 与产品 `DELIVERY-NOTES.md`。历史证据、前节点评测成绩和旧来源信息继续保留；最终成绩必须带当前产品树、evaluator 和 fixture 的版本绑定。
