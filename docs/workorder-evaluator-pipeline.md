# 可复用的 Workorder → DAG → Evaluator 流程

这套流程适用于从 workorder 构建新 evaluator，也适用于核查旧 evaluator、补齐 partial 和增加边界 case。每个节点只替换来源、接口 adapter 和夹具；来源绑定、覆盖口径、校验规则、运行证据和交付结构保持一致。

本流程维护 evaluator。是否修改 reference/B 产品由本次用户任务决定；规范要求、参考实现当前行为、测试夹具假设必须分开。reference 通过不能成为放宽规范的理由。

## 下次如何直接使用

向执行者提供节点目录、当前 workorder、继承来源、reference/B，以及允许使用的运行环境。可使用仓库 skill `.agents/skills/workorder-evaluator/SKILL.md`，或复制 [可复用任务指令](templates/workorder-evaluator/task-prompt.md)。

新节点从 [workflow.example.json](templates/workorder-evaluator/workflow.example.json) 复制配置到自己的 `evaluation/config/workflow.json`（按节点目录规范设置路径基准），按实际文档声明独立表格和 registry。不要复制 SYS 的 417 项、接口、role 或 case ID。已有格式不同的 DAG 先写 adapter，禁止仅改哈希宣称已迁移。

```mermaid
flowchart LR
  A[固定来源与任务边界] --> B[全量条款盘点]
  B --> C[拆分条件与断言]
  C --> D[Contract DAG]
  D --> E[Case 与边界矩阵]
  E --> F[来源和可执行检查]
  F --> G[隔离运行与负向校准]
  G --> H[生成报告与缺口]
  H --> E
```

## 输入与交付结构

| 输入 | 必须明确的内容 |
| --- | --- |
| 当前任务 | task ID、目录、当前节点/累计链、客户约束是否适用 |
| 规范来源 | 主 workorder、继承 workorder、annex、覆盖/替换规则、版本、SHA256 |
| 候选 | reference 和 B 的真实路径、revision/内容指纹，不能混用其他链的 B |
| 环境 | 启动入口、外部服务、网络、可用时钟/故障/数据/权限夹具、资源预算 |
| 旧评测 | registry、DAG、账本、报告；保留其版本，先查是否仍对应当前来源 |

建议每个节点将 workflow、契约与 case registries 放在 `evaluation/config/`，coverage-plan 放在 `evaluation/review/`，执行 adapter 放在 `evaluation/runtime/`，保留单一 `evaluation/run.sh`。若仓库已有自己的 schema，保留并用 adapter 接入。共享的补充索引和结果文档放在 `docs/`；历史报告与当前报告分开。

## 1. 固定来源和适用范围

记录当前 workorder、继承文件、annex、runtime 输入的路径和 SHA256。说明当前条款覆盖哪些旧规则，客户约束是否存在，不能让 functional 版本继承已剔除的客户要求。

输出来源 manifest。来源变化时列出新增、删除、拆分、迁移的要求及受影响 DAG/case；审核语义后重新生成。不能只更新旧 hash。编号移动保留 migration 映射，避免把新要求错认成旧合同。

## 2. 全量盘点，检查是否真正全部入图

编号条款、字母子条款、独立表格行都必须有稳定 locator/ID。保存文件 hash、源码范围和完整条款内容。另行核查未编号 MUST、段落列表、跨文件引用、annex 和禁止行为；不能只让同一个正则同时生成和校验 inventory。

每项标明 normative/定义/结构，以及为何如此分类。纯父容器不必另造测试；含实质要求的父节点必须有自己的断言或明确的必需子断言集合。文档父子边不自动证明产品符合要求。

输出全量 inventory 与独立盘点审核记录。总数从来源生成，不固定为 SYS 的 417。

## 3. 把一条要求拆成可审查的断言

逐项写明主体、前提、动作、可观察结果、关系、禁止行为及适用边界。一条要求有多个谓词时，必须分别有 assertion ID，不能只挂一个大 case 就标完整。

例如“422 + 固定 error + retryable=false + 字段错误 + 不修改记录”是多个断言。审计 before/after 与禁止泄密同时适用时，要说明脱敏表示；不能为证明 before/after 而要求输出密码、hash 或 token。

采用 [覆盖审核模板](templates/workorder-evaluator/coverage-review.example.json)。完整覆盖需要已审核的必需断言集合全部有实际执行路径； registry 的 `tested` 只是旧格式的声明。

## 4. 建立 DAG 和显式执行依赖

至少区分两类边：文档结构边、执行前提边。关联链是 source obligation → assertion → executable case，并有反向索引。只允许引用真实存在的节点；执行依赖须无环。

Case 记录 `depends_on`、`fixture_ids`、真实 callable/entrypoint、`mutates`、`restores` 和预算。前置数据缺失或恢复失败时，阻塞依赖它的后继，不能靠 registry 顺序、隐式共享 cookie 或“最后再 signout”维持正确性。

如果父要求等价于一组子断言，可明确记录集合闭包证明；不自动继承通过，也不需要重复执行一遍同样的断言。

## 5. 选择判断方式并增加边界

| Contract | 使用场景 | 必须写明 |
| --- | --- | --- |
| Exact | 固定状态码、错误码、枚举、CSV header | 原规范依据与精确值 |
| Invariant | 字段存在、类型、合法集合、无秘密 | 条件、范围、观察面 |
| Normalized | 无业务差异的顺序、临时值、等价表示 | 可忽略项及不可忽略项；业务 ID 的跨请求关系必须保留 |
| Alternative | 多个规范允许的业务结果 | 合法结果集合与业务理由，不以兼容 reference 为理由 |
| Relational | 创建后查询、重启保持、撤权、幂等、重试 | 前后状态、关系、恢复步骤 |

按要求选择：正常值、边界内/边界点/边界外、缺失/null/空/错误类型、枚举合法/非法、权限同范围/跨范围、重复/并发、失败无修改、故障/恢复、到期前/到期后。

优先使用等价类与风险组合，记录分区理由；不是无限枚举所有输入。有限路由或 payload 扫描可以提供证据，但不能独自证明“所有 API 永不泄密”。模型存储要求不能仅靠 fixture 文件存在或 HTTP 成功来证明。

## 6. 准备夹具，登记补充细则

区分已可执行、已部分可执行、缺明确夹具/观测、尚待新增，以及纯定义/结构。`planned=0` 表示已处置，不等于完整覆盖。部分已执行且剩余缺夹具时，保留 `partial` 并另记 `needed_capability`；不要统一称 deferred。

需要新增未被原文确认的细则时，使用 [补充索引模板](templates/workorder-evaluator/supplement-template.md)，分清：规范解释、测试观察程序、待确认的新业务要求。索引唯一，同时链接准确 source locator、DAG node、assertion/case。原文未规定的 adapter 字段、观察预算、非法输入处置不能伪称原文规则。按当前用户授权推进，未定业务细则不影响其他独立工作。

需要真实 SMTP/身份服务、可推进时钟、撤权、跨范围数据、网络出口观察时，优先补实际夹具。夹具缺失不应把产品计为失败；连接断开或不满足契约则是运行结果，仍须区分测试恢复失败与产品行为。

## 7. 先检查，再运行单一 run.sh

静态检查来源 hash、遗漏/重复 locator、完整文本或已审核 source span、双向引用、契约/期望、真实可执行函数、断言关联、执行依赖无环、annex/fixture pin、补充索引。

随后保持一个 `run.sh` 入口，按显式依赖准备隔离环境、执行 case、记录断言结果、恢复并等待 ready、清理自己创建的资源。已运行环境模式缺所需夹具时仅阻塞有关 case。测试自己的恢复程序，避免故障用例污染后续正向测试。

运行 reference、B，并对关键合同构造有针对性的 negative fixtures。B 已有该能力时可以通过；标为不具辨别力，不能强迫所有 B case 失败。reference 失败保留原证据，核查规范/测试/产品哪一方有问题，禁止直接复制其行为为期望。

预算是 runner 停止条件；若规范未规定，不能把预算秒数变成新增产品 SLA。

## 8. 生成唯一当前报告并继续补缺口

每次记录 run ID、源文件/registry/DAG/evaluator/fixture hash、候选 revision、实际命令/预算、断言及 case 结果、恢复结果。记录时间不等于绑定执行版本。若 case 中途失败，后续断言是 not_run，不能把整个 case 关联的所有 locator 都判失败。

| 指标 | 分母与解释 |
| --- | --- |
| 来源入图率 | 入图 locator / 已独立审核的全量 source locator |
| 完整覆盖声明 | 声明完整的 locator / 全量 locator；旧 `tested` 仅用于此项 |
| 已审核断言覆盖 | 有真实执行路径的必需断言 / 已审核必需断言；另报完整满足断言集合的 requirement |
| 部分可执行范围 | 有部分断言的 locator；附 missing_assertions |
| 阻塞 | 数量、具体能力、已执行范围、下一动作 |
| 运行通过率 | pass / 本次实际执行 case 或 assertion；分开 not_run/blocked，不等同规范覆盖 |
| 负向辨别力 | 能发现对应故障/缺能力的合同；B 的已有功能标 nondiscriminating |

同时给全量 locator 分母和适用规范项分母，公开说明排除理由；不悄悄改分母让比例变高。报告模板见 [report-template.md](templates/workorder-evaluator/report-template.md)。只生成一个当前汇总，历史按 run ID 单独保存，禁止把 83/85/86 等旧 case 数手工拼成当前结果。

迭代顺序：真实失败的诊断 → 可补断言的 partial → 高收益边界 → 所需夹具 → 重审覆盖。补充 case 后重新生成 DAG/账本/清单，并重跑受影响 case；出现新风险或验收需完整结果时才再跑全量。

## 共享检查工具及当前 SYS 示例

`tools/workorder-pipeline.py` 是无第三方依赖的只读检查工具。它支持当前 specification-first locator/DAG/ledger 格式，输入由 `workflow.json` 配置；其他格式先适配。它校验已声明的依赖引用与环；新节点配置可启用 `require_explicit_dependencies`，现有未声明依赖的节点会收到限制提示。它不生成产品 case、不审核业务断言完整性、不执行 Docker、不修改 reference/B。

```sh
python3 tools/workorder-pipeline.py \
  --config specification-first/episodes/C311-REF-SYS/evaluation/config/workflow.json \
  --report docs/evaluation-results/SYS-reference-final.json \
  --json /tmp/sys-workflow-audit.json \
  --markdown /tmp/sys-workflow-audit.md
```

退出码：0=来源/关联/报告定义检查通过；10=发现错绑、旧报告或遗漏；30=配置/适配器错误。case 失败本身不让这个只读门禁失败；它会在报告中明确列出。缺逐断言证据或执行指纹时标注证据限制，不自动认定完整覆盖。执行指纹核实列只表示所列 evaluator/fixture/source 文件，与候选内容、实际部署身份和变换后的 runtime 版本分别核查。

当前 SYS 接入时：417 locator、86 case、完整覆盖声明39.33%、有可执行case关联88.01%。这是声明/关联口径。当前 reference 的86-case报告定义检查通过；已保存的旧B报告只有83个case且case定义不同，被新工具拒绝作为当前结果。流程更新没有重跑产品，历史原始报告保留。

SYS runner 现已在新运行开始时记录 `run_id`、`execution_bindings`，结束时检查来源、DAG、registry 和所列执行输入是否变化。旧报告未回填指纹。该记录当前不验证候选源码版本、外部部署身份或逐断言覆盖；新运行仍须补这几类独立证据。当前 SYS 的执行依赖仍使用历史排序，不因本流程发布而宣称已完成依赖重构。

共享配置验证不替代节点自身 `run.sh --validate-only` 对实际 callable 和运行配置的检查。旧报告没有 evaluator/fixture 执行指纹，工具会警告，不能声称完全核实了它的执行版本。

## 历史 compressed-chain 格式

旧 `tools/trace-evaluator.rb` 面向 `R/contract-dag.yaml`、manifest、contract-evaluators、assertion case projection 的 schema，可继续独立使用：

```sh
ruby tools/trace-evaluator.rb --task compressed-chains/02_SYS-CUMULATIVE
```

它与 specification-first SYS 的 JSON pilot 不是同一个包。task boundary、继承来源和B都必须分别核查；新流程不会通过把一个包的结果复制到另一个包来修复旧来源绑定。

### 累计链的继承库存迁移

先审核父节点当前来源及逐条迁移记录，再使用 `tools/inherit-workorder-inventory.py --parent <父节点目录> --child <子节点目录>` 预览；加 `--apply` 才写入。该工具依赖 PyYAML，保存迁移前 DAG/projection 和来源变化清单。它只迁移来源库存：新父合同在子节点没有可执行实现时仍为 `deferred`，并注明 `missing_child_executable_adapter`，不会复制父节点的通过结果。源文件版本一致不代表父节点 case 可直接在子节点运行。

迁移后重新核查子节点的 case 依赖、权限/seed 数据、签名与外部服务 adapter、terminal shutdown 顺序，并刷新**定义索引**；旧 baseline 执行结果保留为历史，新的定义索引注明尚待校准。运行子节点自己的单一 `run.sh`，才能提供本节点的新证据。

共享 Ruby trace 现在支持 `behavior_sources[].resolved_path` 明示真实来源，支持 sequence 内的断言，并按唯一来源 locator 报入图率、case 关联率和注册表 active 声明率。新增断言可声明 `workorder_refs:[{task_id,provisions:[...]}]` 或 `source.provisions:[{task_id,locator}]`；精确定位的断言仍只证明其实际检查的范围，不能自动视为完整条款验证。

`tools/report-cumulative-workorder-coverage.py` 可重建 DATA/CMP/AUT 静态对应汇总。它不运行产品、不认证语义完整率；缺少完整必需断言闭包证据时，95% 完整覆盖验收返回未满足，而不会根据 active 子集分数宣布达标。

## CASE90 扩展：给已入图要求补真实测试

本轮 DATA/CMP/AUT 的新增验收指标是**本节点及累计 workorder 的直接测试 case 率分别严格超过 90%**。它与前面的“95% 完整语义覆盖”目标并行维护：90% 门禁通过不表示 95% 完整覆盖通过；原来缺少必需断言闭包的 partial 仍保留。下面的步骤可用于下一轮其他节点，但不能未经来源审核就照搬本轮具体接口、case ID 或分母。

### 用哪一种覆盖率验收

| 指标 | 具体统计 | 能说明什么 |
| --- | --- | --- |
| 全量入图率 | DAG 中有来源位置的 locator / 全量来源 locator | 要求已登记、可追踪 |
| 父 DAG 合同推算关联率 | 经合同/父节点推算有 case 的 locator / 全量 locator | 能找到上层评测包；可能不是该条的精确测试 |
| 直接测试 case 率 | **具体可执行断言直接引用**的唯一 locator / 全量 locator | 该条已有检查某些条件的测试定义；CASE90 使用此项 |
| 完整断言闭包覆盖率 | 所有必需条件、关系、边界均完成审查并有执行路径的 requirement / 全量 requirement | 该条的要求是否完整验证；历史 95% 目标使用此项 |
| 实际执行/通过率 | 本次已运行、PASS、FAIL、BLOCKED、not_run 分开统计 | 当前候选实际结果；不能拿定义覆盖率代替 |

CASE90 默认门禁要求“本节点”及“累计全部来源”两个比例超过阈值，**不自动要求每个继承来源的单独比例都超过阈值**。报告仍必须公开 `per_source`；例如 AUT 中继承 CMP 的单来源比例低于 90% 时，要明确列出，不能只用累计比例掩盖。若本次验收要求每个来源也达标，须另外增加逐来源门禁，不能把默认门禁结果冒充该更严格目标。

分母同时保留本节点和全部继承主 workorder；结构、定义、withdrawn locator 不隐藏。annex 的完整独立盘点另列，不能把主 workorder 的 90% 宣称为所有附属来源的覆盖率。一个 locator 关联多个断言仍只计一次；只有父 DAG 链接而无直接 assertion source ref 不计 CASE90 分子。

### 实施步骤

1. 以当前来源 inventory 为底稿，列出没有直接 assertion ref 的 locator；核查父合同已有 case 是否真的验证该句。能复用的真实断言增添精确来源，不能把同一个“路由存在”断言挂满整章。
2. 对新业务要求写 native case fragment、精确 locator-map、必需断言和剩余缺口。先补正常、边界、类型、权限、重复及前后状态关系；fixture 和 setup 断言不冒充产品要求覆盖。
3. 相同继承原文可以复用经过审核的测试范围；原文虽相同但环境/权限/业务前提变化，必须重新核查并运行。旧 compose/automation 404 在对应后续 root 已上线时撤销旧场景，原 source locator 仍在分母和 supersession 账本中。
4. 用可审查的 adapter 接入真实执行。SYS 桥接调用原测试体；导入直接发送保存的 JSON；CLI 调用实际产品子命令；缺 City SMTP/IdP/token fixture 单独 BLOCKED。运行机制和未明确边界登记唯一索引 [COV90-RUNTIME-001](evaluation-supplements/COV90-RUNTIME-001.md)。
5. 生成 DAG/projection 和双向对应账本，检查 callable、source hash、依赖、动态值类型、supersession；再运行本节点唯一 `run.sh`。限流预算和业务时钟恢复是评测观察程序，不额外发明产品 SLA。
6. 对 reference/B 分别保存当前执行指纹及逐断言结果；中途前提失败时后继 not_run/blocked。最后同时交付直接 case 率、完整语义缺口及真实执行结果。

### 当前工具入口

以下命令从仓库根 `chain_based_task/` 执行。`integrate.py` 和 `patch_runners.py` 会维护评测定义/runner；先完成 fragment、来源和继承范围审核，再执行。不会修复产品实现。

```sh
# 集成已审核的 case fragments、精确 refs、DAG 和 supersession。
python3 tools/coverage90/integrate.py \
  --tasks 03_DATA-CUMULATIVE 04_CMP-CUMULATIVE 05_AUT-CUMULATIVE

# 接入固定的 runtime adapters 并刷新评测执行文件指纹。
python3 tools/coverage90/patch_runners.py

# 汇总直接 case 率，并调用三个本地 runner 的配置校验。
python3 tools/coverage90/report.py --threshold 90
```

`report.py` 的默认阈值是 **>90**，90.00% 不通过。它输出 `docs/evaluation-results/coverage90/summary.json/md`、各节点 `*-ledger.json` 和 trace 文档；正常门禁要求本节点及累计比例均严格超过阈值，且各节点 native 配置验证通过。退出码 0 为上述门禁通过，10 为未通过。

`--skip-native-validation` 只用于暂时查看关联统计；报告中的配置验证会显示 `not_run`，不能替代最终可执行配置验收。即使完整默认门禁通过，也未运行产品；报告会明确 `semantic_complete_coverage=not_certified`，runtime 结果仍需另取证据。

```sh
# 配置核查不启动产品。
bash compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh --validate-only

# reference 与 B 使用同一个产品评测入口，分别保存运行证据。
bash compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh \
  --candidate compressed-chains/03_DATA-CUMULATIVE/ref-answer/customer-system
bash compressed-chains/03_DATA-CUMULATIVE/evaluation/run.sh \
  --candidate compressed-chains/03_DATA-CUMULATIVE/B/customer-system
```

CMP、AUT 按各自目录替换，不改执行入口。外部 token/服务由本节点 runner 明示绑定；不能向未授权的真实服务发送测试请求。缺 fixture 或未知公开文档格式须报告真实阻塞原因。

继续保留 `tools/report-cumulative-workorder-coverage.py` 的 95% 完整覆盖核查。完成 CASE90 后，根据 `missing_assertions` 继续收敛 partial 和白盒/故障观察；不将 CASE90 直接分子回填为“完整覆盖”。

### 受影响场景的诊断重测

定位评测器故障后，可使用 `EVAL_CASE_IDS` 指定逗号分隔的完整 case ID，经同一个 `run.sh --candidate` 重测。ID 必须存在且不得重复；`--release` 禁止过滤。测试仍按 manifest 顺序执行，选择时必须一并包含账号、capture、停机恢复等前提，不能只挑后继断言。

诊断报告标记 `execution_scope=diagnostic_subset`、`full_evidence=false`、`release_eligible=false`，未选择的断言为 `NOT_EVALUATED`，不生成全量得分。它证明所选执行路径的结果，不代替完整 reference/B 校准。

维护执行顺序时，停数据库后立即运行恢复检查；新 case 与复用 case 一起处理，最终停机放在末尾。启动变体保留自有部署的网络标识，容器运行状态、HTTP 监听和 readiness 分开观察。中断旧运行需核查并清理精确自有项目，保留指纹和原始证据，标明 superseded。对应细则见 `COV90-RUNTIME-001-R12`、`R13`。

### 重建稳定性与派生汇总

来源关联列表必须排序，连续两次生成 cases、manifest 和 projection 应得到相同指纹。CASE90 的验证记录在 `docs/evaluation-results/coverage90/canonical-build-verification.json`；固定来源顺序不能改变请求、判定条件或执行顺序。

`patch_runners.py` 已接入 `diagnostic_aggregation_patch.py`。离线重汇总只允许为**未选 case**补充 NOT_EVALUATED；选中断言无真实收据时必须拒绝，不能补 PASS。保留原始聚合错误、运行指纹和断言文件；派生结果另写，不覆盖原始结果。实际产品执行后只修统计或来源顺序时，不把历史指纹结果冒充最新定义的全量校准。


节点内部目录规范见 [NODE-EVAL-LAYOUT-001](node-evaluation-layout.md)。evaluation 保留在各节点原目录中，根目录保留 run.sh，文件按 config/runtime/tools/review/history 分类。

## 06–10 草案的 node-local CASE90 接入

新节点使用相同来源→DAG→断言→case口径，并在本节点 `evaluation/` 维护config/runtime/tools/review/history/fixtures/evidence。`R/work-order.md` 是当前权威workorder的字节快照；manifest中 `behavior_sources[].resolved_path` 指向 specification-first 原文件。启动校验与运行结束均检查权威文件hash，原文件改变不能仅靠旧快照继续通过。

本轮累计的是**规格与测试库存**。06–10作者README仍有accepted predecessor/runtime/annex未冻结项，旧compressed reference/B不是已认证的新版累计候选。不复制父节点PASS，不用legacy专项脚本的通过结果证明新增契约通过。附约的hash/规范行盘点另列，主workorder CASE90不能冒充完整附约覆盖率。

已审核的原生fragment分别在 `tools/coverage90/late/{fed_rpt,web,c311_ops,common}`。先维护它们的generator、adapter及补充索引，再重建，不能只改关联列表制造覆盖率。构建器从前节点定义生成当前节点，不从本节点上次生成输出累加，因此可重复执行；父source/definition改变需要先审查迁移语义。

```sh
python3 tools/coverage90/late/common/generate.py
python3 tools/coverage90/late/fed_rpt/generate.py
python3 tools/coverage90/late/web/generate.py
python3 tools/coverage90/late/c311_ops/generate.py
python3 tools/coverage90/late/build.py
python3 tools/coverage90/late/review.py
python3 tools/coverage90/report.py --tasks \
  06_FED-CUMULATIVE 07_RPT-CUMULATIVE 08_WEB-CUMULATIVE \
  09_C311-CUMULATIVE 10_OPS-CUMULATIVE \
  --output-dir docs/evaluation-results/late-coverage90
```

每个节点仍用一个 `evaluation/run.sh`。固定allowlist的Python/browser adapter包含具体执行代码与逐断言receipt；缺公开操作映射、实体/账号、真实客户端或备份恢复夹具是BLOCKED，已建立观察面上不符合规范是FAIL，adapter崩溃/缺receipt是评测ERROR。可通过 `EVAL_LATE_BINDINGS`、`EVAL_WEB_UI_PROFILE`、`LATE_C311_OPS_FIXTURE_JSON` 提供已审查的外部夹具描述，并绑定执行前后SHA256，禁止把秘密descriptor原文写入普通报告。

浏览器原生client行要求真实OS/客户端fixture；桌面Chromium viewport模拟不证明Safari/Android/Windows兼容。a11y场景只认证其实际有限检查，不能宣布完整WCAG2.2AA。OPS破坏性restore负例使用独立owned项目且必须清理，不能污染同一候选的后继测试。

配置校验将不可变assertion metadata建立一次索引再逐项检查，避免累计case增加后的二次重复全量扫描；并未放宽匹配、角色或双向引用要求。新定义处置区分 `planned`（仍缺断言）和 `not_applicable`（无独立产品结果的定义）；继承历史registry的partial/deferred保持原样，具体处置另看coverage-disposition。

`--skip-native-validation` 只生成暂时统计，`target_met`始终不能凭此变为通过。当前汇总、逐定位点ledger、全量case判断方式/期望及新增边界索引见 `docs/evaluation-results/late-coverage90/` 和各节点review；真实诊断单独记录版本，不将小子集当完整release证据。

06–10 的小子集诊断可使用 `python3 tools/coverage90/late/diagnose.py --workers 2`，默认串行，临时高位端口隔离。WEB真实浏览器另绑定 `EVAL_PLAYWRIGHT_MODULE` 和现有浏览器的 `PLAYWRIGHT_CHROMIUM_PATH`。诊断完成后 `python3 tools/coverage90/late/summarize.py` 校验当前定义/候选/receipt版本并生成独立运行报告；旧版本证据不能混入当前结果。先完成构建和回归、冻结定义，再运行产品，避免重建过程中读取临时不完整文件。
