# DATA-CUMULATIVE 累计验收包

当前需求入口是 `R/work-order.md`，配套输入为 `B/current-system.md`、`annexes/` 和 `runtime/`；`input-sources.json` 记录来源及哈希。`R/acceptance-behavior.md` 是供 Contract DAG 使用的可追溯行为视图。顶层旧规格摘录和需求细则表保留作历史背景，不替代当前工作单。

## 产品与评测

- `B/customer-system`：继承的 SYS 基线。
- `ref-answer/customer-system`：本轮独立生成实验使用的固定 reference baseline。
- `ref-answer-cli/customer-system`：根据工作单独立调用 Codex CLI 生成的候选；没有根据外部评分反馈修分。
- `evaluation/`：评测入口、断言、探针、校准记录和当前依赖的原始证据。
- `benchmark-runs/`：CLI Prompt、实际结果、未启用的修复补丁及清理记录。

从仓库根目录执行配置与证据校验：

```bash
bash compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh --validate-only
```

当前范围为 50 active（权重 104）、186 partial、23 deferred、12 superseded。209 个适用合同仍未完整认证，不能把断言通过率解释为全部 MUST 已验证。Reference 两轮均完整 2656/2656 PASS、正式及诊断均为 100、cleanup 均为整数 0，且两轮均已有 Root 独立接受；独立稳定性审计确认 271 个合同结果一致。第二轮接受回执仍将最终 scope/交付文档收尾记为 pending，不代表全部 MUST 已验证。后来取消的是 CLI 长时评测。

CLI 的非长时评测选了 448/449 个用例，跳过 6 条长时聚合断言。原始结果为 1927 PASS、439 FAIL、284 ERROR、6 NOT_EVALUATED；72.72% 仅是诊断通过比例。原始状态为 CONFIG_ERROR、正式分为空。公开文档元数据被误当凭据及中文 YAML 编码误判的修复通过了 67 项定点回归，但用户选择暂缓重新校准，因此补丁未启用、没有修复后新成绩。详见 `benchmark-runs/`。

## 证据与移植边界

本次保留当前校准引用的原始文件及已接受首轮 reference 证据，不将失败改写为通过，也不把旧结果重绑到新源码。部分校准及原始观察指针仍使用生成时的绝对路径；不同机器或 checkout 路径不能保证直接通过校验。本次发布保留这一限制，没有为绕过它改写冻结源码或证据。

完整评测包含真实的分钟级至八小时期限观察。配置校验不启动 Docker 或产品评测；它也不替代完整 benchmark。
