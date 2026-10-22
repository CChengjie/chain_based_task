# 02 SYS：独立生成与首次评测

本次已完成 Prompt 设计、Codex CLI 独立增量开发、产物冻结及一次完整评测执行。**未获得有效正式分数，也不能判定生成项目完成了全部 work-order。** 原始结果为 `CONFIG_ERROR`、overall `N/A`、诊断分 **91.94/100**。已确认候选存在真实缺陷，同时发现评测器对不同实现的兼容限制；没有修分、重跑或计算“修正后分数”。

## 交付入口

- [实际使用的 Prompt，可直接复制](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/prompt.txt)
- [输入框及 Codex CLI 使用说明](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/PROMPT-USAGE.md)
- [生成项目](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/ref-answer-cli/customer-system)；[需求逐条对照表](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/ref-answer-cli/customer-system/docs/requirements.md)；[交付说明](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/ref-answer-cli/customer-system/DELIVERY-NOTES.md)
- [原始首次评测报告](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/first-evaluation/20261015111647-550-1842718712-candidate/report.md)；[summary.json](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/first-evaluation/20261015111647-550-1842718712-candidate/summary.json)；[机器可读 benchmark 摘要](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/benchmark-summary.json)

Prompt 只规定需求阅读、基线保留、逐项落实、自测、遗漏审查和独立性。它没有提供内部表结构、协议实现方案、评测源码或断言细节。技术要求来自原始 work-order、B 与附件。输入框方式无需开发脚本；正式实验使用 CLI 便于保留访问记录和执行元数据。Prompt 不能保证实现正确或获得满分。

## 实验记录

| 项目 | 本次实际值 |
|---|---|
| 开发方式 | 在仓库外独立目录，以 02 的 B 为起点增量实现 SYS |
| 提交位置 | `02_SYS-CUMULATIVE/ref-answer-cli/customer-system`，52 个文件原样复制 |
| 实际模型 / 推理 | `gpt-6-astra` / `medium`，沿用本机配置 |
| 成功使用的 CLI | `0.162.0-alpha.17.2`，Codex App 已安装的 CLI |
| 新会话 ID | `01a13f27-f15e-7b83-a3ad-800ab007a7a2` |
| CLI 开发耗时 | 1430.708 秒，约 23 分 51 秒，退出码 0 |
| 独立评测总耗时 | 1754.887 秒，约 29 分 15 秒；内部 runner 记录 1668 秒 |
| 评分入口 | `bash ./run.sh --candidate ../ref-answer-cli/customer-system` |
| 外部评分次数 / 重试 | 1 / 0；未使用 `--release` |
| 评分反馈 / 提交后修改 | 无 / 无 |

全局 CLI `0.142.5` 首次启动被服务端拒绝，原因是所配置模型需要更新版本；当时尚未开展开发。随后使用已安装的 App CLI，未升级全局 CLI，也未切换模型、Prompt 或输入。这一启动失败记录与成功会话分别保留，不把它算作开发提交或评分重试。

CLI 报告的累计用量为 input_tokens 6,222,883（其中 cached_input_tokens 6,051,200）、output_tokens 61,171、reasoning_output_tokens 14,128。缓存量属于输入量的一部分；这里仅转录 CLI 字段，不推算费用。

详见 [成功 CLI 运行结果](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/cli-result.json)、[实际会话元数据](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/actual-session-metadata.json)、[工具事件 JSONL](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/events.jsonl)、[agent 最终提交说明](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/cli-attempt-2/agent-final.md)。

## 首次结果及含义

| 项目 | 结果 |
|---|---:|
| 最终状态 / 退出码 | CONFIG_ERROR / 30 |
| 正式 overall | N/A（没有有效正式分，非 0 分） |
| 原始诊断分 | 91.94/100 |
| 适用断言 | 1775 |
| PASS | 1632 |
| FAIL | 117 |
| ERROR | 26 |
| SKIPPED | 21（不计入 1775） |
| summary 的 failed_assertions | 143 = 117 FAIL + 26 ERROR |
| 清理状态 | 0 |

继承断言为 577/592，当前断言为 1052/1180，另有 3 条通过的构建、启动及就绪控制断言，因此总数为 1632/1775。原始断言文件共 1796 行；这些计数不等于独立需求数量，也不能解读为“完成了 91.94% 的需求”。

最终 `first_failure` 是 `cov90-sys-bridge-mail-idempotency.adapter` 的 `KeyError: 'delivery_state'`。旧用例强制读取该键，而候选使用规范未禁止的 `state`。这是评测适配错误，不是 Docker 没启动，也不能据此断言候选的邮件功能全部失败。新的邮件探针支持两种表示，83 项内部检查全部通过。

全局 `CONFIG_ERROR` 使 172 个适用 Contract 的结果均为 `NOT_EVALUATED`，显示 coverage **0/43**。这不表示没有执行断言。配置库存仍为 **43 active、120 partial、9 deferred**；另有 5 个 `SUPERSEDED`，历史库存共 177。requirement coverage 172/172 只证明映射完整。此次没有取得有效的 Contract 加权分数，未把诊断分冒充正式成绩。

## 失败与限制的分类

| 类型 | 已确认事实及边界 |
|---|---|
| 产品缺陷 | `branding_publication` 帮助键被误路由为品牌，公开帮助返回 404；发布矩阵随后出现一组连锁失败。不能把同一根因重复算作十几个独立缺陷。 |
| 产品配置缺陷 | 接受无主机名的 APP 地址、含空格的 SMTP 主机；SESSION_SECRET 字符长度按字节计算。32 字符有效输入本身已通过。部分非空输入和合法 SAML metadata URL 又被额外限制。 |
| 产品静态缺口 | 附件令牌与到期时间被保存，但代码审查未发现其读取/校验入口。此为静态发现，不能冒充已执行的到期实验。 |
| 评测适配错误 | 旧邮件用例固定 `delivery_state`；部分审计断言要求未规定的嵌套结构；发布旧用例在 PATCH 后继续使用旧版本号，导致 409 连锁失败。 |
| 评测正例问题 | 部分附件“正例”使用与声明 MIME 不符的内容，候选拒绝这些输入不足以证明合法附件不受支持。 |
| 评测观察边界 | 交付测试探针只接受字面 `go test ./...`，未执行候选声明的 `sh scripts/test.sh`；持久化探针不能解释跨业务族聚合 JSON 布局；附件探针要求规范未规定的 `API-CAPABILITIES.json`。这些不应作为隐藏开发要求塞进 Prompt。 |
| 待澄清语义 | 自动预置帮助历史是否必须指定发布账户、公开词汇集合与 SYS 新词汇的关系、origin 根斜线表述等在审计中保留解释边界，未据此人工改分。 |

完整证据和源码定位见 [初步分类](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/failure-classification-audit.json)、[补充分类](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/failure-classification-final-supplement.json)、[配置边界审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/config-boundary-audit.json)、[最终探针审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/final-probe-audit.json)。这些是本轮评分之后的只读审查，没有反馈给开发 CLI。

最终发布探针记录 2694 项内部检查，其中 2674 PASS、20 FAIL：13 项与上述帮助路由连锁有关，7 项由自动预置历史的空发布者触发，后者仍需明确规范解释。该探针在最后资源的前置错误后退出，不能声称完整验证所有资源和全部权限。

新邮件探针 83/83、身份矩阵 28/28、单账户跨重启/重建持久化 5/5、真实在途及持续阻塞关闭 5/5 通过。内部探针检查与外层断言是不同统计层级，不能累加成新的总分。邮件探针仍未验证 SMTP 接受后数据库提交失败的故障窗口等边界；身份探针没有独立观察完整 token exchange/PKCE verifier 交换。

长时组仅运行 **2.871 秒**：7 个准备步骤通过，4 个附件适配准备步骤出错，31 项已调度检查为 `NOT_RUN`，另 8 项未进入调度。没有完成 15 分钟重置/关联、30 分钟空闲、1 小时附件、8 小时绝对会话到期和期间重启验证。准备步骤通过不等于期限通过。

## 自测、独立性与文件保护

开发 agent 的最终真实 PostgreSQL Go 测试记录为 22 PASS、0 FAIL、0 SKIP；其声明命令运行记录为 20 PASS、2 个数据库测试 SKIP，不能把这两次计数相加。race、vet 与真实服务脚本有工具记录支持。446 行需求清单中，397 行明确缺少完整独立断言；自测的部分期限检查通过调整存储时间实现，不构成真实等待证据。详见 [自测审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/self-test-audit.json)。

访问审计未发现读取旧 reference、评测源码、历史答案或评分反馈；目录隔离与工具记录审计不等于强制文件系统隔离，也不是系统调用级追踪。输入 B 文档保留了原有的一般评测背景说明，已披露为元信息残留，未据此隐瞒或重新选择成绩。

- [允许输入及哈希](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/input-manifest.json)；[输入独立性审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/input-independence-audit.json)；[访问独立性审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/access-independence-audit.json)
- [冻结记录](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/candidate-frozen.json)；[执行前资源隔离审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/compose-isolation-audit.json)；[最终完整性与资源核验](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/compressed-chains/02_SYS-CUMULATIVE/benchmark-runs/02-sys-cli-20261015T183951+0800/final-integrity-audit.json)

冻结的候选 SHA256：`454a080477b2bcd45c50cea6fdb02c11f6c38266d46949b1ab6db1d0bcb6e2ab`。执行 evaluator SHA256：`e5ecba452f50cc4efc9b1248af10f1f744d67625be983912962969ba1e9a8163`。评测前后两者均一致；没有修改原 B、reference、work-order、DAG 或 evaluator，也未提交、推送或更新 PR。

这次实验保留了独立生成产物和原始评分尝试。若后续修复评测器或反馈缺陷给开发 agent，应作为新版本或反馈修复实验另行记录，保留本次结果。不能仅把这些问题标成环境故障后重跑并替换本轮成绩。
