# FED-FAILED-RERUN-001：失败定向复测与全量验收

补充执行流程，不改变任何产品契约或分数分母。适用 `06_FED-CUMULATIVE/evaluation` 的全部累计 DAG 节点；需求来源为 FND/SYS/DATA/CMP/AUT/FED 对应的 `R/work-order.md`，case 与条款的逐项关联仍以 `config/contract-evaluators.json` 和 `review/case-inventory.json` 为准。

1. 保存一轮完整 `assertions.jsonl`，同时区分 B 和 ref-answer。FAIL 是实际断言失败；SKIPPED 必须追查外部环境、首个产品前置失败或执行记录缺失。
2. 用 `tools/select-evaluation-rerun.py` 从已有证据选择 FAIL/SKIPPED，并加入声明依赖和产生 saved capture 的前置 case。输出 JSON 供审查，保持 manifest 顺序。未知 capture 会显式列入 `unresolved_captures`；工具不能推断未声明的状态副作用，需要人工复核。
3. 以 `EVAL_CASE_IDS` 执行诊断。必须从隔离状态真实建立会话、资源和执行记录；不得复用上轮产品结果作为本轮 PASS。子集通过率只用于修复检查，未选中项不能作为通过。
4. 产品缺口修复产品；配置注入、错误前置或把额外合法字段误判为失败则修复 evaluator，并记录唯一补充文档及原契约。不能删除失败 case 来提高分数。
5. 产品和评测器变更完成后，刷新指纹、配置验证，再运行全量候选评测。最终验收还需分别运行本节点 B 和 ref，并确认下个节点 B 与当前 ref 一致。变更前的全量结果不能作为变更后的验收。

示例（从 repository 根目录）：

```bash
python3 tools/select-evaluation-rerun.py \
  --evaluation compressed-chains/06_FED-CUMULATIVE/evaluation \
  --assertions compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/RUN/assertions.jsonl \
  --output /tmp/fed-rerun-selection.json
```

标准输出是诊断 `EVAL_CASE_IDS` 值。工具不自动修改配置、不自动运行、不生成产品成功证据。

## 等待边界

每个 HTTP 轮询保留声明的总时间上限，并让单次请求超时不超过剩余预算。对于期望状态之外的 400/401/403/405/422，同一请求的凭据、权限、方法或输入已经明确被拒绝，应立即保留该失败响应。404、408、429、5xx 和网络错误仍允许声明时间内恢复，避免破坏最终一致性契约。合法的 rate window 需要实际经过时间，不能因优化等待而跳过限流验证。

2026-10-04：依赖选择工具以登录→创建→读取三层依赖检查通过；真实产品诊断与全量证据另见 `FED-INHERITED-REPAIR-001.md`。本记录不宣称本轮产品达到 95%。
