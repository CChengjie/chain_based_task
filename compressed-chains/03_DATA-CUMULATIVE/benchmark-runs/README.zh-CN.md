# 03 独立生成与诊断记录

## CLI 生成及首次非长时评测

`03-data-cli-20261022T134559+0800/` 保留实际 Prompt、生成元数据、独立性审阅、冻结源码快照，以及 `evaluation-without-long-horizon-20261022T144446+0800/` 下完整的公开诊断产物。实际模型为 gpt-6-astra / medium，候选位于 `../ref-answer-cli/customer-system`。

本轮选取 manifest 原顺序的 448 个用例，唯一排除 `complete-real-time-lifetimes` 的 6 条聚合断言，其余期限未调整。正式分为空；1927/2650=72.72% 是原始诊断通过比例。439 FAIL 包含前置阻断，284 ERROR 来自同一列表观察预算耗尽，不能视为相同数量的独立产品缺陷。详细分类见该轮 `evaluation-result.zh-CN.md` 和原始 `raw/`。

公开文档元数据造成的 849 条凭据扫描命中已另做公开来源哈希核对；这解释了这些命中，不证明候选完全没有其它保密或功能问题。旧 CONFIG_ERROR 和全部 FAIL/ERROR 保持原样。

## 已验证但未启用的修复

`03-evaluator-false-positive-repair-20261022T172654+0800/` 包含 `evaluator-fixes.patch`、原文件备份、拟修改文件和回归证据。修复针对公开文档元数据登记、Authorization 空白处理及 C locale 下中文 YAML 的 UTF-8 读取；67 项定点回归通过。

新版与旧校准源码绑定不同。用户明确选择保留补丁、暂不执行耗时校准；正式 evaluator 已恢复原版并通过 `--validate-only`。补丁不能直接当作已启用版本，也没有修复后候选成绩。

## 临时目录清理

`03-temp-directory-cleanup-20261022T180853+0800/` 记录删除 21 个 `.evaluation*` 和 5 个 `.candidate*` 临时目录前的依赖检查、移出原路径后的入口校验及源码不变审计。正式 evidence、产品与补丁均保留。

这些目录中的文件按原字节归档。JSON 和报告中的部分路径仍指向生成时的位置；本目录是发布归档，不声称已经解决跨 checkout 移植。
