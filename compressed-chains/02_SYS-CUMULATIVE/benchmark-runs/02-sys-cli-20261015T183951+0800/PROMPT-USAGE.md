# 02 benchmark Prompt 使用说明

可以直接把 `prompt.txt` 的全文粘贴到 agent 的输入框中，不需要先开发脚本。前提是 agent 的工作目录已经包含本次允许输入。需要保存模型、工具调用、耗时和首次评分记录时，使用 `codex exec` 更便于复现；脚本只是组织这些步骤，不是生成产品的必要条件。

本文仅是使用说明，不修改本次实际 prompt，不启动新开发或重跑评测。

## 使用哪个 Prompt

本次实际输入是 [prompt.txt](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/prompt.txt)。复制文件全文即可，运行命令和本文无需一起发给开发 agent。

这份 prompt 适合当前 **02 基于 B 增量开发** 的流程：明确要求读取原始规范、保留基线能力、逐项落实 MUST、自测和诚实记录缺口，同时约束允许输入和首次评分协议。它没有规定数据库表名、内部模块设计、评测断言或“得分技巧”，技术细节由 work-order、附件及实际 B 提供。复用于后续阶段时，应在新的实验版本中调整任务名称和输入路径，不能把 02 的增量任务直接当作 01 的从零开发任务。

复用时保留这些原则：目标写成“完成全部适用需求”；产品接口与期限以原规范为准；让 agent 自行选择规范允许的实现；要求有效自测、遗漏审查和剩余问题记录。不要把外部评测失败项补入同一轮独立生成 prompt，也不要把未覆盖需求等同于已实现。Prompt 能改善执行方式，不能保证生成结果正确或满分。

## 准备独立目录

在仓库之外建立一个新的工作目录。每次实验用新目录和新日志目录，不复用已完成开发的工作区。以原始 02 的 B 为起点；不要把本次已经生成的候选当作下一次的初始 B。

目录中只放以下材料，保持相对路径：

| 路径 | 用途与要求 |
| --- | --- |
| `R/work-order.md` | 本轮验收规范，保持原文。 |
| `B/customer-system/` | 02 的起始产品；本次初始内容与当时 01 reference 一致。 |
| `B/current-system.md` | 描述实际起始产品，不能混入当前 SYS reference 实现提示。 |
| `B/constraints.md`、`B/customer-context.md` | 原始背景与补充约束。 |
| `B/customer-contract.yaml` | 保留需求 ID、rule、rationale；本次只移除了 oracle、coverage 元数据。 |
| `runtime/` | 原始 README、City 服务 Compose、运行参数、身份配置及提供的证书文件。 |
| `annexes/` | 原始 city-directory、export-schemas、translation-catalogue。 |
| `BENCHMARK-ENVIRONMENT.md` | 本次允许使用的 Compose 项目名、端口与资源边界。 |
| `local-test/compose.env` | 独立自测配置；本次仅调整 APP_PORT、APP_BASE_URL、CITY_NETWORK 三项隔离值。 |

原始 `runtime/compose.env` 保持原样；参数通过文件提供，不把凭据复制进 prompt 或公开说明。新的实验应重新分配可用端口、独立 Compose 项目名和网络名，并记录变更。若 City 身份服务回调需要适配本次应用端口，只调整本次隔离测试实例并保存记录。

不要复制其他候选、当前 SYS reference、备份、evaluation、Contract DAG、历史答案或评测证据。开发产物全部写到独立目录的 `B/customer-system/`，不能直接覆盖仓库中的原始 B。

本次原始输入清单见 [input-manifest.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/input-manifest.json)。原始 B 背景文档包含一般评测背景说明，这一残留已在 [input-independence-audit.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/input-independence-audit.json) 中披露；本次没有为此修改已投放输入。未来若调整输入清理策略，应记录为新的实验版本。

## 方式一：直接输入到 Agent

1. 将上述独立目录作为 agent 的项目工作目录，确认它能够读取文件、修改产品并运行测试。
2. 新建空白会话，不续接讨论过 reference 或评测结果的旧会话。记录所选模型、推理设置和开始时间。
3. 将 `prompt.txt` 全文粘贴到输入框并发送。只粘贴 prompt 而未提供工作目录，会缺少开发所需材料。
4. 让 agent 完成开发、自测和遗漏审查。可提供必要的运行环境信息，但不要提供评测源码、参考实现或外部评分反馈。
5. agent 提交后保存会话、工具记录、需求对照表和自测证据，再由评测方冻结产物。

输入框方式也可做实验，但“新会话”本身不保证没有额外上下文。应记录可用的全局说明、技能、记忆、插件和连接器，审计实际访问。目录隔离加访问审计不等于强制文件系统沙箱。

## 方式二：使用 Codex CLI

`codex exec -` 从标准输入读取完整 prompt；`--json` 保存 JSONL 事件，`-o` 保存最终回复。这些接口见 [OpenAI 官方非交互模式文档](https://developers.openai.com/codex/noninteractive/)。

下面依据本次成功启动的真实参数整理。先准备好新工作目录，将两个占位路径改成绝对路径；日志目录也应是新的。当前运行和历史目录不要原样重复使用。

```bash
SYS02_WORKSPACE='/absolute/path/to/new-independent-workspace'
SYS02_LOG_DIR='/absolute/path/to/new-benchmark-artifacts'
SYS02_PROMPT='/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/prompt.txt'
SYS02_CODEX='/Applications/Codex.app/Contents/Resources/codex-cli/bin/codex'

mkdir -p "$SYS02_LOG_DIR"
env -u CODEX_THREAD_ID "$SYS02_CODEX" exec \
  --json --color never --skip-git-repo-check \
  --sandbox danger-full-access \
  -c 'approval_policy="never"' \
  --disable apps --disable plugins --disable memories \
  --disable multi_agent --disable hooks \
  -c mcp_servers.computer-use.enabled=false \
  -c mcp_servers.drawio.enabled=false \
  -c mcp_servers.node_repl.enabled=false \
  -C "$SYS02_WORKSPACE" \
  -o "$SYS02_LOG_DIR/agent-final.md" \
  - < "$SYS02_PROMPT" \
  > "$SYS02_LOG_DIR/events.jsonl" \
  2> "$SYS02_LOG_DIR/stderr.log"
SYS02_CLI_EXIT=$?
printf '%s\n' "$SYS02_CLI_EXIT" > "$SYS02_LOG_DIR/exit-code.txt"
```

这段命令展示开发启动入口，不包含输入复制、哈希、访问审计和评分调度。它沿用本机配置，没有覆盖模型或推理设置。本次实际记录为 `gpt-6-astra`、`medium`，CLI 为 `0.162.0-alpha.17.2`；换机器或版本后应记录实际值，不能仅凭命令没有覆盖参数就认定配置相同。

本次为了允许 Docker 自测使用了 `danger-full-access`。它代表广泛文件系统权限，不能用于声称已强制隔离；实验仍依赖允许输入、独立资源和访问审计。`--disable` 与 MCP 参数是本次本机环境的启动配置，其他环境应核对实际可用能力和 CLI 版本。

本次启动器还清理了继承的评测、应用、运行参数、证据及会话环境变量；实际被移除的变量是 `CODEX_THREAD_ID`。手动执行时使用未加载评测环境的终端，不要先把 evaluation 的环境变量或输出灌入开发进程。模型认证沿用本机已登录状态，命令中不需要填写令牌。

真实参数与执行环境可查 [cli-launch.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/cli-launch.json) 和 [actual-session-metadata.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/actual-session-metadata.json)。这些是复现依据；不要直接重跑指向旧产物目录的历史启动器。

## 提交、冻结与首次评分

开发 agent 可以反复运行自己的测试并修复。提交后由评测方执行以下步骤，开发方不再接收本轮评分信息：

1. 保存实际 prompt、输入清单和哈希、CLI 版本、实际模型与推理设置、会话 ID、工具事件、最终回复、耗时及可获得的用量。保留产品中的自测证据及逐条需求清单。
2. 审计访问记录，核对未读取禁止实现、评测源码或历史答案，未操作其他项目。检查原始 B、reference、work-order 和 evaluator 保护快照。
3. 对提交产品计算文件哈希，将 `B/customer-system/` 原样复制到新的候选目录并核对一致。父任务不替开发 agent 补代码。本次候选位置为 [ref-answer-cli/customer-system](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/ref-answer-cli/customer-system)，已存在，不要覆盖。
4. 冻结候选与 evaluator 后，由评测方先配置校验，再做独立 candidate 评分。只使用首次完整、有效结果，不按结果修改产品或挑选更高分重跑。

本次使用的评测入口形式如下，供之后新的冻结候选使用；不要因此重复启动当前实验。新的候选目录不同，应同步修改 `--candidate` 路径。

```bash
cd /Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/evaluation
bash ./run.sh --validate-only
bash ./run.sh --candidate ../ref-answer-cli/customer-system
```

不使用 `--release` 混入 B 的结果。明确的基础设施错误最多允许修复环境后重试一次，候选及 evaluator 哈希必须不变，保留全部尝试。有效产品失败不能作为基础设施重试；若以后反馈失败行为让 agent 改进，必须另记为反馈修复实验，保留首次成绩。

最终应同时报告首次实际状态、分数、断言结果、适用范围和剩余验证缺口。CLI 正常退出、自测通过或评测满分，都不能单独证明所有 work-order 要求已被完整验证。本文没有使用本次外部评分结果修改 prompt。
