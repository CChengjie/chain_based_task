# v7 覆盖报告生成器：待运行

**当前只准备了生成器，尚未生成覆盖快照。** 等严格校准提案合并、projection 与绑定刷新完成后，再读取真实结果生成报告。

生成器不会使用旧报告的“43 个候选”作为认证数量。它动态读取 `config/contract-evaluators.json`，输出：

- 实际 active、partial、deferred 和 superseded 清单及数量。
- 每个适用未 active Contract 的全部 observable、条款引用、已有断言与 case 归属。
- 无绑定断言、有断言但未认证，以及 observable 已认证而所在 Contract 仍未 active 的区别。
- 未认证的有效前置、projection 原因与当前来源哈希。
- 已知 SMTP 接受后进程崩溃窗口及独立 OIDC code redemption 观察缺口。
- 两轮完整评测的实际证据状态；缺失、未完成、旧来源、失败或 setup/quick 都不会被写成真实期限已通过。

仅在本目录的新子目录写入三个文件：`remaining-must-gaps.md`、`remaining-must-gaps.json`、`validation.json`。已存在的子目录拒绝覆盖；旧报告、projection、DAG、产品、配置和历史证据不修改。

从 02 的 `evaluation/` 执行。合并 projection 后、尚未完成两轮时，可使用：

```bash
python3 review/remaining-must-gaps-v7-20261014/generate_report.py --snapshot-name after-projection
```

该命令没有提供两轮证据，报告会明确记录 `NOT_SUPPLIED`，不会宣称已完成 8 小时验证。

两轮真正结束后，用新的快照名称，并提供 `tools/run_two_candidates.py --output` 对应的完整目录：

```text
python3 review/remaining-must-gaps-v7-20261014/generate_report.py \
  --snapshot-name after-two-complete-runs \
  --complete-run-root /absolute/path/to/the/two-round-output
```

生成器读取两轮 `results.json`、`frozen-inputs.json`、实际 summary、source receipts、assertions 哈希和 `sys-long-horizon-v1` receipt，逐项核对正式/诊断分、全部适用断言、active 实际执行、清理、来源一致及 Contract 稳定性。每轮 long receipt 必须实际 PASS、至少 28800 秒，并记录规范的期限常量；不能用手工布尔声明代替这些证据。

即使两轮完整通过，仍会保留所有未 active 的实质验证缺口，不把已认证子集满分表述成整个 work-order 已完整完成。
