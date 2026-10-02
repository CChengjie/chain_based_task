# COV90-RUNTIME-002：启动变体与诊断子集的观测细则

这是 evaluator 的观测与隔离细则，不新增产品业务要求。适用于 DATA、CMP、AUT 的继承 FND/SYS 契约。测试关联率、选中测试通过率和完整产品通过率分别报告。

| 唯一索引 | 补充来源/关联 case | 关联 DAG/契约 | 细则与期望 |
| --- | --- | --- | --- |
| COV90-RUNTIME-002-001 | FND work order 1.6；`base-alternate-listen` | `FND-LISTEN-ADDRESS` / `listen-address.runtime-address` | 测试替代 HTTP_ADDR 时，先解析候选部署环境，再执行与初始部署相同的 owned Compose 转换。仅改变监听容器端口及对应业务配置，保留 evaluator 所有网络的 key/name 和 AUT workflow observer 绑定，避免网络重命名污染。 |
| COV90-RUNTIME-002-002 | FND work order 1.6；`base.alternate-listener`、`base.restored-listener` | `FND-LISTEN-ADDRESS` | `listener=open` 必须观测真实 HTTP 响应，100–599 可证明监听存在。容器 running 或退出码 0 单独不足以证明监听。503 可证明 HTTP 监听，不能证明依赖已恢复或服务就绪。 |
| COV90-RUNTIME-002-003 | FND work order 14.4–14.6；`base-database-down`、`base-database-up`、`base-initial-health` | 由这些 case 对应的当前 `contract-evaluators.json` 中 assertion ID 映射确定 | 故障注入与恢复必须连续，数据库停止期间只运行故障场景。恢复后通过 bounded poll 观察健康状态，再进入依赖正常数据库的测试。不得将人为未恢复的故障算成后续产品失败。 |
| COV90-RUNTIME-002-004 | FND work order 1.6；`base-alternate-listen` 启动操作 | `FND-LISTEN-ADDRESS` | Compose launch 非零时保留 `launch_failed` 和原始非零退出码，不读取旧容器状态，不默认 `running`、0、监听打开。正常启动后分开观察 process、HTTP transport、readiness。 |
| COV90-RUNTIME-002-005 | 所有 DATA/CMP/AUT 的 evaluator 诊断，不补充产品 work order | 全量 DAG 的诊断执行边界 | `EVAL_CASE_IDS` 只接受逗号分隔的完整 case ID。未知 ID、重复 ID、空 token 均为 CONFIG_ERROR；release 模式禁止筛选。旧的模糊前缀筛选不受支持。诊断调用需明确包含依赖 case；不自动扩大产品要求。 |
| COV90-RUNTIME-002-006 | 同上；未选中的全部已声明断言 | 全量 DAG 的证据边界 | 未选断言记录为 `NOT_EVALUATED`、`applicable=false`；不算通过。保存 `case-selection.json`、selected case IDs，并将 summary 标为 `diagnostic_subset`、`full_evidence=false`、`release_eligible=false`；完整评分置 null，诊断原始结果单独保存。 |
| COV90-RUNTIME-002-007 | CMP 原始中断证据，两次 run ID 见报告 | 原始绑定指纹中的 DAG | 发现 evaluator 缺陷后保留旧 assertions 和启动指纹，标为 `SUPERSEDED_NOT_FULL_EVIDENCE`。中断 shell exit 为 143；无完整 summary 时不推测完整通过率。更新后诊断证据另存，不能混合不同定义的计数。 |

来源与实现：

- [FND work order](../../compressed-chains/01_FND-CUMULATIVE/R/work-order.md)
- [启动变体 authoring 转换](../../tools/coverage90/startup_variant_patch.py)
- [诊断筛选 authoring 转换](../../tools/coverage90/diagnostic_selection_patch.py)
- [行为回归检查](../../tools/coverage90/test_startup_selection.py)
- [CMP 当前 assertion→契约映射](../../compressed-chains/04_CMP-CUMULATIVE/evaluation/contract-evaluators.json)
- [CMP 旧版中断记录](../evaluation-results/coverage90/CMP-runtime-verification-superseded-fullrun.md)
- [CMP v2 诊断输入](../evaluation-results/coverage90/CMP-runtime-verification-v2-inputs.json)

补充适配索引：

- `COV90-RUNTIME-002-008`：继承 FND work order 3.4，`base.active-services`。runtime service inventory 只排除实测固定 observer 角色标签及本 run project 标签均一致的 evaluator fixture；候选附加服务必须仍可见。候选自带同名 fixture 服务不得静默覆盖，部署准备应失败。
- `COV90-RUNTIME-002-009`：继承 FND 部署与交付条款，静态 `compose_config_json` 和 `candidate_delivery_notes_json`。内部判定读取未脱敏的 source 快照或安全 fenced YAML 解析结果；持久证据保持脱敏，只记录匹配结果。runtime image 必须实际 inspect 当前容器，不得使用上一次 HTTP 响应。
- `COV90-RUNTIME-002-010`：FND work order 9.1、9.3，`ops-shutdown-final`。真实发送 TERM，独立观察 HTTP 拒绝和进程退出，不允许在观测窗口里强制 kill 来伪造退出。成功服务控制的正常进度文本保留为日志，不记作 transport error；非零控制结果保留错误证据。

以上机制的回归检查验证 owned 网络一致、实际 HTTP listener 判定、三个 runner 语法及重复安装、未选断言状态，以及未知 ID/重复 ID/release 拒绝。诊断子集仅验证这些变更和选中的实际 adapter；不能替代全量 reference/B 校准。
