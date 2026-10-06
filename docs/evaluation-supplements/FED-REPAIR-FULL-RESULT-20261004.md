# 历史 v12 全量结果独立核算（仅 06 FED 累计包）

此文只保存 lineage v12 的历史测量。后续已继续修改产品与 evaluator，下面 98.06% 不代表当前版本成绩。当前修复进度和新证据以 [FED-INHERITED-REPAIR-001](./FED-INHERITED-REPAIR-001.md) 为准；本次历史证据及统计口径见 [FED-FULL-SNAPSHOT-LINEAGE-V12-023](./FED-FULL-SNAPSHOT-LINEAGE-V12-023.md)。

ref-answer全量：{'PASS': 3337, 'FAIL': 46, 'SKIPPED': 20}，3403条唯一声明断言，全量PASS比例98.06%。排除SKIPPED/NOT_EVALUATED后实际适用断言诊断分98.64%；正式DAG分100。active 49项，权重113，通过权重113。

B全部继承范围：{'PASS': 3321, 'FAIL': 47}，继承断言PASS比例98.6%；该运行是选择全部继承case的diagnostic，full_evidence=false，正式总分保持null，不可宣称完整FED分数。

对比基线1185 PASS /418 FAIL /1790 SKIPPED：FAIL减少372项，SKIPPED减少1770项；全量PASS比例从34.92%提升至98.06%。最终case库新增10断言，分母从3393变3403，不以排除未测的比例替代全量比例。

正式score只覆盖49 active DAG节点、113权重；当前FED delta没有active节点，采用空组权重归一化后score仍反映累计旧系统active节点。partial、deferred及其未验证语义不计入完整通过，workorder入图/关联率也不代表语义全覆盖。

ref证据：/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004073945-78700-297717565-candidate
B证据：/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004073946-78828-1215911215-candidate
两个运行cleanup：ref=0，B=0。
