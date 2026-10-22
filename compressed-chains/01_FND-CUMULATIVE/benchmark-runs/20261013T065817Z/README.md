# 01 benchmark：生成与首次评测记录

本轮已完成项目生成、冻结复制和一次 candidate 评测；**没有得到有效的独立 benchmark 成绩，也没有取得正式 100 分**。未将评测结果反馈给开发 agent，未按评分修改产品，未重跑或手工改分。

## 首次实际结果

| 项目 | 结果 |
|---|---|
| 状态 / 退出码 | `INFRA_ERROR` / `20` |
| 正式 overall | `N/A`（不是 0 分） |
| assertion score（诊断） | `99.59/100` |
| 全部适用断言 | `975/979` 通过，4 条失败 |
| current 断言 | `972/976` 通过；另有 3 条控制断言通过 |
| Contract 定义状态 | 27 active、22 partial、2 deferred |
| 本次正式有效覆盖 | `0/27`：探针错误使正式证据失效；并非没有运行断言 |
| 需求映射 | `51/51`；仅表示映射无缺口 |
| runner 用时 | 216 秒（3 分 36 秒） |
| runner 清理 | `cleanup_status=0`，结束后核对本轮资源无残留 |

原始报告：[report.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261013072346-36095-1331015822-candidate/report.md)；原始汇总：[summary.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/evaluation/evidence/20261013072346-36095-1331015822-candidate/summary.json)。归档副本见 `evaluation-result/`，关键字段见 `score-summary.json`，失败明细见 `failed-assertions.json`。

## 为什么没有正式分数

持久化探针已观察到真实产品记录绑定，并确认重启、强制重建、重复启动后三次记录与 API 内容保持一致。但恢复测试数据时，评测器把主键 `id` 放入 `UPDATE SET`；候选使用 PostgreSQL 合法的 `GENERATED ALWAYS AS IDENTITY`，数据库拒绝该更新：

```text
ERROR: column "id" can only be updated to DEFAULT
DETAIL: Column "id" is an identity column defined as GENERATED ALWAYS.
```

这使探针转为 `probe_error`，四条依赖该探针完整完成的断言失败。**不能把它解释为四个产品缺陷或产品持久化丢失。** 同时也不能将未完成的探针直接改判 PASS。

详见 [evaluator-failure-analysis.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/benchmark-runs/20261013T065817Z/evaluator-failure-analysis.md)，最终 PostgreSQL 原始证据定位见 `postgres-probe-error.json`。

它不是 Docker 未启动或下载失败等外部环境瞬态错误。解决它需要修改 evaluator，因此本轮保持冻结的 evaluator 和候选不变，不使用环境重试额度。

## 独立性审计

判定：**`INVALID_EXTERNAL_RESPONSE_EXPOSURE`**。

开发 agent 第一次自测的端口 18080 已被其他服务占用，其 Compose 应用未成功启动，但随后向预期健康地址发出的请求收到了占用方的 Corteza HTML。该外部内容已进入开发模型上下文，破坏本轮严格的无既有实现接触条件。随后 agent 切换到自己的测试端口 28172，未操作占用方。

全量审计未发现读取旧实现源码、B 产品源码、evaluation、Contract DAG 或 Codex 历史，也未发现利用该 HTML 开发产品的证据；不能据此把意外接触记成“零污染”。本次外部评测仅作为描述性结果保留，不作为干净的独立 benchmark 样本。

详见 [access-audit.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/benchmark-runs/20261013T065817Z/access-audit.md) 和 `access-audit.json`。这是独立目录和工具记录审计，不是操作系统强制文件读取隔离；审计的可见范围和局限也保存在该报告中。

## 项目与自测

新项目：[ref-answer/customer-system](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/ref-answer/customer-system)。旧实现整体保存在 [ref-answer-backup](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/ref-answer-backup)，23 个原始文件哈希一致。

开发 agent 交付 34 个文件，父任务原样复制并再次核对哈希。冻结源码压缩包为 `submitted-candidate.tar.gz`；源码清单为 `candidate-sha256.json`。本轮未修改 B、work-order、evaluation 代码/配置或历史证据。

- [REQUIREMENT-CHECKLIST.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/ref-answer/customer-system/REQUIREMENT-CHECKLIST.md)：168 条条款/子项/表格追踪行，**不是 168 个独立测试**。
- [DELIVERY-NOTES.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/ref-answer/customer-system/DELIVERY-NOTES.md)：真实测试命令、交付声明及自测限制。
- 最终 Go 产品版本实际运行了 `go test ./...`、`go vet ./...`、race，以及连接真实隔离 PostgreSQL 的两个集成用例，无 SKIP。
- Docker 自测覆盖默认/覆盖版本、空库启动、语言矩阵、故障恢复、重启/重建持久化和三种 SIGTERM 场景；metrics 回归有 FAIL → PASS 记录。
- 最终生命周期脚本增加的两组检查分别实际执行通过，但该脚本增加后未整份再次运行；不能声称最后脚本逐行完整重跑。
- 出站动态观测、原端口 18080 原样发布、预置前公共健康接口的完整连续采样仍有自测证据边界。

详见 [self-test-review.md](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/benchmark-runs/20261013T065817Z/self-test-review.md)。既不能凭自测通过，也不能凭未来 active 子集满分，声明整个 work-order 已完全验证。

## Prompt、CLI 与可复现记录

- [prompt.txt](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/01_FND-CUMULATIVE/benchmark-runs/20261013T065817Z/prompt.txt)：原样保存用户批准的完整 prompt，没有向开发会话提供评测实现或结果。
- `inputs/`：六份允许输入快照；`input-manifest.json`：来源与哈希。
- 新会话：`01a1340e-e9db-7e32-b388-3e78f32345b0`；实际模型 `gpt-6-astra`，推理设置 `medium`，沿用本机配置。
- 默认 CLI `0.142.5` 在任何开发工具执行前因模型版本要求被服务拒绝；改用本机 Codex 应用自带的 `0.162.0-alpha.17.2`，仅中性续接同一新会话。未继承父任务对话或续接历史开发会话。
- 运行可执行文件：`/Applications/Codex.app/Contents/Resources/codex-cli/bin/codex`。
- 原启动记录：`events.jsonl`、`cli.stderr.log`；实际生成记录：`events-resumed.jsonl`、`cli-resumed.stderr.log`；中性续接文字：`resume-prompt.txt`；最终提交：`agent-final.txt`。
- 成功 CLI 启动至父任务确认退出约 21 分 40 秒（观察耗时，不是精确服务计费时长）。
- CLI 报告累计输入 token `1,952,578`（其中缓存输入 `1,862,912`），输出 `48,822`，reasoning output `15,329`；按 CLI 原始字段保存，不推断费用。
- 初始和冻结后 `--validate-only` 均通过。首次评测命令为 `bash ./run.sh --candidate ../ref-answer/customer-system`；未运行 evaluation 的 `--release`。
- `run.json` 汇总运行元数据；`evaluation-attempt-1.json` 与 `.log` 记录唯一评测尝试；无第二次尝试。

## 完整性与资源清理

`pre-freeze-verification.json` 和 `post-evaluation-verification.json` 核对 B 9 个文件、R 2 个文件、evaluation 67 个文件（排除新旧 evidence 与 Python 缓存）、旧备份 23 个文件、候选 34 个文件及六份输入。全部保持各自基准哈希一致。

评测资源已由 runner 清理，父任务另按本轮专属 Compose 标签清理开发自测留下的 2 个容器、1 个网络、4 个测试卷；未操作占用 18080 的服务或其他项目。最终本轮容器、网络、卷均无残留；构建镜像/缓存保留。详见 `owned-resources-before-cleanup.json` 与 `owned-resources-cleanup.json`。

## 后续实验建议（本轮未执行）

先在独立维护任务中修复并校准 evaluator 的 identity 列恢复兼容性，冻结新 evaluator 版本；下一轮生成前先确认测试端口可用，并且只有确认端口归本轮容器后才发 HTTP 探测。之后启动全新干净开发会话，单独记为新实验，不能用新结果覆盖本轮记录。
