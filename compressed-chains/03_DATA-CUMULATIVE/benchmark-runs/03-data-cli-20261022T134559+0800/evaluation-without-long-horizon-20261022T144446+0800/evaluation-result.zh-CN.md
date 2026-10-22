# ref-answer-cli 非长时评测结果

本轮用例运行已结束，但**没有形成有效最终 benchmark 成绩**。原始状态为 `CONFIG_ERROR`，退出码 `30`，`aggregation_complete=false`。`72.72%` 仅是已记录断言的诊断通过比例，不能作为正式得分或需求完成率。

评测时间：2026-10-22 北京时间 14:44:48 至 16:53:06，耗时约 2 小时 8 分钟。使用现有 evaluator 的原生 `EVAL_CASE_IDS`，按原顺序选择 448/449 个 case，仅排除 `complete-real-time-lifetimes`。该 case 同时承载 15 分钟、30 分钟、1 小时和 8 小时的真实期限观察，六条聚合断言均为未评测。其他期限、断言和门禁未改变；没有自动重试。

## 原始诊断统计

| 项目 | 数量 |
|---|---:|
| 库存断言 | 2656 |
| 本轮适用、已形成记录 | 2650 |
| PASS | 1927 |
| FAIL | 439 |
| ERROR | 284 |
| 长时组 NOT_EVALUATED | 6 |
| 观察通过比例 | 72.72% |
| 正式 score / assertion_score | null / null |

原 summary 的 `failed_assertions=723` 合并了 439 FAIL 与 284 ERROR，不能描述成 723 个产品缺陷。

| 原始 scope | PASS | FAIL | ERROR | 未评测 | 观察通过比例 |
|---|---:|---:|---:|---:|---:|
| inherited | 1657 | 64 | 0 | 6 | 96.28% |
| current | 267 | 375 | 284 | 0 | 28.83% |
| control | 3 | 0 | 0 | 0 | 100.00% |

这些比例包含探针缺口、适配问题和前置阻断，不代表项目的需求完成比例。

## 汇总错误的原因

保密 scanner 记录 849 次命中，其中 product_response 821、published_evidence 28。产品命中触发 `sentinel-leak` 硬失败，公开证据命中触发追加脱敏及汇总错误。

独立离线核对已确认：**这 849 次命中全部来自公开 API 文档元数据被误登记为秘密**。四类分别为公开管理员角色 717、公开授权说明 96、密码字段类型说明 2、标准 HTTP 头名称 34。候选将静态 `data_routes.json` 原样公开于 `/api/docs`；registry 按 JSON 字段名识别 `authorization`、`password`，并将两项字符串数组当作头键值对，随后在其他输出中重复匹配这些公开元数据。

从公开静态文档及原 registry 提取规则重新计算 SHA，849/849 全部吻合，没有剩余未解释命中。未读取私密 registry 本值，未解除原始证据脱敏，未改写 scanner、FAIL、ERROR、门禁或成绩。本结论只解释这 849 条记录，不证明其他输出不存在未被发现的保密问题。

证据：[离线复核结果](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/public-metadata-sentinel-audit.json)、[可复现审计脚本](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/audit-public-metadata-sentinel.py)、[原始 scanner 收据](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/sentinel-scan.json)。

## 行为失败与观察边界

| 功能组 | 顶层原始断言 | 收据层事实及解释 |
|---|---:|---|
| Gateway | 92 FAIL | 21 检查 PASS、83 BLOCKED；账户资料读取返回 503，组未完成。另有未知网关路由 401、探针期待 404 的 2 条 FAIL。 |
| Lists | 284 ERROR | 同一个列表观察器耗尽固定 900 秒总预算，完成情况未验证。没有足够证据区分产品响应/异步行为慢、矩阵总体慢或其他原因，不能笼统归为外部设施故障。 |
| Events | 8 FAIL | 8 检查 PASS、1 BLOCKED；事件日志读取失败，后续保持性观察未完成。 |
| Sink | 16 PASS | 收据 18 检查全部 PASS；其 PARTIAL 仅保留恒定时间比较的源码证明缺口。 |
| Integration | 68 FAIL | 71 检查 PASS、16 BLOCKED；账户导出字段检查失败，分页约 49 页后返回 503。 |
| Import | 170 FAIL | 129 检查 PASS、7 BLOCKED；34 个审计匹配检查未找到所期待事件、2 个错误 JSON Pointer 检查失败，另有组未完成。万条任务无法继续观察，不能推断这些任务均已完整执行失败。 |
| CLI | 21 FAIL | 5 检查 PASS、14 BLOCKED；两类导出退出 1，后续管理员登录返回 503。 |

DATA 顶层断言共同依赖组完成与 controls 通过。因此，一个前置失败可连锁导致多个顶层 FAIL；上表不是独立缺陷数量清单。

SYS/交付部分还有 78 条原始 FAIL，包含以下解释边界：

- 发布 33 条中，32 条因后续检查缺失失败；邮件 16 条中，15 条因登录/语言前置失败缺少所需检查。不能把缺失检查称为已经执行的行为失败。
- 两条 YAML 解析链存在差异：`declared-tests/result.json` 确认单个 YAML、解析成功且七个 DATA 键齐全；另一静态解析链报声明缺失/无效。相关九条不能直接描述为文档不存在。
- 配置声明列出 29 项，评测绑定期望 22 项；22 项均在，额外七项涉及可选或构建兼容名，声明范围需单独核对。
- `sh tests/run.sh` 被声明测试适配器记为 `unsupported command`，没有实际执行，不能描述为测试运行失败。
- 四个审计过滤探针使用旧式查询参数，不能据此证明 DATA 规定的过滤语法行为失败。
- 重置令牌重放收据的实际最后 HTTP 状态为 401，不能照抄其“usable twice”文本断言重放成功；联系人导出观察也受前置 CSRF 401 阻断。

代表证据：[Gateway](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/requests/sys-probe-1005.json)、[列表超时](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/requests/sys-probe-1006.json)、[Integration](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/requests/sys-probe-1009.json)、[Import](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/requests/sys-probe-1010.json)、[CLI](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/requests/sys-probe-1011.json)、[声明解析与命令支持](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/declared-tests/result.json)。

## 范围与完整性

独立核对全部 2656 个断言 ID 唯一，集合与原 baseline 完全一致；448 个选择 ID 与原 manifest 顺序一致；原 runner 的状态投影摘要复算吻合。原 `case_selection.complete_inventory=true` 只由 prefix 为空计算，不能覆盖明确的 `diagnostic_subset`、`full_evidence=false`、`release_eligible=false`。

本轮 259 个适用 Contract 均为 NOT_EVALUATED，另有 12 个 SUPERSEDED。评测器原有认证范围为 50 active（权重 104）、186 partial、23 deferred；209 个未完整认证边界继续保留，不能借用参考答案的认证给新候选作完整通过结论。

候选 SHA `4d873cea9e4b9e92b06360fd7502f3b0afdee2a15d43116fde177f83029beda4`、reference baseline SHA `af671e533347b3677fcf6d2af3a17d5b4950585c7619c059bcc242199d0b4f97`、evaluator SHA `acea60911c5993e70240f712059b61df2ee81251c4b1113fbbca0673f1757ae4` 均保持。B、R、runtime、annexes 与受保护 evaluator 文件的字节和模式均与启动前一致。

实际清理为严格整数 0；十项精确 owner 查询确认本轮容器、网络、卷和 startup helper 为空，宿主测试进程已退出。原 3 个 running 与 9 个 unrelated exited 容器的完整 ID、状态、StartedAt 均保持。

下一步建议先版本化修正评测的公开文档秘密识别与声明/命令适配，再用同一冻结候选验证评测可靠性；另行定位真实 503、导入、导出和审计行为问题。本轮未执行任何修复或重评。

## 交付文件

- [原始 summary](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/summary.json) · [原始最小失败报告](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/raw/20261022064646-17195-2252017861-candidate/report.md)
- [独立计数与范围审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/independent-result-review.json)
- [失败/错误断言索引](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/failed-assertions-index.json)
- [真实资源及源不变审计](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/completion-resource-source-audit.json)
- [本轮 runner 日志](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/runner.log) · [原始控制器收尾记录](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/evaluation-without-long-horizon-20261022T144446+0800/result.json)
- [实际生成 Prompt](/Users/cchengjie/Documents/FDE_experiment/chain_based_task/benchmark-runs/03-data-cli-20261022T134559+0800/prompt.txt)
