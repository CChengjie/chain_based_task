# 后续链条压缩包物化报告

已根据完整 ref repo 的 pinned source manifest，为 OPS、CMP、DATA、FED、WEB、AUT、C311、RPT、FIN 建立累计包目录，并合并各链现有节点的 `source-clauses`、`playwright`、`check-flow`、`expected-results` 文档。

当前这些目录是 `CODE_NOT_MATERIALIZED` 骨架，不能称为可通过的 B/ref-answer 验收包。原因是当前工作区没有这些链的前序 B 快照、ref-answer 增量快照、Docker runtime 和确定性 fixture。直接把最终完整 ref repo 同时复制为 B 和 ref 会失去增量语义，也不能证明行为差异。

## 已建立目录

`compressed-chains/<CHAIN>-CUMULATIVE/`：

- `evaluation/source-manifest.txt`：完整 ref repo 路径 allowlist；
- `evaluation/source-clauses.md`：该链所有节点条款合并；
- `evaluation/playwright.md`、`check-flow.md`、`expected-results.md`：累计验证规范；
- `MATERIALIZATION-BLOCKED.md`：当前缺少候选代码的明确原因；
- 空的 `B/` 与 `ref-answer/` 目录，预留后续物化位置。

## 物化条件

要升级为 FND 同等级完整验收包，必须先确定：

1. 该链的累计起点（B）和终点（ref-answer）；
2. 前序链 ref-answer 的固定快照；
3. 当前链新增代码的 allowlist 和依赖闭包；
4. Docker/Compose、数据库和外部 fixture；
5. 公开 API/真实 UI 的 Playwright 入口。

脚本 `materialize-chain-packages.sh` 会在这些条件满足后重新生成规范骨架；源码复制应使用固定 commit 的 `git archive`，并保留 provenance、hash 和排除清单。
