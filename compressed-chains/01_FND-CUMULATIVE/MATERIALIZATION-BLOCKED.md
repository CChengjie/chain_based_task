# FND 物化状态

`STATUS: CODE_MATERIALIZED_STAGED`

## 正确的累计组装规则

FND-CUMULATIVE 不是把五个节点的代码简单并排复制。它应按节点链的边界组装：

- `B/` = `C311-REF-FND-01/B/`，即 FND 链第一个节点的 greenfield 基线；
- `ref-answer/` = `C311-REF-FND-05/ref-answer/`，即 FND-01 -> FND-05 顺序演进后的最终状态；
- 中间 FND-01..04 的 `ref-answer` 用于构建和验证连续性，不作为累计包的最终 `B/ref-answer` 目录；
- FND-05 的 `B` 应等于 FND-04 的 `ref-answer`，以此检查累计边界没有断裂。

## 当前状态

已使用 `/Users/xiang/.Trash/task-projects/` 中的节点项目完成组装：

- 当前 `B/` 来自 `C311-REF-FND-01/B/`；
- 当前 `ref-answer/` 来自 `C311-REF-FND-05/ref-answer/`；
- 组装记录见本目录的 `assembly-manifest.yaml`。

这是 staged cumulative package，不是完整 Corteza 最终产品交付。FND 的独立节点级验证仍需按 FND-01..05 顺序执行并写入 `evaluation/artifacts/`。
