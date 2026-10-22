# v7 最终验收准备：独立只读审查

当前未发现会令两轮运行必然失效的字段或时长接口错误。产品、可执行 evaluator 和两轮脚本均与 v7 freeze 一致。**启动前仍必须完成已校准 Contract 的 projection 合并与绑定刷新：目前为 0 active，直接运行将无法满足两轮脚本要求的非空 active 集合。** 这是既定流程的未完成前置，不是需要改变评分公式的问题。

## 两轮入口核查

| 验收条件 | 当前实现及核查结果 |
| --- | --- |
| 两轮独立 candidate | `run_two_candidates.py` 逐次执行 1、2 两轮，固定 `--candidate`，每轮独立 evidence 目录；第一轮失败即停止，无自动择优重跑。 |
| 真实时长 | `long_horizon.py` 固定 900/900/1800/28800/3600 秒；正式入口不传 `--setup-only`。脚本要求唯一 long receipt 为 PASS 且 elapsed_seconds ≥ 28800；两轮至少约 16 小时，再加普通用例。 |
| 期限前后及重启 | 独立账户/资源分别观察期限前后；8 小时会话每 20 分钟真实请求维持活性；10 分钟及 4 小时执行受控重启。before 请求跨越安全窗口会报观察错误，不冒充通过。 |
| 断言与 active | summary 的 `cases` 确实是断言记录，`applicable`、`passed_assertions`、`failed_assertions` 等字段匹配。全部适用断言必须 PASS；全部适用 active 的 `status` 和 `observed_status` 均须 PASS，且 executed/passed 数量相同。 |
| 分数与清理 | 两轮都要求退出 0、status PASS、正式及诊断 100、严格整数 cleanup_status=0。只有分数满分不能绕过执行/清理条件。 |
| 来源和稳定性 | 每轮前后核对完整 frozen_inputs；含脚本、runner、配置、声明的 evaluator artifacts、DAG、输入清单/附件及产品。两轮比较 Contract 身份、状态、观察状态、分数、适用性、覆盖状态。 |
| 中断与运行界限 | 每轮最长 12 小时；中断只终止自有进程组并等待清理。macOS 使用 caffeinate 防空闲睡眠。运行期间不得睡眠/关闭主机、改源码、改配置或启动会干扰时间测量的工作。 |
| receipt 字段 | 生产者输出 `schema=sys-long-horizon-v1`、`status`、数值 `elapsed_seconds`；run.sh 脱敏复制到 `requests/sys-probe-*.json`，与两轮消费者完全匹配。 |

现有 preflight 为工具 305、runtime 23、产品 Go/race 各 73 通过，产品测试 0 skipped。本次仅阅读证据，没有重复执行。日志里故意注入的 FAIL/INFRA_ERROR 属于校验分类行为的单元测试，不应当作 preflight 失败。

v7 quick 为 1790/1790 适用断言 PASS、cleanup 0、source unchanged，但排除了 6 条真实期限断言，状态为 DIAGNOSTIC_NOT_FULL_EVIDENCE。历史 v4 setup smoke 只有 SETUP_ONLY，不能充当当前版本的时长或完整评测证据。当前两轮脚本将正确拒收这两类材料。

## 保护边界

`protected-files-audit.json` 保留原始 `before.json` 的路径、文件哈希、逐项初始/当前哈希、变更及新增文件列表。它重新核验了：

- 01 的 171 个非 evidence 文件：0 修改、0 新增。
- 02 的 B 产品 20 个文件：0 修改、0 新增。
- 02 work-order：与任务初始哈希一致。
- 当前 02 B 产品与当前 01 reference：逐文件完全一致。

原始快照不含历史 evidence 的文件哈希，也不含 03 及之后阶段的初始快照，因此本审查不声称已独立证明这些区域从任务开始一直不变；不能用已有 Git 差异或 HEAD 代替缺失的基准。`.DS_Store` 与运行缓存明确排除，不算产品源修改。

## 产品缺陷与验证缺口

已经复现并修复的是：同一进程内，SMTP 已接受、终态数据库提交失败后重复发送。新回归证明了失败期间仅重试保存、取消有界、恢复后一次持久终态与审计。

仍有具体设计限制：若在 SMTP 接受与数据库提交之间崩溃，未提交结果只在进程内，重启可能重新发送。该崩溃窗口尚未作独立故障注入，不能把同进程修复解释成完整的跨系统 exactly-once 保证，也不能据此完整认证 16.26。

其余 partial/deferred、真实期限和真实 City OIDC code redemption 主要是独立完整验证缺口，不能据缺少认证直接判定功能不存在。只有已认证子集及全部适用断言通过，仍不足以声明整个 work-order 无缺口。

本审查仅新增本目录文件；没有修改冻结源码、配置或历史证据，也没有启动测试或 Docker 工作负载。
