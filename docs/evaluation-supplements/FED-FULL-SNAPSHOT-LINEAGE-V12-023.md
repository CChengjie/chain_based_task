# FED-FULL-SNAPSHOT-LINEAGE-V12-023：后续修改前的全量测量快照

唯一索引：`FED-FULL-SNAPSHOT-LINEAGE-V12-023`。

这份记录保存 2026-10-04 已完成的 **06 FED 累计评测、lineage v12 对应版本** 的实测结果。随后已合入 014–022 等产品与 evaluator 修补，并同步形成 lineage v13。下面成绩**不是当前 v13 版本成绩**；当前版本必须重新运行相应 evaluation 才能建立新成绩，不从定向回归推算全量通过率。

## 已完成的测量

| 运行范围 | PASS | FAIL | SKIPPED | NOT_EVALUATED | 统计口径 |
|---|---:|---:|---:|---:|---|
| 06 ref-answer 全量 | 3337 | 46 | 20 | 0 | 3337 / 3403 = **98.06%**，包含未测项的全声明比例 |
| 06 B 全部继承 case 与 controls | 3329 | 47 | 0 | 27 | 选择范围内 3329 / 3376 = **98.61%**；保留其余 27 项未执行 |
| 上一行中仅 inherited scope | 3321 | 47 | 0 | 0 | 3321 / 3368 = **98.60%** |

ref 排除未测项后的适用断言诊断分为 **98.64%**（3337 / 3383）。ref 正式 DAG 分为 **100**：仅 49 个 active 节点、113 权重参与计分，全数通过。仍有 720 partial、568 deferred、2 not_applicable；这些状态不能当作 workorder 完整语义验证通过。当前 FED delta 没有 active 节点，空组权重归一化后正式分主要反映累计旧系统的 active 节点。

B 是选择全部继承范围的 diagnostic，`full_evidence=false`，正式分和正式 assertion_score 保持 null；98.61% 是 `diagnostic_assertion_score`，不能称作完整 FED 的正式分。47 项 inherited FAIL 也意味着当时 B 尚未全部通过旧功能检查。

两次运行完整结束，cleanup_status 都是 0；ref 耗时 1700 秒，B 耗时 1704 秒。两边断言记录均有 3403 个唯一 ID，无重复；已独立核对完整声明清单、assertions_sha256 摘要和计分算术。

## 与原修复基线对比

原基线是 1185 PASS / 418 FAIL / 1790 SKIPPED，共 3393 项。原全声明 PASS 比例 **34.92%**，适用断言诊断分 73.92，active DAG 正式分 44.25。

本快照的 ref 相对基线减少 **372 FAIL**、**1770 SKIPPED**，全声明通过率提高 **63.14 个百分点**至 98.06%。case 清单期间新增 10 项，分母由 3393 变为 3403；比较时分别使用各自完整声明分母，不把 SKIPPED 排除后的比例当作全声明比例。

## 可复核的版本与证据

- 旧 lineage 快照：[v12 manifest](/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/lineage/history/ref-b-lineage-v12-before-post-full-repairs.json)。
- 当前滚动版本（会随后续修补更新，不是 v13 历史快照）：[当前 lineage manifest](/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/lineage/ref-b-lineage.json)。
- ref 运行：[summary.json](/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004073945-78700-297717565-candidate/summary.json)。
- B 运行：[summary.json](/Users/xiang/Documents/SRS-bench/chain_based_task/compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004073946-78828-1215911215-candidate/summary.json)。

ref 运行 case fingerprint：`86a2297fae525f9523bd1e5668619f54bce836a15ad8205093a76c12bd15567d`。

ref 运行 contract fingerprint：`ec050309755cfb47d3d36f654db26e17b314861c60373998afebcb8d85e4e059`。

B 运行 case fingerprint：`86a2297fae525f9523bd1e5668619f54bce836a15ad8205093a76c12bd15567d`。

B 运行 contract fingerprint：`ec050309755cfb47d3d36f654db26e17b314861c60373998afebcb8d85e4e059`。

v13 同步只确认 `06/B = 05/ref-answer`、`07/B = 06/ref-answer` 和 01–10 所有后继 B 的文件树等同上一节点 ref。哈希仍采用排序 `[relative_path, file|link, content_sha256]` 数组的紧凑 UTF-8 JSON，忽略 `.DS_Store`。文件树关联验证不证明当前产品通过率或全部旧功能已实现。
