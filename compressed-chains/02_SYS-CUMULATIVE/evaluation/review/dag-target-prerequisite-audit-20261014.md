# 02 DAG 与 43 个校准目标的依赖审计

DAG Pipeline 只读审计通过：177 个节点（51 inherited、126 SYS delta）、16 条依赖边、621 条原文义务记录；其中 172 个适用节点、5 个 superseded。work-order、01 显式 predecessor、02 reference 及 evaluation/config/contract-evaluators.json 均按明确路径提供。来源义务记录数不是独立验收 Contract 数。

首次审计使用工具默认 projection 路径 evaluation/contract-evaluators.json，因本任务实际路径在 config/ 子目录而失败；保留原失败报告。随后指定实际 projection 路径，审计无 errors/warnings。未修改任何被审计文件。

43 个拟认证目标没有未列入本批的未认证前置。41 个无 prerequisite；仅两个存在批内前置：

| 目标 | 必须先认证的前置 | 若前置未认证 |
| --- | --- | --- |
| SYS-PUBLICATION-HISTORY | SYS-PUBLICATION-COMMIT | 不能 active |
| SYS-PUBLICATION-ROLLBACK | SYS-PUBLICATION-COMMIT | 不能 active |

如果 SYS-PUBLICATION-COMMIT 和其余目标都取得完整、当前 hash 的正反例证据，依赖闭包允许全部 43 个认证；这是依赖可行上限，不是实际 active 数量。若 COMMIT 未通过，HISTORY 与 ROLLBACK 也不能认证，即使其自身局部断言通过。当前 active 仍为 0，所有目标均待真正认证。

有效前置已经按 supersession 规则解析且无环。通过只读 build_projection.build() 重建出的 projection 与当前文件完全相同，没有修改 runtime、config、DAG、projection 或 calibration 决策。逐项 43 个目标和哈希见 dag-target-prerequisite-audit-20261014.json。
